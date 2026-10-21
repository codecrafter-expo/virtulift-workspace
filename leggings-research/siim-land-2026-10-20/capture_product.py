import json
import re
import sys
from pathlib import Path

import celeste_qa_ua
from playwright.sync_api import sync_playwright


output = Path(__file__).parent / "evidence"
output.mkdir(parents=True, exist_ok=True)
sys.stdout.reconfigure(encoding="utf-8")
url = "https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0"

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True, channel="chrome")
    device = dict(playwright.devices["iPhone 13"])
    device["user_agent"] += " (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)"
    context = browser.new_context(**device)
    page = context.new_page()
    responses = []
    page.on("request", lambda request: responses.append({"url": request.url, "user_agent": request.headers.get("user-agent", "")}) if "celestelamour.com/products/" in request.url else None)
    page.goto(url, wait_until="domcontentloaded", timeout=90000)
    page.wait_for_timeout(5000)
    page.screenshot(path=str(output / "product-mobile-initial.png"))
    close_buttons = page.get_by_role("button", name=re.compile("close", re.I))
    for button in close_buttons.all():
        if button.is_visible():
            button.click()
    page.screenshot(path=str(output / "product-mobile-top.png"))
    page.screenshot(path=str(output / "product-mobile-full.png"), full_page=True)
    (output / "product-mobile.txt").write_text(page.locator("body").inner_text(), encoding="utf-8")
    media = page.locator("img").evaluate_all("elements => elements.map(element => ({alt: element.alt, src: element.currentSrc || element.src, width: element.naturalWidth, height: element.naturalHeight}))")
    (output / "product-media.json").write_text(json.dumps(media, indent=2), encoding="utf-8")
    (output / "mobile-capture.json").write_text(json.dumps({"url": page.url, "viewport": page.viewport_size, "request_evidence": responses}, indent=2), encoding="utf-8")
    page.get_by_text("High-Waisted Tummy Control Leggings", exact=True).first.scroll_into_view_if_needed()
    page.screenshot(path=str(output / "product-mobile-offer.png"))
    page.get_by_text("Product Highlights", exact=True).first.scroll_into_view_if_needed()
    page.screenshot(path=str(output / "product-mobile-features.png"))
    print(page.locator("body").inner_text()[:21000])
    print(json.dumps({"viewport": page.viewport_size, "store_request_user_agents": list(set(item["user_agent"] for item in responses))}))
    browser.close()
