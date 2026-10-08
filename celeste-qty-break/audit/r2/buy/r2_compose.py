"""Side-by-side composites for round 2: TC on the left, Celeste (UltraSculpt, Sculpt Scrunch) on the right, same scale,
labelled. Inputs: audit/shots/r2buy (fresh) + a few round-1 TC captures (audit/shots/type, audit/shots/buy). Output: audit/r2/buy/sbs_*.png"""
import os
from PIL import Image, ImageDraw, ImageFont

A = r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit"
RAW = os.path.join(A, "shots", "r2buy")
OUT = os.path.join(A, "r2", "buy")
try:
    FONT = ImageFont.truetype(r"C:/Windows/Fonts/arialbd.ttf", 22)
    SMALL = ImageFont.truetype(r"C:/Windows/Fonts/arial.ttf", 18)
except Exception:
    FONT = SMALL = ImageFont.load_default()


def p(*parts):
    return os.path.join(*parts)


def panel(path, label, sub=""):
    if not path or not os.path.exists(path):
        return None
    im = Image.open(path).convert("RGB")
    head = 58 if sub else 34
    out = Image.new("RGB", (im.width, im.height + head), "white")
    d = ImageDraw.Draw(out)
    d.rectangle([0, 0, im.width, head - 2], fill=(238, 238, 238))
    d.text((8, 6), label, fill=(0, 0, 0), font=FONT)
    if sub:
        d.text((8, 33), sub, fill=(70, 70, 70), font=SMALL)
    out.paste(im, (0, head))
    return out


def stack(panels, name, note=""):
    ps = [x for x in panels if x is not None]
    if len(ps) < 2:
        print("skip", name, "(missing inputs)")
        return None
    gap = 16
    w = sum(x.width for x in ps) + gap * (len(ps) - 1)
    h = max(x.height for x in ps) + (30 if note else 0)
    out = Image.new("RGB", (w, h), (255, 255, 255))
    x = 0
    for q in ps:
        out.paste(q, (x, 0))
        x += q.width + gap
        if x < w:
            ImageDraw.Draw(out).rectangle([x - gap // 2 - 1, 0, x - gap // 2, h], fill=(200, 0, 0))
    if note:
        ImageDraw.Draw(out).text((8, h - 26), note, fill=(150, 0, 0), font=SMALL)
    path = p(OUT, name + ".png")
    out.save(path)
    print("wrote", path)
    return path


def vstack(paths):
    ims = [Image.open(x).convert("RGB") for x in paths if x and os.path.exists(x)]
    if not ims:
        return None
    w = max(i.width for i in ims); h = sum(i.height for i in ims) + 10 * (len(ims) - 1)
    out = Image.new("RGB", (w, h), "white"); y = 0
    for i in ims:
        out.paste(i, (0, y)); y += i.height + 10
    tmp = p(RAW, "_tmp_%d.png" % abs(hash(tuple(paths))))
    out.save(tmp)
    return tmp


TCN = {"tc1": "Singles", "tc3": "3-Pack", "tc6": "6-Pack"}
VPN = {"m": "390", "m375": "375", "d": "1440"}


def trio(name, vp, tc, tcstate, clstate, sub_tc="", note=""):
    tcp = p(RAW, "tc_%s_%s_%s.png" % (tc, vp, tcstate))
    us = p(RAW, "cl_us_%s_%s.png" % (vp, clstate)); sc = p(RAW, "cl_sc_%s_%s.png" % (vp, clstate))
    return stack([panel(tcp, "TC %s @%s" % (TCN[tc], VPN[vp]), sub_tc or tcstate),
                  panel(us, "Celeste UltraSculpt @%s" % VPN[vp], clstate),
                  panel(sc, "Celeste Scrunch @%s" % VPN[vp], clstate)], "sbs_%s_%s" % (name, vp), note)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for vp in ("m", "d"):
        trio("single-nosize", vp, "tc1", "nosize", "s1_nosize")
        trio("single-M", vp, "tc1", "M", "s1_M")
        trio("3pack-nosize", vp, "tc3", "nosize", "p3_nosize", note="390: Celeste's Apply Code runs past the column (clipped at the screen edge)" if vp == "m" else "")
        trio("3pack-M", vp, "tc3", "M", "p3_M")
        trio("6pack-nosize", vp, "tc6", "nosize", "p6_nosize")
        trio("6pack-M", vp, "tc6", "M", "p6_M")
        trio("custom3", vp, "tc3", "custom", "c3_empty", sub_tc="Custom Pack (applied)")
        trio("custom6", vp, "tc6", "custom", "c6_empty", sub_tc="Custom Pack")
        trio("loading", vp, "tc3", "loading", "loading")
        trio("applied-3pack", vp, "tc3", "applied", "a_p3")
        trio("applied-6pack", vp, "tc6", "applied", "a_p6")
        trio("applied-single", vp, "tc1", "applied", "a_s1")
    trio("single-qty3", "m", "tc1", "q3", "s1_q3", note="qty 3: both rows stay per item; Celeste's badge follows the real cart (BXGY)")
    trio("applied-single-qty3", "m", "tc1", "applied", "a_s1_q3", sub_tc="applied (qty 1)", note="Scrunch x3 + FALLSALE = $63.92 cart: no badge (correct); UltraSculpt x3 = $79.84: badge")
    for st, cl in (("3pack-nosize", "p3_nosize"), ("3pack-M", "p3_M"), ("applied-3pack", "a_p3"), ("loading", "loading")):
        trio(st, "m375", "tc3", st.replace("3pack-", "").replace("applied-3pack", "applied").replace("nosize", "nosize"), cl)
    for vp in ("m", "m375"):
        tc = "tc3"
        stack([panel(p(RAW, "tc_%s_%s_sticky.png" % (tc, vp)), "TC sticky @%s" % VPN[vp], "past the buy box"),
               panel(p(RAW, "cl_us_%s_sticky.png" % vp), "Celeste UltraSculpt @%s" % VPN[vp], "past the buy box"),
               panel(p(RAW, "cl_sc_%s_sticky.png" % vp), "Celeste Scrunch @%s" % VPN[vp], "past the buy box")], "sbs_sticky_%s" % vp)
        stack([panel(p(RAW, "tc_%s_%s_sticky_bar.png" % (tc, vp)), "TC bar", ""),
               panel(p(RAW, "cl_us_%s_sticky_bar.png" % vp), "Celeste bar", "")], "sbs_sticky-bar_%s" % vp)
    stack([panel(p(A, "shots", "buy", "tc3_m_below_a2c.png"), "TC 3-Pack @390 (round 1)", "12px to Insiders Club"),
           panel(p(RAW, "cl_us_m_below.png"), "Celeste UltraSculpt @390", "26px to the cross-sell tabs")], "sbs_below-button_m")
    # fix preview F1 (code row) on the worst case: Scrunch 6-Pack at 390
    for q in ("t1", "t3", "t6"):
        stack([panel(p(RAW, "tc_tc6_m_nosize.png" if q == "t6" else ("tc_tc3_m_nosize.png" if q == "t3" else "tc_tc1_m_nosize.png")), "TC @390", ""),
               panel(p(RAW, "cl_sc_m_dc_before_%s.png" % q), "Celeste Scrunch now", "button 140px, overflows"),
               panel(p(RAW, "cl_sc_m_dc_after2_%s.png" % q), "Celeste with F1", "track minmax(0,1fr), btn min 92px")], "sbs_fixpreview-coderow-%s_m" % q)
    # typography blocks: TC round-1 blocks vs Celeste fresh blocks (tiers, colours, price, delivery, button)
    TB = p(A, "shots", "type", "blocks"); CB = p(RAW, "blocks")
    for vp in ("m", "d"):
        tc = vstack([p(TB, "tc3_default_%s_%d.png" % (vp, i)) for i in (0, 1, 3, 4, 5)])
        cl = vstack([p(CB, "us_default3_%s_%d.png" % (vp, i)) for i in (0, 1, 3, 4, 5)])
        stack([panel(tc, "TC 3-Pack @%s (Sk-Modernist)" % VPN[vp], "round-1 capture"), panel(cl, "Celeste UltraSculpt @%s (Clx Pk Sans)" % VPN[vp], "fresh")], "sbs_type-blocks-3pack_%s" % vp)
        tc = vstack([p(TB, "tc1_default_%s_%d.png" % (vp, i)) for i in (0, 1, 3, 4, 5)])
        cl = vstack([p(CB, "us_default1_%s_%d.png" % (vp, i)) for i in (0, 1, 3, 4, 5)])
        stack([panel(tc, "TC Singles @%s" % VPN[vp], "round-1 capture"), panel(cl, "Celeste UltraSculpt @%s" % VPN[vp], "fresh")], "sbs_type-blocks-singles_%s" % vp)
        stack([panel(p(TB, "tc3_customize_M_%s_2.png" % vp), "TC 3-Pack bundle @%s" % VPN[vp], "round-1 capture"),
               panel(p(CB, "us_customize3_M_%s_2.png" % vp), "Celeste bundle @%s" % VPN[vp], "slot labels 11px on desktop (TC 12px)" if vp == "d" else "")], "sbs_type-bundle3_%s" % vp)
        stack([panel(p(TB, "tc6_customize_M_%s_2.png" % vp), "TC 6-Pack bundle @%s" % VPN[vp], "round-1 capture"),
               panel(p(CB, "us_customize6_M_%s_2.png" % vp), "Celeste bundle @%s" % VPN[vp], "")], "sbs_type-bundle6_%s" % vp)
    stack([panel(p(TB, "tc3_popup_edit_M_m_0.png"), "TC popup (edit, M) @390", "round-1 capture"),
           panel(p(RAW, "cl_us_m_popup_edit_M.png"), "Celeste popup (edit, M) @390", "")], "sbs_type-popup-edit_m")
    stack([panel(p(TB, "tc3_popup_edit_M_d_0.png"), "TC popup (edit, M) @1440", "round-1 capture"),
           panel(p(RAW, "cl_us_d_popup_edit_M.png"), "Celeste popup (edit, M) @1440", "")], "sbs_type-popup-edit_d")
    for f in os.listdir(RAW):
        if f.startswith("_tmp_"):
            os.remove(p(RAW, f))
