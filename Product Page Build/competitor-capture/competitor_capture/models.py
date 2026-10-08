"""Typed data models passed between pipeline steps and persisted as manifests.

Pydantic gives us (a) typed in-process state and (b) STRICT validation of the
Claude token-normalization response (re-prompt on mismatch), as the spec requires.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

PageType = Literal["homepage", "pdp", "plp", "cart"]
PageStatus = Literal["ok", "blocked", "partial"]
TokenKind = Literal["color", "font-size", "line-height", "spacing", "radius", "shadow"]


# --- Capture-time intermediates --------------------------------------------
class AssetRef(BaseModel):
    """A content-addressed asset referenced by a section."""
    sha256: str
    mime: str | None = None
    bytes: int = 0
    storage_ref: str
    original_url: str
    missing: bool = False  # recorded but not fetched (404/timeout) — never invented


class CssLayers(BaseModel):
    """Both CSS layers for a section. computed = fidelity, authored = intent."""
    computed: str            # de-scoped resolved declarations
    authored: str            # de-scoped matched/authored rules (+ @keyframes/@font-face/@media)
    custom_properties: dict[str, str] = Field(default_factory=dict)
    raw_values: dict[str, list[str]] = Field(default_factory=dict)  # kind -> [raw values seen]


class SectionCapture(BaseModel):
    """Everything captured for one section before persistence."""
    section_index: int
    cap_id: str                       # data-cap-section value
    role: str | None = None
    html: str
    css: CssLayers
    assets: list[AssetRef] = Field(default_factory=list)
    screenshot_390: bytes | None = Field(default=None, exclude=True, repr=False)
    screenshot_1440: bytes | None = Field(default=None, exclude=True, repr=False)
    struct_hash: str = ""
    content_hash: str = ""
    token_map: dict[str, str] = Field(default_factory=dict)
    our_tokens: list[str] = Field(default_factory=list)

    # Storage refs, filled once blobs are uploaded (before the token pass runs).
    html_ref: str | None = None
    css_computed_ref: str | None = None
    css_authored_ref: str | None = None
    screenshot_390_ref: str | None = None
    screenshot_1440_ref: str | None = None

    model_config = {"arbitrary_types_allowed": True}


# --- Persisted rebuild manifest (the keystone) ------------------------------
class RebuildManifest(BaseModel):
    """Sufficient to (a) raw-rebuild faithfully AND (b) rebuild in our tokens."""
    cap_id: str
    role: str | None
    section_index: int
    html_ref: str | None
    css_computed_ref: str | None
    css_authored_ref: str | None
    asset_refs: list[AssetRef]
    token_map: dict[str, str]
    our_tokens: list[str]
    screenshot_390_ref: str | None
    screenshot_1440_ref: str | None
    viewport_set: dict[str, int]
    user_agent: str
    locale: str
    timezone: str
    struct_hash: str
    content_hash: str


# --- STRICT schema for the Claude token-normalization pass (STEP 6, ai) -----
class AiTokenMapping(BaseModel):
    raw_value: str
    our_token: str
    kind: TokenKind


class AiTokenResponse(BaseModel):
    """The only shape Claude may return in Phase 1. Validated; re-prompt on miss."""
    mappings: list[AiTokenMapping] = Field(min_length=1)

    model_config = {"extra": "forbid"}
