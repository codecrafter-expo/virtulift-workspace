"""Hold back the 5 pack photos the image QC failed on colour (audit/heroqc/qc.json): they keep the composed tile
until regenerated. Re-adding one later = put its "image" back (the asset name is unchanged)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_v3 as P
P.E.clear(); edit = P.edit
HOLD = [
    ('{"colours": ["Hot Fudge", "Dawn Brown", "Almond Milk"]', 'clx-pack-us-3pack-earth.jpg', ' }],'),
    ('{"colours": ["Black", "Black", "Carbon", "Carbon", "Almond Milk", "Almond Milk"]', 'clx-pack-us-6pack-classic.jpg', ' },'),
    ('{"colours": ["Chocolate Torte", "Hot Fudge", "Thick Earthy Brown", "Dawn Brown", "Buckskin", "Almond Milk"]', 'clx-pack-us-6pack-earth.jpg', ' }]}'),
    ('{"colours": ["Black", "Mood Indigo", "Hot Fudge"], "badge": "Top Seller"', 'clx-pack-sc-3pack-top-seller.jpg', ' },'),
    ('{"colours": ["Black", "Carbon", "Mood Indigo", "Hot Fudge", "Volcanic Ash", "Blue Flower Gray"], "badge": "Top Seller"', 'clx-pack-sc-6pack-staple.jpg', ' },'),
]
for head, asset, tail in HOLD:
    edit("imghold", "hold " + asset,
         head + ", \"image\": {{ '" + asset + "' | asset_url | json }}" + tail,
         head + tail.replace(" }", "}", 1))
if __name__ == "__main__":
    P.main()
