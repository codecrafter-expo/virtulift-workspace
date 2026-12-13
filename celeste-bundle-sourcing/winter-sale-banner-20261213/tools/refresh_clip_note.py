# -*- coding: utf-8 -*-
"""Keep the clipping note honest after the wording changed.

The note explains why .clx-annc__msg uses clamp(9.5px,3vw,12.5px), citing a
measurement taken with the OLD, longer "Early Black Friday" line. The rule itself
does not move - the point of the note is the trap, not the number - but the
numbers are refreshed to the wording actually on the bar, measured today.

Spliced by index, with the file's own 2/5-space indentation, so nothing else can
shift.
"""
import re, sys
import mr_lib
LIVE = "146022301747"
F = "snippets/clx-square-pdp-styles.liquid"
CONFIRM = "--confirm" in sys.argv
NEW = """/* The bar is one line by design (nowrap), so a line too long is CLIPPED, not wrapped -
     which looks like nothing is wrong. With the old "Early Black Friday Sale - Buy 1,
     Get 1 Free" wording the message measured 325px inside 300px of bar on a 320px
     phone: the last word was simply not drawn. That message ran 28.3px of text per 1px
     of font-size, so it needed (viewport - 20px of padding) / 28.3 - 10.6px at 320,
     12.0px at 360, 13.1px at 390. 3vw sits under that curve the whole way, and the
     12.5px ceiling keeps it from growing past the size it had.
     Re-measured on the live page 2026-12-13, after the line became "Winter Sale - Buy 1,
     Get 1 Free + Free Shipping": 217px at 320, 243 at 360, 262 at 390, 282 at 430, 336
     at 1440 - it fits everywhere with room to spare. Any FUTURE wording has to be
     measured again; the 325-inside-300 case above is what too long looks like. */"""

cur = mr_lib.read_files(LIVE, [F])["files"][F]
body = cur["content"]
print("%s  md5=%s  %d bytes" % (F, cur["checksumMd5"], len(body)))
i = body.find("The bar is one line by design")
assert i > 0, "the note is gone - look before writing"
start, end = body.rfind("/*", 0, i), body.find("*/", i) + 2
old = body[start:end]
assert "Early Black Friday" in old and old.endswith("*/"), repr(old[:80])
new_body = body[:start] + NEW + body[end:]
strip = lambda s: re.sub(r"/\*.*?\*/", "", s, flags=re.S)
assert strip(body) == strip(new_body), "something outside the comment changed"
assert new_body.count("\r\n") == body.count("\r\n"), "line endings moved"
print("comment %d -> %d chars; everything outside it is byte-identical" % (len(old), len(NEW)))
if not CONFIRM:
    print("DRY RUN - pass --confirm")
    raise SystemExit(0)
res = mr_lib.upsert_text(LIVE, F, new_body)
assert not res["userErrors"], res["userErrors"]
ok = False
for _ in range(6):
    after = mr_lib.read_files(LIVE, [F])["files"][F]
    ok = after["content"] == new_body
    if ok:
        break
print("wrote %s  md5=%s  %s" % (F, after["checksumMd5"], "identical" if ok else "*** MISMATCH ***"))
raise SystemExit(0 if ok else 1)
