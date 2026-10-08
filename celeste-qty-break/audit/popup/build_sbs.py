"""Build every sbs_<state>_<vp>.png composite (TC left, Celeste right, same scale)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sbs import compose, SHOTS

VPN = {"m": "390", "m375": "375", "d": "1440"}


def tc6key(vp):          # the first tc6 m run labelled its states t3 (default tier); later runs use t6
    return "t3" if vp == "m" and os.path.exists(os.path.join(SHOTS, "tc6_m_builder_empty_t3.png")) else "t6"


def pairs():
    out = []
    for vp in ("m", "m375", "d"):
        k6 = tc6key(vp)
        P = [
            ("builder_empty_3pack", "tc3_%s_builder_empty_t3" % vp, "us_%s_builder_empty_t3" % vp, "Custom Pack -> empty slots"),
            ("builder_filled_3pack", "tc3_%s_builder_filled_t3" % vp, "us_%s_builder_filled_t3" % vp, "Customize -> pre-filled"),
            ("builder_empty_6pack", "tc6_%s_builder_empty_%s" % (vp, k6), "us_%s_builder_empty_t6" % vp, "6-Pack, Custom Pack -> empty"),
            ("builder_filled_6pack", "tc6_%s_builder_filled_%s" % (vp, k6), "us_%s_builder_filled_t6" % vp, "6-Pack, Customize -> pre-filled"),
            ("popup_add_nosize", "tc3_%s_popup_add_nosize_t3" % vp, "us_%s_popup_add_nosize_t3" % vp, "popup: add, no size"),
            ("popup_add_picked", "tc3_%s_popup_add_picked_t3" % vp, "us_%s_popup_add_picked_t3" % vp, "popup: new colour + M picked"),
            ("popup_edit", "tc3_%s_popup_edit_t3" % vp, "us_%s_popup_edit_t3" % vp, "popup: edit (filled slot)"),
            ("popup_add_sized", ("tc3_%s_popup_add_sized_t3" % vp) if vp != "m" else ("tc6_m_popup_add_sized_%s" % k6), "us_%s_popup_add_sized_t3" % vp, "popup: add after size M chosen"),
            ("sheet_add_nosize", "tc3_%s_popup_add_nosize_t3_sheet" % vp, "us_%s_popup_add_nosize_t3_sheet" % vp, "sheet only: add, no size"),
            ("sheet_add_picked", "tc3_%s_popup_add_picked_t3_sheet" % vp, "us_%s_popup_add_picked_t3_sheet" % vp, "sheet only: colour + M"),
            ("sheet_edit", "tc3_%s_popup_edit_t3_sheet" % vp, "us_%s_popup_edit_t3_sheet" % vp, "sheet only: edit"),
            ("popup_edit_6pack", "tc6_%s_popup_edit_%s" % (vp, k6), "us_%s_popup_edit_t6" % vp, "6-Pack popup: edit"),
        ]
        if vp == "d":
            P.append(("hover_filled", "tc3_d_hover_filled_t3", "sc_d_hover_filled_t3", "desktop hover on a filled slot"))
            P.append(("hover_filled_6pack", "tc6_d_hover_filled_t6", "sc_d_hover_filled_t6", "6-Pack desktop hover"))
        if vp == "m":
            P.append(("popup_add_picked_scrunch", "tc3_m_popup_add_picked_t3", "sc_m_popup_add_picked_t3", "Sculpt Scrunch popup: colour + M"))
            P.append(("builder_filled_scrunch", "tc3_m_builder_filled_t3", "sc_m_builder_filled_t3", "Sculpt Scrunch pre-filled"))
        for state, l, r, what in P:
            out.append((state, vp, l, r, what))
    return out


if __name__ == "__main__":
    made, missing = [], []
    for state, vp, l, r, what in pairs():
        lp, rp = os.path.join(SHOTS, l + ".png"), os.path.join(SHOTS, r + ".png")
        if not (os.path.exists(lp) and os.path.exists(rp)):
            missing.append((state, vp, l if not os.path.exists(lp) else "", r if not os.path.exists(rp) else ""))
            continue
        lsite = "TC 6-Pack" if l.startswith("tc6") else "TC 3-Pack"
        rsite = ("Celeste Scrunch" if r.startswith("sc_") else "Celeste UltraSculpt") + (" 6-Pack" if r.endswith("t6") or "_t6_" in r else " 3-Pack")
        made.append(compose(state, vp, lp, rp, "%s  %s  %s" % (lsite, VPN[vp], what), "%s  %s" % (rsite, VPN[vp])))
    print(len(made), "composites")
    for m in missing:
        print("missing", m)
