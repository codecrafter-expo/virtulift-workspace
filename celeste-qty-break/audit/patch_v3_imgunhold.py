"""Re-enable held-back pack photos once their regenerated versions pass QC (inverse of patch_v3_imghold.py).
    python audit/patch_v3_imgunhold.py clx-pack-us-3pack-earth.jpg clx-pack-sc-6pack-staple.jpg ...   (or: all)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_v3 as P
import patch_v3_imghold as HOLDMOD
P.E.clear(); edit = P.edit
want = sys.argv[1:]
for head, asset, tail in HOLDMOD.HOLD:
    if want != ["all"] and asset not in want:
        continue
    edit("imgunhold", "show " + asset,
         head + tail.replace(" }", "}", 1),
         head + ", \"image\": {{ '" + asset + "' | asset_url | json }}" + tail)
if __name__ == "__main__":
    sys.argv = [sys.argv[0]]
    P.main()
