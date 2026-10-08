"""Final composite ranking (what a shopper perceives), written into font_ranking.json as final_rank."""
import json, os
D = r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit/data/type"
R = json.load(open(os.path.join(D, "font_ranking.json"), encoding="utf-8"))
for r in R["ranking"]:
    shape = (1 - r["shape_iou"]) * 100                     # letterforms: cannot be fixed in CSS
    width = 0.5 * r["width"]["meanAbs"] + 0.5 * r["width"]["p90"]   # as-is width error: mean and 90th percentile over 93 strings
    prop = abs(r["x_err"]) + 0.5 * abs(r["cap_err"])       # perceived size
    ink = (abs(r["ink_err400"]) + abs(r["ink_err700"])) / 2  # darkness at the plain 400/700 weights
    r["final_score"] = round(1.0 * shape + 1.0 * width + 1.0 * prop + 0.25 * ink + (25 if r["no_bold"] else 0), 2)
R["ranking"].sort(key=lambda r: r["final_score"])
for i, r in enumerate(R["ranking"], 1):
    r["final_rank"] = i
json.dump(R, open(os.path.join(D, "font_ranking.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("%3s %-22s %6s | %5s %5s %5s %5s | %6s %6s | %5s | %5s %5s | %6s %6s | %5s %5s | %s" % (
    "#", "font", "score", "mean", "p90", "<=1.5", "max", "x%", "cap%", "IoU", "ink4", "ink7", "sa400", "sa700", "S+L:in", "max", "on Celeste"))
for r in R["ranking"][:30]:
    print("%3d %-22s %6.2f | %5.2f %5.2f %5.0f %5.1f | %+6.1f %+6.1f | %.3f | %+5.1f %+5.1f | %6.1f %6.1f | %5.0f %5.1f | %s" % (
        r["final_rank"], r["name"][:22], r["final_score"], r["width"]["meanAbs"], r["width"]["p90"], r["width"]["within15"], r["width"]["maxAbs"],
        r["x_err"], r["cap_err"], r["shape_iou"], r["ink_err400"], r["ink_err700"], r["size_adjust"]["400"]["size_adjust"] if "400" in r["size_adjust"] else r["size_adjust"][400]["size_adjust"],
        r["size_adjust"]["700"]["size_adjust"] if "700" in r["size_adjust"] else r["size_adjust"][700]["size_adjust"],
        r["after_s_ls"]["within15"], r["after_s_ls"]["maxAbs"], r["loaded_on_celeste"] or ""))
