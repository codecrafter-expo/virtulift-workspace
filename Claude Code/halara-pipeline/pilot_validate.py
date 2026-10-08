"""Leggings pilot validation (Steps 1 + 3 proof)."""
import sys, csv, json, statistics, re
import openpyxl
import halara_common as hc

sys.stdout.reconfigure(encoding="utf-8")
OUT = hc.OUTPUT / "pilot"
XLSX = OUT / "leggings-import.xlsx"
SRC_HANDLE = "high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings"
REF_COL = "Metafield: custom.pdp_fabric_feature [list.metaobject_reference]"


def safe(s):
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", str(s)).strip()[:120]


def main():
    prods = hc.read_json(hc.HALARA_PRODUCTS, {})
    vi = hc.read_json(hc.VARIANT_IMAGES, {})
    leg = {s: r for s, r in prods.items() if r.get("collection") == "leggings"}

    # ---- STEP 1: full-data coverage ----
    have_price = have_sizes = have_imgs = have_rev = 0
    for s, r in leg.items():
        if r.get("price_source") == "scraped":
            have_price += 1
        if r.get("sizes_source") == "scraped":
            have_sizes += 1
        if sum(len(v) for v in (vi.get(s, {}) or {}).values()) > 0:
            have_imgs += 1
        rf = hc.REVIEWS / ("%s.json" % safe(s))
        d = hc.read_json(rf, {})
        if d and d.get("migrated_count", 0) > 0:
            have_rev += 1

    print("=" * 74)
    print("LEGGINGS PILOT VALIDATION")
    print("=" * 74)
    print("\n[STEP 1] SCOPE & COVERAGE")
    print("  leggings products (tagged)      : %d" % len(leg))
    print("  with scraped price              : %d" % have_price)
    print("  with scraped sizes              : %d" % have_sizes)
    print("  with >=1 CDN image              : %d" % have_imgs)
    print("  with >=1 real review            : %d" % have_rev)
    print("  pairing source for leggings     : %s" % SRC_HANDLE)
    print("  (category match -> inherited size-chart/fabric/offerings are CORRECT here)")

    # ---- STEP 3: structural proof from the xlsx ----
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    ws = wb["Products"]
    it = ws.iter_rows(values_only=True)
    hdr = list(next(it))
    src = json.load(open(hc.CONFIG / "_headers.json", encoding="utf-8"))
    idx = {h: i for i, h in enumerate(hdr)}
    ci, hi, idi, vidi = idx["Command"], idx["Handle"], idx["ID"], idx["Variant ID"]
    isrc, vp = idx["Image Src"], idx["Variant Price"]
    refi = idx[REF_COL]
    # source's ref value (row0 of source block)
    swb = openpyxl.load_workbook(hc.SOURCE_TEMPLATE, read_only=True)
    sws = swb["Products"]
    sit = sws.iter_rows(values_only=True)
    shdr = list(next(sit))
    src_ref_val = next(sit)[shdr.index(REF_COL)]
    swb.close()

    new_cmd = leak = nonblank_id = img_cells = img_https = 0
    prices = set()
    ref_ok = 0
    handles = set()
    rows = 0
    ref_checked = 0
    for r in it:
        rows += 1
        if r[ci] == "NEW":
            new_cmd += 1
            handles.add(r[hi])
            if r[refi] not in (None, ""):
                ref_checked += 1
                if str(r[refi]) == str(src_ref_val):
                    ref_ok += 1
            if r[vp] not in (None, ""):
                prices.add(str(r[vp]))
        if r[hi] == SRC_HANDLE:
            leak += 1
        if r[idi] not in (None, "") or r[vidi] not in (None, ""):
            nonblank_id += 1
        if r[isrc] not in (None, ""):
            img_cells += 1
            if str(r[isrc]).startswith("https://"):
                img_https += 1
    wb.close()

    print("\n[STEP 3] STRUCTURAL PROOF (from %s)" % XLSX.name)
    print("  header byte-exact to source 358 : %s" % (hdr == src))
    print("  data rows                       : %d" % rows)
    print("  Command=NEW (=unique handles)   : %d (handles %d, match %s)"
          % (new_cmd, len(handles), new_cmd == len(handles)))
    print("  source handle leaked            : %d" % leak)
    print("  rows w/ non-blank ID/Variant ID : %d" % nonblank_id)
    print("  distinct Variant Price values   : %d  (source-only would be 1)" % len(prices))
    print("    sample prices: %s" % sorted(prices)[:12])
    print("  $49.95 present but not sole      : %s" % ("49.95" in prices and len(prices) > 1))
    print("  Image Src cells / https         : %d / %d (%.2f%%)"
          % (img_cells, img_https, 100.0 * img_https / img_cells if img_cells else 0))
    print("  reference metafield inherited   : %d/%d rows match source value"
          % (ref_ok, ref_checked))

    # ---- reviews proof (own-spuId + text) ----
    rev_counts = []
    bad_scope = bad_text = 0
    for s, r in leg.items():
        d = hc.read_json(hc.REVIEWS / ("%s.json" % safe(s)), {})
        if not d:
            continue
        revs = d.get("reviews") or []
        if not revs:
            continue
        rev_counts.append(len(revs))
        spu = d.get("spu_id")
        for rv in revs:
            if spu is not None and rv.get("spu_id") not in (spu, None):
                bad_scope += 1
            if not (rv.get("text") or "").strip():
                bad_text += 1
    rev_counts.sort()
    print("\n[STEP 3] REVIEWS PROOF")
    print("  products with reviews           : %d" % len(rev_counts))
    if rev_counts:
        print("  per-product reviews min/med/max : %d / %d / %d"
              % (rev_counts[0], int(statistics.median(rev_counts)), rev_counts[-1]))
        print("  total real reviews (leggings)   : %d" % sum(rev_counts))
    print("  reviews off own-spuId           : %d (must be 0)" % bad_scope)
    print("  reviews with empty text         : %d (must be 0)" % bad_text)

    # ---- GAP list ----
    no_img = [s for s in leg if sum(len(v) for v in (vi.get(s, {}) or {}).values()) == 0]
    no_rev = [s for s in leg
              if (hc.read_json(hc.REVIEWS / ("%s.json" % safe(s)), {}) or {}).get("migrated_count", 0) == 0]
    fb_price = [s for s, r in leg.items() if r.get("price_source") != "scraped"]
    fb_sizes = [s for s, r in leg.items() if r.get("sizes_source") != "scraped"]
    print("\n[STEP 3] GAP LIST")
    print("  leggings missing images         : %d %s" % (len(no_img), no_img[:5]))
    print("  leggings missing reviews        : %d (e.g. %s)" % (len(no_rev), no_rev[:3]))
    print("  suspected price fallback        : %d %s" % (len(fb_price), fb_price[:5]))
    print("  suspected sizes fallback        : %d %s" % (len(fb_sizes), fb_sizes[:5]))
    print("\nReview CSVs: %s  | count: %d"
          % (OUT / "reviews", len(list((OUT / "reviews").glob("*.csv")))))


if __name__ == "__main__":
    main()
