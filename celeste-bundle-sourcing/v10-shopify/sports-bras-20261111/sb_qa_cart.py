# -*- coding: utf-8 -*-
"""Live cart QA: sports-bra pack + optional protection, all three legging tiers.

Everything goes through the real UI; no fabricated cart items, no checkout, no order.
A 429 stops the affected tier and is recorded as a gap rather than retried.
"""
import json
import sys
import time

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

URL = ("https://celestelamour.com/products/"
       "ultrasculpt-high-waisted-tummy-control-leggings-v10-0?no_popup=1")
BRA_PID = 8065744306227
PROT_VID = 45331661324339
LEGS = {1: 6495, 2: 11495, 3: 15995}
BRA = 3995
PROT = 299
TOG = "[data-sb-protection-toggle]"

WAIT_TOGGLE = """({s, t}) => {
  const i = document.querySelector(s);
  const a = document.querySelector('[data-sb-total]');
  if (!i || !a) return false;
  const on = i.matches('[role=switch]')
    ? i.getAttribute('aria-checked') === 'true' : i.checked;
  return on && a.textContent.trim() === t;
}"""
WAIT_TOTAL = """t => document.querySelector('[data-sb-total]').textContent.trim() === t"""
GET_CART = """async () => await (await fetch('/cart.js')).json()"""


def money(cents):
    return "$%0.2f" % (cents / 100.0)


def main():
    res, gaps = [], []
    with sync_playwright() as p:
        br = p.chromium.launch(channel="msedge")
        for tier in (1, 2, 3):
            base = LEGS[tier]
            row = {"tier": tier,
                   "expectOn": base + BRA + PROT, "expectOff": base + BRA}
            ctx = br.new_context(viewport={"width": 393, "height": 852},
                                 is_mobile=True, has_touch=True,
                                 service_workers="block")
            pg = ctx.new_page()
            pg.set_default_timeout(45000)
            try:
                pg.goto(URL, wait_until="domcontentloaded", timeout=90000)
                th = pg.evaluate("window.Shopify.theme")
                assert str(th["id"]) == "146022301747", th
                assert th["role"] == "main", th
                pg.wait_for_timeout(3000)
                pg.evaluate("fetch('/cart/clear.js', {method:'POST'})")
                pg.wait_for_timeout(800)

                # leggings, through the PDP UI
                pg.locator("label.v10-offer-option:has("
                           "input[data-v10-offer-choice='%d'])" % tier).click()
                pg.locator("button[data-v10-preset]").last.click()
                for pos, val in (("2", "7/8 Length"), ("3", "S")):
                    pg.locator(".clx-v10 .pdp-option-selector"
                               "[data-option-position='%s']"
                               "[data-option-value='%s']:visible"
                               % (pos, val)).first.click()
                with pg.expect_response(
                        lambda r: "/cart/add" in r.url
                        and r.request.method == "POST") as a1:
                    pg.locator("[data-clx-atc]:visible").first.click()
                assert a1.value.status == 200, "leggings add %s" % a1.value.status
                pg.wait_for_selector("[data-sb-cart].is-open")
                pg.wait_for_timeout(1200)

                # sports-bra pack, through the cart UI
                pg.locator(".sb-up--bras").wait_for(state="visible")
                opts = pg.locator("[data-sb-bra-pack] option").evaluate_all(
                    "els => els.map(e => e.value)")
                picks = [o for o in opts if o]
                row["packOptions"] = len(picks)
                pg.locator("[data-sb-bra-pack]").select_option(picks[0])
                pg.locator("[data-sb-bra-size]").select_option("M")
                with pg.expect_response(
                        lambda r: "/cart/add.js" in r.url
                        and r.request.method == "POST") as a2:
                    pg.locator("[data-sb-add-bra]").click()
                assert a2.value.status == 200, "bra add %s" % a2.value.status
                pg.wait_for_function(
                    'document.querySelectorAll(".sb-line--bra").length === 3')
                pg.wait_for_timeout(900)

                c = pg.evaluate(GET_CART)
                nat = [i for i in c["items"] if i["product_id"] == BRA_PID]
                row["nativeBraLines"] = len(nat)
                row["nativeBraQty"] = nat[0]["quantity"] if nat else None
                row["nativeBraCents"] = nat[0]["final_line_price"] if nat else None
                row["visualBraRows"] = pg.locator(".sb-line--bra").count()
                free = pg.locator(
                    ".sb-line--bra .sb-line__now--free").all_text_contents()
                row["braFreeRows"] = free

                # protection defaults ON
                pg.wait_for_function(
                    WAIT_TOGGLE,
                    arg={"s": TOG, "t": money(base + BRA + PROT)})
                on = pg.evaluate(GET_CART)
                row["totalOn"] = on["total_price"]
                pl = [i for i in on["items"] if i["variant_id"] == PROT_VID]
                row["protectionLines"] = len(pl)
                row["protectionShips"] = pl[0]["requires_shipping"] if pl else None

                # opt out, then reload to prove persistence
                tog = pg.locator(TOG)
                if tog.get_attribute("role") == "switch":
                    tog.click()
                else:
                    tog.set_checked(False)
                pg.wait_for_function(WAIT_TOTAL, arg=money(base + BRA))
                row["totalOff"] = pg.evaluate(GET_CART)["total_price"]
                pg.reload(wait_until="domcontentloaded", timeout=90000)
                pg.wait_for_timeout(3500)
                rel = pg.evaluate(GET_CART)
                row["totalAfterReload"] = rel["total_price"]
                row["optOutPersisted"] = rel["total_price"] == base + BRA

                # removing one visual bra row removes the whole native pack
                pg.evaluate(
                    "document.querySelector('.hl-hdr__bag, [data-sb-open]')"
                    " && document.querySelector("
                    "'.hl-hdr__bag, [data-sb-open]').click()")
                pg.wait_for_timeout(1800)
                pg.locator(".sb-line--bra [data-sb-remove-set], "
                           ".sb-line--bra [data-sb-remove], "
                           ".sb-line--bra .sb-line__rm").first.click()
                pg.wait_for_timeout(2500)
                after = pg.evaluate(GET_CART)
                row["afterBraRemoval"] = after["total_price"]
                row["braGoneEntirely"] = not any(
                    i["product_id"] == BRA_PID for i in after["items"])

                row["pass"] = bool(
                    row["nativeBraLines"] == 1 and row["nativeBraQty"] == 1
                    and row["nativeBraCents"] == BRA
                    and row["visualBraRows"] == 3 and len(free) == 2
                    and row["totalOn"] == base + BRA + PROT
                    and row["totalOff"] == base + BRA
                    and row["optOutPersisted"] and row["braGoneEntirely"]
                    and row["protectionLines"] == 1
                    and row["protectionShips"] is False)
                print("  tier%d nativeBra=%sx%s %s | rows=%s free=%s | ON=%s OFF=%s "
                      "reload=%s | removed=%s  %s"
                      % (tier, row["nativeBraLines"], row["nativeBraQty"],
                         money(row["nativeBraCents"] or 0), row["visualBraRows"],
                         len(free), money(row["totalOn"]), money(row["totalOff"]),
                         money(row["totalAfterReload"]), row["braGoneEntirely"],
                         "PASS" if row["pass"] else "FAIL"), flush=True)
                pg.screenshot(path="sbqa-cart-tier%d.png" % tier)
            except Exception as exc:
                row["error"] = str(exc)[:200]
                row["pass"] = False
                gaps.append("tier%d: %s" % (tier, str(exc)[:120]))
                print("  tier%d STOPPED: %s" % (tier, str(exc)[:150]), flush=True)
            finally:
                try:
                    pg.evaluate("fetch('/cart/clear.js', {method:'POST'})")
                except Exception:
                    pass
                res.append(row)
                ctx.close()
                time.sleep(6)
        br.close()

    with open("sbqa-cart.json", "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"results": res, "gaps": gaps}, indent=2) + "\n")
    ok = all(r.get("pass") for r in res)
    print("\n%s" % ("PASS - all three tiers" if ok else "gaps: %s" % gaps))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
