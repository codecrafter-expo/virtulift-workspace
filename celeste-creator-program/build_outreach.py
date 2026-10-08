#!/usr/bin/env python
"""Build the creator sample outreach pack for Celeste L'Amour.

One message per creator: six rotating wordings (chosen deterministically from the name, so
re-running never reshuffles anyone) plus an opening line written from what that person
actually said. Wording lives in message_template.py, personal lines in hooks.json.

Run:  python build_outreach.py
Out:  outreach/<group>.md  +  creator_sample_codes.csv

Scope is re-read from the Trybe dashboard each pass; the lists below are that snapshot.
"""
import csv
import os

from message_template import (AMOUNT, CREATOR_PRICE, EXPIRES_EXACT, PRODUCT_URL,
                              VARIANTS, load_hooks, render, to_code, variant_for)

OUT_DIR = "outreach"
_HERE = os.path.dirname(os.path.abspath(__file__))

# --- scope: full re-scan of the Trybe dashboard, 2026-08-31 ------------------------
# Discovery > Messages: 144 rows, 117 Requested. 111 already show OUR reply, leaving these.
MESSAGED = [
    "Bethany Blume",
    "Elisabeth Ross",
    "Anagricel Santana",
    "Ashlee Kamara",
    "Kayli H.",
    "Evanjalees Dennison",
    "Heather Manahan",
    "Leah Torres"
]

# Discovery > Inbox: 129 rows / 129 unique. No message thread in either direction.
NO_CONTACT = []

# The 26 "Invited" rows are excluded from both groups: those are our outbound invites that
# nobody has answered, so a sample code would land before they have said they are interested.

COLD = {"inbox-no-contact"}   # groups where WE open the conversation
SAMPLE = set()                # groups waiting on a free sample (state the policy)

GROUPS = [
    ("messaged-us", "Discovery > Messages - they wrote, no reply from us", MESSAGED),
    ("inbox-no-contact", "Discovery > Inbox - applied, no contact either way", NO_CONTACT),
]

# Already contacted - excluded from every group. Evidence, strongest first:
#   1. redeemed in Shopify (asyncUsageCount >= 1) - they used it, so they got it
#   2. OUR message is the visible one in their thread (code, welcome, or check-in)
#   3. they thanked us for the code, or confirmed the order, in their own words
ALREADY_SENT = set(
    l.strip() for l in open(os.path.join(_HERE, "_sent_codes.txt"), encoding="utf-8")
    if l.strip())

HEADER = """# {title}

{n} messages, ready to send. Product: {url}

Each message uses one of six wordings (picked from the name, so re-running is stable) plus
an opening line drawn from what that person actually wrote. They are deliberately NOT
identical - a stack of byte-identical DMs reads as a bot blast.

**Amount: 1 Legging** is load-bearing: the Shopify discount is -$29.95 once per ORDER, not
per item, so a second pair is full price.

**No expiry.** On 2026-08-31 every code expired at 1am and creators were sent dead ones.
The codes now have NO end date. Urgency in the copy comes only from things that are true:
one use, held under their name, limited creator slots, and colourways that really are sold
out. Do NOT put a written deadline back in unless you also set endsAt to match it.

Trybe's Brand API has no messaging endpoint, so these go out by hand in each person's thread.

---

"""


def main():
    hooks = load_hooks()
    os.makedirs(OUT_DIR, exist_ok=True)
    all_rows, no_hook, skipped, per_group = [], [], [], {}
    variant_use = {i: 0 for i in range(len(VARIANTS))}

    for slug, title, names in GROUPS:
        rows = []
        for n in names:
            code = to_code(n)
            if code in ALREADY_SENT:
                skipped.append(n)
                continue
            rows.append({"group": slug, "creator_name": n, "discount_code": code,
                         "creator_price": CREATOR_PRICE, "amount": AMOUNT,
                         "expires": EXPIRES_EXACT})
            variant_use[variant_for(n)] += 1
            if slug not in COLD and not (hooks.get(n) or "").strip():
                no_hook.append(n)

        with open(os.path.join(OUT_DIR, f"{slug}.md"), "w", encoding="utf-8") as fh:
            fh.write(HEADER.format(title=title, n=len(rows), url=PRODUCT_URL))
            for r in rows:
                fh.write(f"## {r['creator_name']}\n\n```\n"
                         f"{render(r['discount_code'], r['creator_name'], hooks, cold=slug in COLD, sample=slug in SAMPLE)}\n```\n\n")
        per_group[slug] = len(rows)
        all_rows.extend(rows)

    with open("creator_sample_codes.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(all_rows[0].keys()))
        w.writeheader()
        w.writerows(all_rows)

    codes = [r["discount_code"] for r in all_rows]
    assert len(codes) == len(set(codes)), "duplicate discount code generated"

    print(f"{len(all_rows)} messages across {len(GROUPS)} files in {OUT_DIR}/")
    for slug, _, names in GROUPS:
        print(f"  {slug:18} {per_group[slug]:3}  (of {len(names)}; rest already contacted)")
    print("\nwording spread:", ", ".join(f"v{i+1}={c}" for i, c in variant_use.items()))
    if no_hook:
        print(f"\nno personal line ({len(no_hook)}): {', '.join(no_hook)}")
    if skipped:
        print(f"\nexcluded - already contacted ({len(skipped)}): {', '.join(sorted(skipped))}")
    print(f"\nexclusion list: {len(ALREADY_SENT)} people")
    print("wrote: creator_sample_codes.csv")


if __name__ == "__main__":
    main()
