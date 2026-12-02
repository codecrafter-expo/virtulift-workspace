# -*- coding: utf-8 -*-
"""Draft the two Gymshark-sourced leggings that carry the Celeste vendor.

The prune keys "Gymshark" off the vendor field, and these two say
Celeste L'Amour there, so the rule kept them. Their handles are
gymshark-adapt-animal-leggings-legging and gymshark-storm-seamless-leggings-...,
i.e. Gymshark in the public URL, and the owner asked for them to go too
(2026-12-01).

usage: python draft_gymshark_handles.py [--confirm] [--rollback]
"""
import datetime, io, json, sys
sys.path.insert(0, r"C:\Users\keita\AppData\Local\Temp\claude\becbb8ec49427274"
                   r"\9b549e8a-fd92-4a4f-9d2a-8b2363dec80e\scratchpad")
import mr_lib  # noqa: E402

IDS = ["7963841167411", "7963839234099"]
CONFIRM = "--confirm" in sys.argv
ROLLBACK = "--rollback" in sys.argv
WANT = "ACTIVE" if ROLLBACK else "DRAFT"

Q = """query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product {
  id legacyResourceId title handle status vendor productType } } }"""
M = """mutation($input:ProductInput!){ productUpdate(input:$input){
  product{ id status } userErrors{ field message } } }"""

gids = ["gid://shopify/Product/%s" % i for i in IDS]
before = mr_lib.gql(Q, {"ids": gids})["nodes"]
for p in before:
    print("%-14s %-9s %-34s vendor=%-16s %s"
          % (p["legacyResourceId"], p["status"], p["title"][:34], p["vendor"][:16], p["handle"][:44]))
stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
io.open("gymshark-handles-before-%s.json" % stamp, "w", encoding="utf-8", newline="\n").write(
    json.dumps(before, indent=1) + "\n")

if all(p["status"] == WANT for p in before):
    raise SystemExit("already %s - nothing to do" % WANT)
print("")
print("would set both to %s" % WANT)
if not CONFIRM:
    print("DRY RUN - pass --confirm")
    raise SystemExit(0)

for p in before:
    res = mr_lib.gql(M, {"input": {"id": p["id"], "status": WANT}})["productUpdate"]
    assert not res["userErrors"], res["userErrors"]
    print("   %s -> %s" % (p["legacyResourceId"], res["product"]["status"]))

after = mr_lib.gql(Q, {"ids": gids})["nodes"]
ok = all(p["status"] == WANT for p in after)
io.open("gymshark-handles-after-%s.json" % stamp, "w", encoding="utf-8", newline="\n").write(
    json.dumps(after, indent=1) + "\n")
print("")
print("both now %s" % WANT if ok else "*** MISMATCH: %s" % [(p["legacyResourceId"], p["status"]) for p in after])
raise SystemExit(0 if ok else 1)
