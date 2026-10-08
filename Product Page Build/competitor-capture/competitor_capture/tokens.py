"""STEP 6 — token normalization into OUR system.

Rule pass (always): extract every color/font-size/line-height/spacing/radius/
shadow from the resolved CSS, collapse equivalents (white/#fff/rgb(255,255,255)
-> one token; 16px/1rem -> one token), and snap each to the nearest token in our
fixed scales (token_scale.py). Chromatic colors are assigned brand color slots in
frequency order; neutrals snap to the neutral ramp by lightness.

AI pass (rules+ai): ONE Claude call per brand over the aggregated raw scales,
returning a STRICT-schema mapping (validated; re-prompted on mismatch) that
*refines* the rule mapping over the same token vocabulary. On auth failure the
caller falls back to rules-only — capture is already on disk.

Output per section: token_map {raw_value -> our_token} + the list of our tokens used.
"""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass, field

from . import colorutil as cu
from . import token_scale as ts
from .models import AiTokenResponse, SectionCapture


@dataclass
class BrandTokenMap:
    """The canonical raw_value -> our_token mapping for one brand, per kind."""
    by_kind: dict[str, dict[str, str]] = field(default_factory=dict)

    def lookup(self, kind: str, raw: str) -> str | None:
        return self.by_kind.get(kind, {}).get(raw)

    def token_to_raws(self) -> dict[tuple[str, str], list[str]]:
        """(kind, our_token) -> [raw values], for the tokens table."""
        out: dict[tuple[str, str], list[str]] = {}
        for kind, mapping in self.by_kind.items():
            for raw, tok in mapping.items():
                out.setdefault((kind, tok), []).append(raw)
        return out


def _nearest_numeric(value_px: float, scale: dict[str, float]) -> str:
    return min(scale.items(), key=lambda kv: abs(kv[1] - value_px))[0]


def _map_colors(raw_values: Counter[str]) -> dict[str, str]:
    """Map raw color strings -> our color tokens.

    Neutrals snap to the neutral ramp by lightness. Chromatic colors are grouped
    by canonical value and assigned brand slots in descending frequency.
    """
    mapping: dict[str, str] = {}
    # canonical -> (representative rgba, total freq, [raw strings])
    groups: dict[str, tuple[tuple[int, int, int, float], int, list[str]]] = {}
    for raw, freq in raw_values.items():
        rgba = cu.parse_color(raw)
        if rgba is None or rgba[3] == 0:  # skip transparent / unparseable
            continue
        canon = cu.canonical_color(rgba)
        prev = groups.get(canon)
        if prev:
            groups[canon] = (prev[0], prev[1] + freq, [*prev[2], raw])
        else:
            groups[canon] = (rgba, freq, [raw])

    chromatic: list[tuple[str, tuple[int, int, int, float], int, list[str]]] = []
    for canon, (rgba, freq, raws) in groups.items():
        if cu.is_neutral(rgba):
            token = _nearest_numeric(cu.lightness(rgba), ts.NEUTRAL_RAMP)
            for r in raws:
                mapping[r] = token
        else:
            chromatic.append((canon, rgba, freq, raws))

    chromatic.sort(key=lambda x: x[2], reverse=True)
    for i, (_canon, _rgba, _freq, raws) in enumerate(chromatic):
        slot = ts.BRAND_COLOR_SLOTS[i] if i < len(ts.BRAND_COLOR_SLOTS) else f"color.accent.{i + 1}"
        for r in raws:
            mapping[r] = slot
    return mapping


def _map_numeric(raw_values: Counter[str], kind: str) -> dict[str, str]:
    mapping: dict[str, str] = {}
    scale = ts.NUMERIC_SCALES[kind]
    for raw in raw_values:
        if kind == "line-height":
            ratio = cu.to_ratio(raw)
            if ratio is None:
                continue
            mapping[raw] = _nearest_numeric(ratio, scale)
        elif kind == "shadow":
            blur = cu.shadow_blur_px(raw)
            if blur is None:
                continue
            mapping[raw] = _nearest_numeric(blur, scale)
        else:  # font-size, spacing, radius
            px = cu.to_px(raw)
            if px is None:
                continue
            mapping[raw] = _nearest_numeric(px, scale)
    return mapping


def aggregate_raw(sections: list[SectionCapture]) -> dict[str, Counter[str]]:
    """Aggregate raw design values across a brand's sections, per kind."""
    agg: dict[str, Counter[str]] = {k: Counter() for k in ts.ALL_KINDS}
    for sec in sections:
        for kind, values in sec.css.raw_values.items():
            if kind in agg:
                agg[kind].update(values)
    return agg


def build_brand_token_map(aggregated: dict[str, Counter[str]]) -> BrandTokenMap:
    """Rule-pass canonical mapping for a brand."""
    by_kind: dict[str, dict[str, str]] = {}
    by_kind["color"] = _map_colors(aggregated.get("color", Counter()))
    for kind in ("font-size", "line-height", "spacing", "radius", "shadow"):
        by_kind[kind] = _map_numeric(aggregated.get(kind, Counter()), kind)
    return BrandTokenMap(by_kind=by_kind)


def apply_to_section(sec: SectionCapture, brand_map: BrandTokenMap) -> None:
    """Populate sec.token_map and sec.our_tokens from the brand mapping."""
    token_map: dict[str, str] = {}
    used: set[str] = set()
    for kind, values in sec.css.raw_values.items():
        for raw in values:
            tok = brand_map.lookup(kind, raw)
            if tok:
                token_map[raw] = tok
                used.add(tok)
    sec.token_map = token_map
    sec.our_tokens = sorted(used)


# ---------------------------------------------------------------------------
# AI pass (one Claude call per brand). Refines the rule mapping; never required.
# ---------------------------------------------------------------------------
_AI_SYSTEM = (
    "You normalize a competitor's raw CSS design values into OUR fixed design-token "
    "system. You may ONLY use tokens from the provided vocabulary. Return the cleanest "
    "mapping: collapse equivalent raw values to the same token, pick the nearest token "
    "for each distinct raw value. Output strictly via the provided tool/schema. "
    "Do not invent tokens outside the vocabulary."
)


def _vocabulary() -> str:
    vocab = {
        "color": [*ts.NEUTRAL_RAMP.keys(), *ts.BRAND_COLOR_SLOTS],
        "font-size": list(ts.FONT_SIZE_SCALE.keys()),
        "line-height": list(ts.LINE_HEIGHT_SCALE.keys()),
        "spacing": list(ts.SPACING_SCALE.keys()),
        "radius": list(ts.RADIUS_SCALE.keys()),
        "shadow": list(ts.SHADOW_SCALE.keys()),
    }
    return json.dumps(vocab, indent=2)


def ai_refine_brand_map(
    brand_map: BrandTokenMap,
    aggregated: dict[str, Counter[str]],
    *,
    api_key: str,
    model: str,
    logger=None,
    max_retries: int = 2,
) -> BrandTokenMap:
    """One Claude call refining the brand mapping. Returns rule map on any failure
    (caller already logged the fallback)."""
    import anthropic

    raw_scales = {kind: sorted(counter) for kind, counter in aggregated.items() if counter}
    if not raw_scales:
        return brand_map

    client = anthropic.Anthropic(api_key=api_key)
    tool = {
        "name": "emit_token_mappings",
        "description": "Emit the raw_value -> our_token mappings.",
        "input_schema": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "mappings": {
                    "type": "array",
                    "minItems": 1,
                    "items": {
                        "type": "object",
                        "additionalProperties": False,
                        "properties": {
                            "raw_value": {"type": "string"},
                            "our_token": {"type": "string"},
                            "kind": {"type": "string", "enum": list(ts.ALL_KINDS)},
                        },
                        "required": ["raw_value", "our_token", "kind"],
                    },
                }
            },
            "required": ["mappings"],
        },
    }

    user = (
        "OUR token vocabulary (you may only use these):\n"
        f"{_vocabulary()}\n\n"
        "The competitor's raw values, by kind:\n"
        f"{json.dumps(raw_scales, indent=2)}\n\n"
        "Map every raw value to its best token. Use emit_token_mappings."
    )

    last_err: Exception | None = None
    for attempt in range(max_retries + 1):
        try:
            resp = client.messages.create(
                model=model,
                max_tokens=8000,
                system=[
                    # static block cached across the 4 brand calls (prompt caching)
                    {"type": "text", "text": _AI_SYSTEM, "cache_control": {"type": "ephemeral"}},
                ],
                tools=[tool],
                tool_choice={"type": "tool", "name": "emit_token_mappings"},
                messages=[{"role": "user", "content": user}],
            )
            block = next((b for b in resp.content if getattr(b, "type", None) == "tool_use"), None)
            if block is None:
                raise ValueError("no tool_use block in response")
            parsed = AiTokenResponse.model_validate(block.input)
            return _merge_ai(brand_map, parsed)
        except anthropic.AuthenticationError:
            raise  # let caller handle 401 fallback explicitly
        except Exception as exc:  # validation / transient -> re-prompt
            last_err = exc
            if logger:
                logger.warning("AI token pass attempt %d failed: %s", attempt + 1, exc)
    if logger:
        logger.warning("AI token pass exhausted retries (%s); using rule map", last_err)
    return brand_map


def _merge_ai(rule_map: BrandTokenMap, ai: AiTokenResponse) -> BrandTokenMap:
    """AI mapping overrides rule mapping where it uses a valid vocabulary token."""
    valid = {
        "color": {*ts.NEUTRAL_RAMP, *ts.BRAND_COLOR_SLOTS},
        "font-size": set(ts.FONT_SIZE_SCALE),
        "line-height": set(ts.LINE_HEIGHT_SCALE),
        "spacing": set(ts.SPACING_SCALE),
        "radius": set(ts.RADIUS_SCALE),
        "shadow": set(ts.SHADOW_SCALE),
    }
    merged = {k: dict(v) for k, v in rule_map.by_kind.items()}
    for m in ai.mappings:
        if m.our_token in valid.get(m.kind, set()):
            merged.setdefault(m.kind, {})[m.raw_value] = m.our_token
    return BrandTokenMap(by_kind=merged)
