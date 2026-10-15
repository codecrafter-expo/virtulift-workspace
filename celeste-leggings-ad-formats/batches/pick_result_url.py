"""Print the full-resolution result URL from a `generate wait --json` payload.

Read from stdin. The payload carries more than one URL: the _min.webp is a
downscaled preview, and result_url is the full-resolution original, so prefer
that. Kept in its own file rather than inlined as `python -c` - the pattern
needs both quote characters and a backslash class, which do not survive being
nested inside a shell string.
"""
import json
import re
import sys

t = sys.stdin.read()

try:
    d = json.loads(t)
    if isinstance(d, dict):
        for k in ("result_url", "resultUrl", "url"):
            if d.get(k):
                print(d[k])
                sys.exit(0)
except ValueError:
    pass

# Fall back to scanning, for a payload with log lines around the JSON.
urls = re.findall(r'https://\S+?\.(?:jpg|jpeg|png|webp)', t)
urls = [u.rstrip('",\'') for u in urls]
full = [u for u in urls if "_min." not in u]
print((full or urls or [""])[0])
