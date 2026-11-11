# -*- coding: utf-8 -*-
"""Wait for the storefront throttle to lift, checking gently (every 90s)."""
import sys, time, urllib.error, urllib.request
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36 "
      "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")
P = "/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0.js"
for i in range(40):                      # up to ~60 minutes
    for base in ("https://celestelamour.com", "https://5k20rb-1r.myshopify.com"):
        try:
            r = urllib.request.Request(base + P, headers={"User-Agent": UA})
            with urllib.request.urlopen(r, timeout=40) as f:
                if f.getcode() == 200:
                    print("CLEARED after %d min on %s" % (i * 1.5, base))
                    raise SystemExit(0)
        except urllib.error.HTTPError as e:
            code = e.code
        except Exception:
            code = "err"
    print("  still throttled (%d min elapsed)" % int(i * 1.5), flush=True)
    time.sleep(90)
print("STILL THROTTLED after ~60 minutes")
