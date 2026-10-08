import sys, json; sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\shopify_upload')
from upload_gymshark_demo import Admin, load_env, DEFAULT_ENV
admin = Admin(*load_env(DEFAULT_ENV))
Q = """query($handle: String!, $loc: ID!) { productByIdentifier(identifier: { handle: $handle }) {
 id title handle vendor productType status tags category { id fullName } seo { title description }
 options { name position optionValues { name } }
 variants(first: 20) { nodes { sku barcode price compareAtPrice inventoryPolicy position inventoryQuantity selectedOptions { name value }
   inventoryItem { tracked sku inventoryLevel(locationId: $loc) { quantities(names: ["available"]) { name quantity } } } } }
 media(first: 30) { nodes { alt mediaContentType status ... on MediaImage { image { url width height } originalSource { url } } } }
 gs: metafields(namespace: "gymshark", first: 100) { nodes { key type value } }
 cu: metafields(namespace: "custom", first: 50) { nodes { key type value } }
 cp: metafield(namespace: "shopify", key: "color-pattern") { type value references(first: 5) { nodes { ... on Metaobject { id handle displayName label: field(key: "label") { value } } } } }
 sib: metafield(namespace: "gymshark", key: "colour_siblings") { references(first: 50) { nodes { ... on Product { id handle } } } }
} }"""
d = admin.call(Q, {"handle": "gymshark-everyday-seamless-leggings-leggings-blue-aw26-b7a3l-uctn", "loc": "gid://shopify/Location/75414175795"})
p = d["productByIdentifier"]
for m in p["gs"]["nodes"]:
    m["value"] = m["value"][:150]
print(json.dumps(p, ensure_ascii=False, indent=1)[:9000])
