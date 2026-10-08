# -*- coding: utf-8 -*-
"""LIVE Excel formula-evaluation proof for the Celeste weekly P&L workbook.

`build_workbook.py` self-verifies that the workbook's cells ARE formulas and point at
the right places. This file proves those formulas are CORRECT: it evaluates every one
of them with the `formulas` package - an independent Excel engine that does not read
openpyxl's cached values, because openpyxl writes none - and compares what EXCEL
computes against what `build/pnl_engine.py` computed from the same inputs.

Three passes:

  AS-SHIPPED   the delivered workbook against data/pnl.json.
  PROBE A      a THROWAWAY sandbox with the two remaining TBD inputs supplied
               (outbound shipping, the four unsourced non-legging costs) so that NET
               PROFIT actually resolves and can be compared. The as-shipped workbook
               cannot make this comparison: net profit is TBD on all 45 orders while
               outbound shipping is unknown, so its delta would be vacuous.
  PROBE B      the same sandbox with ONE ladder component perturbed (+$1.00 of import
               duty on the 1-unit tier). Proves two things at once - every downstream
               COGS cell really is a formula over the input cells and reflows by
               exactly the right amount, and the sheet's reconciliation goes LOUD when
               the components stop summing to the operator's quoted checkout total.

The probes copy the project into a temp sandbox. The real config/cogs.json,
data/pnl.json and the delivered workbook are never written to.

Run:  python build/verify_formulas.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

import formulas
from openpyxl import load_workbook

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def P(*a):
    return os.path.join(ROOT, *a)


XL = P("celeste-weekly-pnl-2026-08-22_to_2026-08-30.xlsx")
PY = sys.executable

TIER_ROWS = (12, 13, 14)
BUMP = 1.00

results = []


def chk(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    return bool(ok)


def evaluator(xlpath):
    """Evaluate every formula in the workbook; return a cell getter."""
    xl = formulas.ExcelModel().loads(xlpath).finish()
    sol = xl.calculate()
    book = "'[%s]" % os.path.basename(xlpath)

    def get(sheet, addr):
        v = sol[book + sheet.upper() + "'!" + addr.upper()]
        try:
            v = v.value[0, 0]
        except Exception:
            v = getattr(v, "value", v)
        if hasattr(v, "tolist"):
            v = v.tolist()
            while isinstance(v, list) and v:
                v = v[0]
        return v

    return get


def num(v):
    """A money cell that evaluated to text is NOT a number - it is a TBD."""
    try:
        return None if isinstance(v, str) else float(v)
    except Exception:
        return None


def summary_rows(xlpath):
    ws = load_workbook(xlpath)["Summary"]
    lab = {}
    for r in range(1, ws.max_row + 1):
        v = ws.cell(r, 1).value
        if isinstance(v, str):
            lab.setdefault(v.strip(), r)
    return lab


# =============================================================== AS SHIPPED
def pass_as_shipped():
    pnl = json.load(open(P("data", "pnl.json"), encoding="utf-8"))
    cogs = json.load(open(P("config", "cogs.json"), encoding="utf-8"))
    get = evaluator(XL)
    T = "Supplier Cost Tiers"

    want_landed = {1: 18.36, 2: 15.87, 5: 14.02}
    d = [abs(num(get(T, "M%d" % r)) - want_landed[u])
         for r, u in zip(TIER_ROWS, (1, 2, 5))]
    chk("EXCEL-evaluated LANDED COST/UNIT == the config ladder "
        "(1u $18.36 / 2u $15.87 / 5u $14.02)", max(d) < 0.005,
        "max delta %.6f" % max(d))

    d = []
    for r, u in zip(TIER_ROWS, (1, 2, 5)):
        t = [x for x in cogs["supplier_tiers"] if x["units"] == u][0]
        d.append(abs(num(get(T, "H%d" % r)) - t["total_paid_at_checkout"]))
    chk("EXCEL-evaluated 'Total paid (check)' == the operator's checkout totals "
        "(17.48 / 31.94 / 73.59)", max(d) < 0.005, "max delta %.6f" % max(d))

    v = [abs(num(get(T, "J%d" % r))) for r in TIER_ROWS]
    chk("EXCEL-evaluated variance is $0.00 on all three tiers", max(v) < 0.005,
        "max |variance| %.6f" % max(v))
    vv = [str(get(T, "K%d" % r)) for r in TIER_ROWS]
    chk("EXCEL-evaluated per-tier VALIDATION reads OK on all three tiers",
        all(x.startswith("OK") for x in vv), "; ".join(vv))
    gv = str(get(T, "A16"))
    chk("EXCEL-evaluated sheet-level validation cell reads VALIDATED",
        gv.startswith("VALIDATED"), gv[:80])

    SENS = {20: "goods_plus_shipping_only", 21: "goods_shipping_import",
            22: "DEFAULT_goods_shipping_import_payfee",
            23: "plus_sales_tax_if_exemption_not_filed",
            24: "total_paid_incl_promo_credit"}
    d, worst = [], ""
    for r, key in SENS.items():
        for i, u in enumerate((1, 2, 5)):
            got = num(get(T, "%s%d" % ("CDE"[i], r)))
            want = cogs["landed_cost_sensitivity"][key][str(u)]
            dd = abs(round(got, 2) - want)
            d.append(dd)
            if dd == max(d):
                worst = "%s %du: excel %.4f vs config %.2f" % (key, u, got, want)
    chk("EXCEL-evaluated alternate-basis matrix (15 cells) == "
        "config landed_cost_sensitivity", max(d) < 0.005, worst)

    wk = num(get(T, "F22"))
    chk("EXCEL-evaluated week legging COGS on the DEFAULT basis == $995.02 "
        "(31u@18.36 + 18u@15.87 + 10u@14.02)", abs(wk - 995.02) < 0.005,
        "excel %.4f" % wk)
    chk("EXCEL-evaluated 'delta vs DEFAULT' is exactly $0.00 on the DEFAULT row",
        abs(num(get(T, "G22"))) < 0.005)

    def compare(sheet, col, field, label, n_expected):
        deltas, mism = [], []
        for i, o in enumerate(pnl[sheet == "Order Detail" and "orders" or "line_items"]):
            x = get(sheet, "%s%d" % (col, 2 + i))
            e = o[field]
            key = o.get("order", "row %d" % (2 + i))
            if e is None:
                if str(x).strip() != "TBD":
                    mism.append("%s: engine TBD, excel %r" % (key, x))
            else:
                n = num(x)
                if n is None:
                    mism.append("%s: engine %.2f, excel %r" % (key, e, x))
                else:
                    deltas.append(abs(n - e))
        chk("EXCEL %s matches the engine on every row (%d numeric + %d TBD)"
            % (label, n_expected, (45 if sheet == "Order Detail" else 88) - n_expected),
            not mism and len(deltas) == n_expected, "; ".join(mism[:4]))
        m = max(deltas) if deltas else 0.0
        chk("max |Excel %s - engine %s| < $0.005" % (label, label), m < 0.005,
            "max delta $%.6f over %d rows" % (m, len(deltas)))
        return m

    m_ord = compare("Order Detail", "V", "cogs", "per-order COGS", 40)
    m_lin = compare("Line Item Detail", "O", "cogs_total", "per-line COGS", 80)
    m_np = compare("Order Detail", "AA", "net_profit", "per-order NET PROFIT", 0)
    m_cb = compare("Order Detail", "Z", "contribution_before_marketing",
                   "contribution before marketing", 0)
    # FEE PASS: fee USED is numeric on ALL 45 orders (the fee blocker is gone),
    # and the actual portion (AJ) is the measured floor per order.
    m_fee = compare("Order Detail", "X", "processing_fee_used",
                    "per-order processing fee USED", 45)
    aj_d = []
    for i, o in enumerate(pnl["orders"]):
        got = num(get("Order Detail", "AJ%d" % (2 + i))) or 0.0
        want = o.get("processing_fee_actual") or 0.0
        aj_d.append(abs(got - want))
    chk("EXCEL actual-fee-portion column (AJ) == the engine's "
        "processing_fee_actual on all 45 orders", max(aj_d) < 0.005,
        "max delta $%.6f" % max(aj_d))

    # ---- FEE PASS: the Transactions sheet, cell by cell against the engine ----
    txs = pnl["transactions"]
    tx_mism, tx_d, variances = [], [0.0], []
    n_modeled = 0
    for i, t in enumerate(txs):
        r = 2 + i
        era = str(get("Transactions", "J%d" % r))
        want_era = ("on/after cutoff" if t["modeled_era"] == "on_after_cutoff"
                    else "before cutoff")
        if era != want_era:
            tx_mism.append("%s era excel %r vs engine %r" % (t["order"], era, want_era))
        for col, fld in (("K", "modeled_rate"), ("L", "modeled_flat"),
                         ("M", "modeled_fee"), ("O", "fee_used")):
            got = num(get("Transactions", "%s%d" % (col, r)))
            want = t[fld]
            if want is None:
                continue
            if got is None:
                tx_mism.append("%s %s excel non-numeric" % (t["order"], fld))
            else:
                tx_d.append(abs(got - want))
        basis = str(get("Transactions", "P%d" % r))
        want_basis = "actual" if t["fee_basis"] == "actual" else "MODELED (ESTIMATE)"
        if basis != want_basis:
            tx_mism.append("%s basis excel %r vs %r" % (t["order"], basis, want_basis))
        if t["fee_basis"] == "modeled":
            n_modeled += 1
        v = t["variance_actual_vs_modeled"]
        ev = get("Transactions", "N%d" % r)
        if v is not None:
            variances.append(v)
            evn = num(ev)
            if evn is None or abs(evn - v) > 0.005:
                tx_mism.append("%s variance excel %r vs engine %.2f"
                               % (t["order"], ev, v))
    chk("EXCEL Transactions sheet reproduces the engine on every leg: era flag, "
        "modeled rate/flat/fee, fee used, basis, variance (41 legs, %d modeled)"
        % n_modeled, not tx_mism and n_modeled == 5, "; ".join(tx_mism[:5]))
    chk("max |Excel - engine| over every Transactions modeled/used cell < $0.005",
        max(tx_d) < 0.005, "max delta $%.6f" % max(tx_d))
    nz = [v for v in variances if abs(v) >= 0.005]
    chk("actual-vs-modeled variance is $0.00 on %d of %d priced legs; the only "
        "non-zero is #1062's international+FX leg (+$2.55, F-04)"
        % (len(variances) - len(nz), len(variances)),
        len(variances) == 36 and len(nz) == 1 and abs(nz[0] - 2.55) < 0.005,
        "non-zero variances: %s" % nz)
    fee_used_total = num(get("Transactions", "O44"))  # totals row = last+2
    chk("EXCEL Transactions FEE USED total == engine processing_fees_used_total "
        "($57.08 = $51.25 actual + $5.83 modeled)",
        fee_used_total is not None
        and abs(fee_used_total - pnl["summary"]["processing_fees_used_total"]) < 0.005,
        "excel %r" % fee_used_total)

    lab = summary_rows(XL)
    s = pnl["summary"]
    checks = [("Gross product revenue", s["gross_product_revenue"]),
              ("= Net product revenue", s["net_product_revenue"]),
              ("= TOTAL NET REVENUE", s["total_net_revenue"]),
              ("Sales tax collected", s["sales_tax_collected_passthrough"]),
              ("- Processing fees USED", s["processing_fees_used_total"]),
              ("...of which ACTUAL", s["processing_fees_actual_total"]),
              ("...of which MODELED", s["processing_fees_modeled_total"]),
              ("- Marketing cost attributed", s["marketing_cost_attributed_sum"]),
              ("Total Meta spend", s["total_meta_spend"]),
              ("AOV (revenue orders", s["aov_revenue_orders"])]
    d, worst = [], ""
    for prefix, want in checks:
        r = [rr for k, rr in lab.items() if k.startswith(prefix)][0]
        got = num(get("Summary", "B%d" % r))
        dd = abs((got if got is not None else -1e9) - want)
        d.append(dd)
        if dd == max(d):
            worst = "%s: excel %r vs engine %.2f" % (prefix, got, want)
    # COGS pass: the Summary's PROFIT CEILING block must reproduce the engine's
    # week_profit_ceiling figures as live formulas, not typed constants.
    ceil_checks = [("COGS known (line level", s["total_cogs_known"]),
                   ("Processing fees CHARGED", s["processing_fees_used_total"]),
                   ("= WEEK PROFIT CEILING  (attributed", s["week_profit_ceiling"]),
                   ("= WEEK PROFIT CEILING  (FULL",
                    s["week_profit_ceiling_full_spend"])]
    cd, cworst = [], ""
    for prefix, want in ceil_checks:
        rr = [x for k, x in lab.items() if k.startswith(prefix)]
        if not rr:
            cd.append(1e9)
            cworst = "row not found: %s" % prefix
            continue
        got = num(get("Summary", "B%d" % rr[0]))
        dd = abs((got if got is not None else -1e9) - want)
        cd.append(dd)
        if dd == max(cd):
            cworst = "%s: excel %r vs engine %.2f" % (prefix, got, want)
    chk("EXCEL-evaluated PROFIT CEILING block == the engine's week_profit_ceiling "
        "(4 metrics: COGS known, fee floor, ceiling attributed, ceiling full spend)",
        max(cd) < 0.005, cworst or "max delta $%.6f" % max(cd))
    _raw_sum = load_workbook(XL)["Summary"]
    for prefix, _ in ceil_checks:
        rr = [x for k, x in lab.items() if k.startswith(prefix)]
        if rr:
            raw = _raw_sum.cell(rr[0], 2).value
            chk("PROFIT CEILING cell '%s...' is a FORMULA, not a typed constant"
                % prefix.strip()[:34],
                isinstance(raw, str) and raw.startswith("="), repr(raw)[:60])

    chk("EXCEL-evaluated Summary headline figures == the engine's summary (10 metrics, incl. the fee USED / actual / modeled split)",
        max(d) < 0.005, worst)

    for prefix, label in (("= NET PROFIT (week)", "week NET PROFIT"),
                          ("- COGS (landed", "week COGS")):
        r = [rr for k, rr in lab.items() if k.startswith(prefix)][0]
        raw = str(get("Summary", "B%d" % r)).strip()
        chk("EXCEL %s reads TBD, never a silent $0.00 "
            "(SUM must not total a partial cost)" % label, raw == "TBD", raw)

    return {"cogs_order": m_ord, "cogs_line": m_lin, "net_profit": m_np,
            "contribution": m_cb, "fee_used": m_fee, "tx_max": max(tx_d),
            "variances": variances}


# =================================================================== SANDBOX
def make_sandbox(base, name, mutate):
    root = os.path.join(base, name)
    os.makedirs(os.path.join(root, "data"))
    os.makedirs(os.path.join(root, "config"))
    shutil.copytree(P("build"), os.path.join(root, "build"))
    for f in ("orders_all.json", "meta.json"):
        shutil.copy(P("data", f), os.path.join(root, "data", f))
    cfg = json.load(open(P("config", "cogs.json"), encoding="utf-8"))
    mutate(cfg)
    json.dump(cfg, open(os.path.join(root, "config", "cogs.json"), "w",
                        encoding="utf-8"), indent=1)
    # FEE PASS: the engine and the workbook both need the payment-rate model.
    shutil.copy(P("config", "payment_rates.json"),
                os.path.join(root, "config", "payment_rates.json"))
    for args in ([os.path.join(root, "build", "pnl_engine.py")],
                 [os.path.join(root, "build", "build_workbook.py"),
                  "--pnl", os.path.join(root, "data", "pnl.json"),
                  "--cogs", os.path.join(root, "config", "cogs.json"),
                  "--out", os.path.join(root, "probe.xlsx"), "--no-verify"]):
        r = subprocess.run([PY] + args, capture_output=True, text=True, cwd=root)
        if r.returncode:
            print(r.stdout, r.stderr)
            raise SystemExit("sandbox %s failed: %s" % (name, args[0]))
    return (os.path.join(root, "probe.xlsx"),
            json.load(open(os.path.join(root, "data", "pnl.json"), encoding="utf-8")))


def fill_all(cfg):
    """THROWAWAY TEST VALUES. These are invented for the probe and never leave it -
    they exist only to make net profit resolvable so Excel and the engine can be
    compared on it. Nothing here is written back to the real config."""
    cfg["outbound_shipping_cost_paid"] = 6.25
    cfg["outbound_shipping_cost_basis"] = "per_order"
    for k, v in (("Bikers", 4.50), ("Pants", 7.25), ("Sports Bras", 3.10),
                 ("Tank Tops", 2.85)):
        cfg["non_legging_cogs"][k] = v


def perturb(cfg):
    fill_all(cfg)
    for t in cfg["supplier_tiers"]:
        if t["units"] == 1:
            t["import_charges"] = round(t["import_charges"] + BUMP, 2)


def pass_probes(base):
    xlA, pnlA = make_sandbox(base, "probeA", fill_all)
    getA = evaluator(xlA)

    def deltas(get, pnl, col, field):
        out, mism = [], []
        for i, o in enumerate(pnl["orders"]):
            x = num(get("Order Detail", "%s%d" % (col, 2 + i)))
            e = o[field]
            if e is None:
                continue
            if x is None:
                mism.append("%s engine %.2f excel TBD" % (o["order"], e))
            else:
                out.append(abs(x - e))
        return out, mism

    npd, npmis = deltas(getA, pnlA, "AA", "net_profit")
    n_np = sum(1 for o in pnlA["orders"] if o["net_profit"] is not None)
    chk("PROBE A: every order the engine can compute also computes in EXCEL "
        "(%d of 45)" % n_np, not npmis and len(npd) == n_np,
        "; ".join(npmis[:3]))
    m_np = max(npd) if npd else -1
    chk("PROBE A: max |Excel net profit - engine net profit| < $0.005 over %d orders"
        % len(npd), npd and m_np < 0.005, "max delta $%.6f" % m_np)
    cgd, _ = deltas(getA, pnlA, "V", "cogs")
    m_cg = max(cgd) if cgd else -1
    chk("PROBE A: max |Excel COGS - engine COGS| < $0.005 over %d orders" % len(cgd),
        cgd and m_cg < 0.005, "max delta $%.6f" % m_cg)
    cbd, _ = deltas(getA, pnlA, "Z", "contribution_before_marketing")
    m_cb = max(cbd) if cbd else -1
    chk("PROBE A: max |Excel contribution - engine contribution| < $0.005 over %d "
        "orders" % len(cbd), cbd and m_cb < 0.005, "max delta $%.6f" % m_cb)

    lab = summary_rows(xlA)
    r = [rr for k, rr in lab.items() if k.startswith("= NET PROFIT (week)")][0]
    wk = num(getA("Summary", "B%d" % r))
    left = len(pnlA["orders"]) - n_np
    if left:
        chk("PROBE A: EXCEL week NET PROFIT is correctly still TBD - %d order(s) remain "
            "uncomputable on a fee or marketing TBD, which COGS cannot fix" % left,
            wk is None, str(getA("Summary", "B%d" % r)))
    else:
        want = round(sum(o["net_profit"] for o in pnlA["orders"]), 2)
        chk("PROBE A: EXCEL week NET PROFIT == the engine's 45-order sum",
            wk is not None and abs(wk - want) < 0.005,
            "excel %.4f vs engine %.2f" % (wk or 0, want))

    # ---- PROBE B
    xlB, pnlB = make_sandbox(base, "probeB", perturb)
    getB = evaluator(xlB)
    T = "Supplier Cost Tiers"

    chk("PROBE B: EXCEL 1-unit landed cost moved by exactly the +$1.00 bump "
        "($18.36 -> $19.36)", abs(num(getB(T, "M12")) - 19.36) < 0.005,
        "excel %.4f" % num(getB(T, "M12")))
    chk("PROBE B: EXCEL 2-unit and 5-unit landed costs are UNCHANGED - the edit is "
        "scoped to its own row",
        abs(num(getB(T, "M13")) - 15.87) < 0.005
        and abs(num(getB(T, "M14")) - 14.02) < 0.005)
    chk("PROBE B: the reconciliation goes LOUD - variance is $1.00, not $0.00",
        abs(num(getB(T, "J12")) - BUMP) < 0.005,
        "variance %.4f" % num(getB(T, "J12")))
    chk("PROBE B: per-tier VALIDATION cell reads MISMATCH on the edited row",
        "MISMATCH" in str(getB(T, "K12")), str(getB(T, "K12")))
    chk("PROBE B: sheet-level validation cell stops saying VALIDATED and says so loudly",
        "DOES NOT RECONCILE" in str(getB(T, "A16")), str(getB(T, "A16"))[:70])

    moved, wrong = [], []
    for i, o in enumerate(pnlB["orders"]):
        xb = num(getB("Order Detail", "V%d" % (2 + i)))
        xa = num(getA("Order Detail", "V%d" % (2 + i)))
        if xa is None or xb is None:
            continue
        want = BUMP if o["legging_units"] == 1 else 0.0
        if abs((xb - xa) - want) > 0.005:
            wrong.append("%s moved %.2f, expected %.2f" % (o["order"], xb - xa, want))
        elif want:
            moved.append(o["order"])
    chk("PROBE B: EXCEL COGS reflowed on all %d one-legging-unit orders by exactly "
        "+$1.00, and on no other order - the downstream cells are formulas over the "
        "input cells, not baked constants" % len(moved), not wrong,
        "; ".join(wrong[:4]))

    npb, _ = deltas(getB, pnlB, "AA", "net_profit")
    m_npb = max(npb) if npb else -1
    chk("PROBE B: EXCEL net profit still tracks the engine after the perturbation "
        "(%d orders)" % len(npb), npb and m_npb < 0.005, "max delta $%.6f" % m_npb)

    return {"net_profit": m_np, "cogs": m_cg, "contribution": m_cb,
            "net_profit_perturbed": m_npb}


def main():
    print("Evaluating %s ..." % os.path.basename(XL))
    shipped = pass_as_shipped()
    base = tempfile.mkdtemp(prefix="celeste-reflow-")
    try:
        probe = pass_probes(base)
    finally:
        shutil.rmtree(base, ignore_errors=True)

    print("\nLIVE FORMULA-EVALUATION PROOF")
    print("-" * 96)
    for n, ok, d in results:
        print("  [%s] %s%s" % ("PASS" if ok else "FAIL", n,
                               ("   -> " + d) if d else ""))
    print("-" * 96)
    print("  %d/%d evaluation assertions passed"
          % (sum(1 for _, o, _ in results if o), len(results)))
    print("  AS-SHIPPED max delta Excel vs engine:  COGS/order $%.6f | COGS/line "
          "$%.6f | contribution $%.6f | net profit $%.6f (0 numeric - net profit is "
          "TBD on all 45 while outbound shipping is unknown) | fee USED/order $%.6f | "
          "Transactions model cells $%.6f"
          % (shipped["cogs_order"], shipped["cogs_line"], shipped["contribution"],
             shipped["net_profit"], shipped["fee_used"], shipped["tx_max"]))
    nz = [v for v in shipped["variances"] if abs(v) >= 0.005]
    print("  ACTUAL-vs-MODELED variance over the %d priced legs: %d at $0.00, "
          "non-zero: %s (only #1062's international+FX leg - F-04)"
          % (len(shipped["variances"]), len(shipped["variances"]) - len(nz), nz))
    print("  PROBE A   max delta Excel vs engine:  COGS $%.6f | contribution $%.6f | "
          "NET PROFIT $%.6f" % (probe["cogs"], probe["contribution"],
                                probe["net_profit"]))
    print("  PROBE B   max delta after perturbing one input cell: net profit $%.6f"
          % probe["net_profit_perturbed"])
    sys.exit(0 if all(o for _, o, _ in results) else 1)


if __name__ == "__main__":
    main()
