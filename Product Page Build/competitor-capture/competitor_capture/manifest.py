"""STEP 9 — rebuild manifest (the keystone).

Per section, assemble the manifest that must be sufficient to (a) raw-rebuild the
section faithfully (html + computed CSS + assets + screenshots) AND (b) rebuild it
cleanly in our tokens (token_map + our_tokens). Also carries struct/content hashes
and the capture environment (viewport/UA/locale/timezone).
"""

from __future__ import annotations

from .models import RebuildManifest, SectionCapture


def build_manifest(
    sec: SectionCapture,
    *,
    html_ref: str | None,
    css_computed_ref: str | None,
    css_authored_ref: str | None,
    screenshot_390_ref: str | None,
    screenshot_1440_ref: str | None,
    viewport_set: dict[str, int],
    user_agent: str,
    locale: str,
    timezone: str,
) -> RebuildManifest:
    return RebuildManifest(
        cap_id=sec.cap_id,
        role=sec.role,
        section_index=sec.section_index,
        html_ref=html_ref,
        css_computed_ref=css_computed_ref,
        css_authored_ref=css_authored_ref,
        asset_refs=sec.assets,
        token_map=sec.token_map,
        our_tokens=sec.our_tokens,
        screenshot_390_ref=screenshot_390_ref,
        screenshot_1440_ref=screenshot_1440_ref,
        viewport_set=viewport_set,
        user_agent=user_agent,
        locale=locale,
        timezone=timezone,
        struct_hash=sec.struct_hash,
        content_hash=sec.content_hash,
    )
