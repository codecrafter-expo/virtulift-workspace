# -*- coding: utf-8 -*-
"""Draft the denim, leopard and cargo-pocket leggings (owner, 2026-12-01).

These survived the catalogue prune because they are Celeste leggings; the owner
then asked for these three families to go too.

usage: python draft_named_leggings.py [--confirm] [--rollback]
"""
import datetime, io, json, sys
sys.path.insert(0, r"C:\Users\keita\AppData\Local\Temp\claude\becbb8ec49427274"
                   r"\9b549e8a-fd92-4a4f-9d2a-8b2363dec80e\scratchpad")
import mr_lib  # noqa: E402

IDS = ["7847311802419",  # Back-Pocket Denim Legging
       "7847325564979",  # Crossover Denim Legging
       "7847312818227",  # Denim Capri Legging
       "7847321829427",  # Luxe Denim Legging
       "7847410794547",  # Sculpt Leopard Legging
       "7847415087155"]  # Cargo Pocket Legging
CONFIRM = "--confirm" in sys.argv
ROLLBACK = "--rollback" in sys.argv
WANT = "ACTIVE" if ROLLBACK else "DRAFT"

Q = """query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product {
  id legacyResourceId title handle status vendor } } }"""
M = """mutation($input:ProductInput!){ productUpdate(input:$input){
  product{ id status } userErrors{ field message } } }"""
gids = ["gid://shopify/Product/%s" % i for i in IDS]
before = mr_lib.gql(Q, {"ids": gids})["nodes"]
for p in before:
    print("%-14s %-9s %s" % (p["legacyResourceId"], p["status"], p["title"]))
stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
io.open("named-leggings-before-%s.json" % stamp, "w", encoding="utf-8", newline="\n").write(
    json.dumps(before, indent=1) + "\n")
todo = [p for p in before if p["status"] != WANT]
if not todo:
    raise SystemExit("all already %s" % WANT)
print("")
print("would set %d to %s" % (len(todo), WANT))
if not CONFIRM:
    print("DRY RUN - pass --confirm")
    raise SystemExit(0)
for p in todo:
    res = mr_lib.gql(M, {"input": {"id": p["id"], "status": WANT}})["productUpdate"]
    assert not res["userErrors"], res["userErrors"]
    print("   %-14s -> %s  %s" % (p["legacyResourceId"], res["product"]["status"], p["title"]))
after = mr_lib.gql(Q, {"ids": gids})["nodes"]
io.open("named-leggings-after-%s.json" % stamp, "w", encoding="utf-8", newline="\n").write(
    json.dumps(after, indent=1) + "\n")
ok = all(p["status"] == WANT for p in after)
print("")
print("all %d now %s" % (len(after), WANT) if ok
      else "*** %s" % [(p["legacyResourceId"], p["status"]) for p in after])
raise SystemExit(0 if ok else 1)
