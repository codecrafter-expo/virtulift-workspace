"""Evidence for blocker 3: a DRAFT product cannot be previewed on an unpublished theme.

Shopify's draft-product preview url pins the session to the MAIN theme. This tries the
three orderings that might work - theme first, product first, and both in one url - and
reports which theme actually rendered. It is the reason the owner's preview link uses
?view=square-hero-v6 on the V3 product instead.

The preview key is fetched from the Admin API at run time rather than stored here; it is
a bearer token for the draft product.

Tagged CelesteQAbot. Read-only.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sapi  # noqa: E402

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
EV = ROOT / "build" / "evidence"
V6_GID = "gid://shopify/Product/8045043548211"
THEME = "146906644531"
HANDLE = "ultrasculpt-high-waisted-tummy-control-leggings-v6-0"
DESKTOP_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
              "Chrome/140.0.0.0 Safari/537.36")


def main():
    preview = sapi.gql(
        "query($id: ID!){ product(id:$id){ status onlineStoreUrl onlineStorePreviewUrl } }",
        {"id": V6_GID})["product"]
    print("V6 status:", preview["status"], "| public url:", preview["onlineStoreUrl"])
    url = preview["onlineStorePreviewUrl"]
    if not url:
        raise SystemExit("no preview url returned")
    host = "https://" + url.split("/")[2]

    attempts = {
        "preview_key_then_theme": [url, f"{host}/products/{HANDLE}?preview_theme_id={THEME}"],
        "theme_then_preview_key": [f"{host}/?preview_theme_id={THEME}", url, f"{host}/products/{HANDLE}"],
        "combined": [f"{url}&preview_theme_id={THEME}", f"{host}/products/{HANDLE}?preview_theme_id={THEME}"],
    }

    results = {"v6_status": preview["status"], "v6_public_url": preview["onlineStoreUrl"],
               "preview_host": host, "attempts": {}}
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for name, urls in attempts.items():
            ctx = b.new_context(viewport={"width": 1440, "height": 1000},
                                user_agent=celeste_qa_ua.tag(DESKTOP_UA))
            page = ctx.new_page()
            for u in urls:
                page.goto(u, wait_until="domcontentloaded", timeout=120000)
            page.wait_for_timeout(4000)
            theme = page.evaluate("() => window.Shopify && window.Shopify.theme")
            results["attempts"][name] = {
                "rendered_theme_id": theme and theme.get("id"),
                "rendered_theme_role": theme and theme.get("role"),
                "offer_module_present": page.locator("#usv6").count(),
            }
            print(f"  {name:24} theme={theme and theme.get('id')} ({theme and theme.get('role')}) "
                  f"module={page.locator('#usv6').count()}")
            ctx.close()
        b.close()

    results["conclusion"] = (
        "Every ordering renders the MAIN theme, so the draft product cannot be shown with "
        "the unpublished V6 theme."
        if all(str(a["rendered_theme_id"]) != THEME for a in results["attempts"].values())
        else "At least one ordering did render the V6 theme.")
    print(results["conclusion"])
    (EV / "draft-preview-probe.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("wrote", EV / "draft-preview-probe.json")


if __name__ == "__main__":
    main()
