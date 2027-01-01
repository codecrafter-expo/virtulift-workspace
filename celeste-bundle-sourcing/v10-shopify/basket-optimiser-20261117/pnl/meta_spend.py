# -*- coding: utf-8 -*-
"""Monthly Meta ad spend straight from the Graph API.

    python -I pnl/meta_spend.py 2026-08-01 2026-12-31

Reads the token from BrandSearch-pipeline/.env by NAME and never prints it.
Spend is binned in the AD ACCOUNT's timezone, which is not necessarily the
store's - the boundary days can differ slightly from the Shopify months.
"""
import io, json, os, sys, urllib.parse, urllib.request

ENV = r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline\.env"


def env():
    out = {}
    for line in io.open(ENV, encoding="utf-8-sig"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "CelesteQAbot/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    a = sys.argv[1] if len(sys.argv) > 1 else "2026-08-01"
    b = sys.argv[2] if len(sys.argv) > 2 else "2026-12-31"
    e = env()
    tok = e.get("META_ACCESS_TOKEN")
    acct = e.get("META_AD_ACCOUNT_ID", "")
    ver = e.get("GRAPH_VERSION", "v23.0")
    if not tok:
        print("no META_ACCESS_TOKEN in that file")
        return 2
    if not acct.startswith("act_"):
        acct = "act_" + acct
    print("account: %s   graph %s   token: present (%d chars, not shown)"
          % (acct, ver, len(tok)))

    base = "https://graph.facebook.com/%s/%s/insights?" % (ver, acct)
    qs = urllib.parse.urlencode({
        "fields": "spend,impressions,clicks,account_currency,account_name",
        "time_range": json.dumps({"since": a, "until": b}),
        "time_increment": "monthly",
        "level": "account",
        "limit": "50",
        "access_token": tok,
    })
    try:
        r = get(base + qs)
    except urllib.error.HTTPError as ex:
        body = ex.read().decode("utf-8", "replace")
        # Never echo a URL here - it carries the token.
        print("HTTP %s from the Graph API" % ex.code)
        try:
            err = json.loads(body).get("error", {})
            print("  type    %s" % err.get("type"))
            print("  code    %s/%s" % (err.get("code"), err.get("error_subcode")))
            print("  message %s" % err.get("message"))
        except Exception:
            print("  " + body[:400])
        return 1

    rows = r.get("data", [])
    if not rows:
        print("no rows - the account reports no delivery in that window")
        return 0
    print("")
    print("%-12s %-12s %12s %12s %10s" % ("from", "to", "spend", "impressions", "clicks"))
    print("-" * 62)
    tot = 0.0
    for d in rows:
        s = float(d.get("spend", 0))
        tot += s
        print("%-12s %-12s %12.2f %12s %10s"
              % (d["date_start"], d["date_stop"], s,
                 d.get("impressions", "-"), d.get("clicks", "-")))
    print("-" * 62)
    print("%-25s %12.2f %s" % ("TOTAL", tot, rows[0].get("account_currency", "")))
    print("")
    print("account name: %s" % rows[0].get("account_name", "?"))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "meta-monthly.json")
    json.dump(rows, open(out, "w", encoding="utf-8"), indent=1)
    print("written: %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
