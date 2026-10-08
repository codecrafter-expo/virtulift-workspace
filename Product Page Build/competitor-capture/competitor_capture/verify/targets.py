"""TARGET parsing — pure, no heavy imports (kept separate so it's unit-testable
without pulling in Supabase)."""

from __future__ import annotations


def parse_target(target: str | None, *, allow_id: bool) -> tuple[str | None, str | None, int | None]:
    """Resolve a TARGET to (brand, page_type, section_id).

    Forms: None (all) | "domain" | "domain:page_type" | "<section_id>" (db only).
    """
    if not target:
        return None, None, None
    t = str(target).strip()
    if t.isdigit():
        if not allow_id:
            raise SystemExit("Numeric section_id targets require SOURCE='db'.")
        return None, None, int(t)
    if ":" in t:
        brand, _, page_type = t.partition(":")
        return brand, page_type, None
    return t, None, None
