"""Phase 2a - duplicate the source theme into an UNPUBLISHED V6 working theme.

The source theme is the one that actually renders V3 today: the MAIN theme, resolved
fresh rather than from a constant. themeDuplicate fails SILENTLY at Shopify's 20-theme
cap (newTheme:null with an EMPTY userErrors list), so this checks the theme count before
and after and refuses to report success without a new id.

Idempotent: if a theme with the target name already exists, it is reused.
Never publishes and never changes any theme's role.
"""
import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sapi  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
EV = ROOT / "build" / "evidence"
EV.mkdir(parents=True, exist_ok=True)

TARGET_NAME = "ULTRASCULPT V6 BUNDLE - draft (DO NOT PUBLISH)"


def main():
    before = sapi.themes()
    live = next(t for t in before if t["role"] == "MAIN")
    print(f"themes before: {len(before)}/{sapi.THEME_CAP}")
    print(f"source (MAIN): {sapi.num(live['id'])} {live['name']!r}")

    existing = [t for t in before if t["name"] == TARGET_NAME]
    if existing:
        t = existing[0]
        print(f"RESUME: target theme already exists -> {sapi.num(t['id'])} role={t['role']}")
        sapi.assert_not_live(t["id"])
        (EV / "v6-theme.json").write_text(json.dumps(
            {"theme_id": sapi.num(t["id"]), "name": t["name"], "role": t["role"],
             "source_theme_id": sapi.num(live["id"]), "resumed": True}, indent=2), encoding="utf-8")
        return

    if len(before) >= sapi.THEME_CAP:
        raise SystemExit(f"REFUSING: {len(before)} themes is at/over the {sapi.THEME_CAP} cap; "
                         "themeDuplicate would fail silently. Delete an obsolete theme first "
                         "(never 146022301747 / MAIN).")

    d = sapi.gql(
        """mutation($id: ID!, $name: String){
             themeDuplicate(id: $id, name: $name){
               newTheme{ id name role }
               userErrors{ field message }
             }
           }""",
        {"id": live["id"], "name": TARGET_NAME},
    )
    res = d["themeDuplicate"]
    print("themeDuplicate raw:", json.dumps(res))

    new = res.get("newTheme")
    if new is None:
        after = sapi.themes()
        raise SystemExit(
            f"themeDuplicate returned newTheme:null (userErrors={res.get('userErrors')}). "
            f"Theme count before={len(before)} after={len(after)}. Treating as FAILURE."
        )

    new_id = sapi.num(new["id"])
    # Duplication is async; wait for processing to finish before writing files into it.
    for _ in range(60):
        t = sapi.gql("query($id: ID!){ theme(id:$id){ id name role processing } }",
                     {"id": new["id"]})["theme"]
        if not t["processing"]:
            break
        time.sleep(5)
    else:
        print("WARNING: theme still processing after 5 minutes")

    after = sapi.themes()
    print(f"themes after: {len(after)}/{sapi.THEME_CAP}")
    if len(after) != len(before) + 1:
        raise SystemExit("theme count did not increase by exactly 1 - do not trust this duplicate")

    sapi.assert_not_live(new_id)
    print(f"V6 working theme: {new_id} role={t['role']} name={t['name']!r}")
    (EV / "v6-theme.json").write_text(json.dumps(
        {"theme_id": new_id, "name": t["name"], "role": t["role"],
         "source_theme_id": sapi.num(live["id"]), "source_theme_name": live["name"],
         "themes_before": len(before), "themes_after": len(after), "resumed": False},
        indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
