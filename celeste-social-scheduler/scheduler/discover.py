"""Find the pages and Instagram accounts a publishing token can reach."""
from __future__ import annotations

import json

from . import config
from .graph import Graph, GraphError

PAGE_FIELDS = "id,name,access_token,tasks,instagram_business_account{id,username,name}"


def pages_via_me(g: Graph) -> list[dict]:
    try:
        return list(g.paged("me/accounts", params={"fields": PAGE_FIELDS}))
    except GraphError:
        return []


def pages_via_business(g: Graph) -> list[dict]:
    """System-user tokens often return nothing from /me/accounts.

    Walk the businesses the token administers and read their owned pages.
    """
    out: list[dict] = []
    try:
        businesses = list(g.paged("me/businesses", params={"fields": "id,name"}))
    except GraphError:
        return out
    for biz in businesses:
        for edge in ("owned_pages", "client_pages"):
            try:
                for page in g.paged(f"{biz['id']}/{edge}", params={"fields": PAGE_FIELDS}):
                    page["business"] = biz.get("name")
                    out.append(page)
            except GraphError:
                continue
    return out


def page_by_id(g: Graph, page_id: str) -> dict | None:
    try:
        return g.get(page_id, params={"fields": PAGE_FIELDS})
    except GraphError:
        return None


def discover(g: Graph, explicit_page_id: str | None = None) -> list[dict]:
    seen: dict[str, dict] = {}
    for page in pages_via_me(g) + pages_via_business(g):
        pid = page.get("id")
        if pid and pid not in seen:
            seen[pid] = page
    if explicit_page_id and explicit_page_id not in seen:
        page = page_by_id(g, explicit_page_id)
        if page:
            seen[page["id"]] = page
    return list(seen.values())


def normalise(pages: list[dict]) -> list[dict]:
    out = []
    for p in pages:
        ig = p.get("instagram_business_account") or {}
        out.append(
            {
                "page_id": p.get("id"),
                "page_name": p.get("name"),
                "page_token": p.get("access_token"),
                "has_page_token": bool(p.get("access_token")),
                "tasks": p.get("tasks") or [],
                "ig_id": ig.get("id"),
                "ig_username": ig.get("username"),
                "business": p.get("business"),
            }
        )
    return sorted(out, key=lambda r: (r["page_name"] or "").lower())


def save(rows: list[dict]) -> None:
    config.ensure_state()
    config.ACCOUNTS_PATH.write_text(json.dumps(rows, indent=2), encoding="utf-8")


def load() -> list[dict]:
    if not config.ACCOUNTS_PATH.is_file():
        return []
    return json.loads(config.ACCOUNTS_PATH.read_text(encoding="utf-8"))


def redacted(rows: list[dict]) -> list[dict]:
    """Same rows with the page tokens removed, safe to print."""
    out = []
    for r in rows:
        c = dict(r)
        c.pop("page_token", None)
        out.append(c)
    return out


def find(rows: list[dict], needle: str) -> dict | None:
    """Match a page or IG account by id, page name, or @handle."""
    key = needle.strip().lstrip("@").lower()
    for r in rows:
        candidates = {
            str(r.get("page_id") or "").lower(),
            str(r.get("ig_id") or "").lower(),
            str(r.get("page_name") or "").lower(),
            str(r.get("ig_username") or "").lower(),
        }
        if key in candidates:
            return r
    return None


def run(explicit_page_id: str | None = None) -> list[dict]:
    g = Graph(config.publish_token())
    rows = normalise(discover(g, explicit_page_id))
    save(rows)
    return rows
