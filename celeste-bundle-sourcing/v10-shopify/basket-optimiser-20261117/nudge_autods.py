"""Make an order emit an update so AutoDS re-reads its lines.

    python -I nudge_autods.py                 # which rewritten orders are short
    python -I nudge_autods.py #1256 --send    # nudge one

Why this exists
---------------
AutoDS imports an order's lines when it reads the order, and it does NOT
reliably re-read after an order edit. On 2026-12-02 the rewritten supplier
lines on #1256 - both the legging single and the bra three-pack - were missing
from the Orders tab hours after the edit, and #1273 was missing its bra pack,
while its legging lines had arrived and were already Ordered. The Orders tab
has no sync or refresh control of its own.

Adding a tag writes the order again, which emits orders/updated. That is the
only lever on this side. It is additive and reversible, and the tag says why it
is there.

This does not guarantee AutoDS acts - it guarantees Shopify announced the
change. Check the Orders tab afterwards; do not assume.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import watch_orders as W

TAG = "autods-resync"

Q = """query($q: String!) { orders(first: 5, query: $q) { nodes { id name tags } } }"""
ADD = """mutation($id: ID!, $tags: [String!]!) {
  tagsAdd(id: $id, tags: $tags) { userErrors { field message } } }"""
REMOVE = """mutation($id: ID!, $tags: [String!]!) {
  tagsRemove(id: $id, tags: $tags) { userErrors { field message } } }"""


def nudge(name, send):
    o = W.gql(Q, {"q": "name:%s" % name})["orders"]["nodes"][0]
    print("%-7s tags: %s" % (o["name"], ", ".join(o["tags"]) or "-"))
    if not send:
        print("   dry run - pass --send to write the tag")
        return
    # Remove first if present, so the write is always a real change.
    if TAG in o["tags"]:
        W.gql(REMOVE, {"id": o["id"], "tags": [TAG]})
    e = W.gql(ADD, {"id": o["id"], "tags": [TAG]})["tagsAdd"]["userErrors"]
    print("   %s" % ("tagged %s - Shopify has announced the change" % TAG
                     if not e else "FAILED %s" % json.dumps(e)))


def main():
    names = [a for a in sys.argv[1:] if a.startswith("#")]
    send = "--send" in sys.argv
    if not names:
        print(__doc__)
        return 1
    for n in names:
        nudge(n, send)
    return 0


if __name__ == "__main__":
    sys.exit(main())
