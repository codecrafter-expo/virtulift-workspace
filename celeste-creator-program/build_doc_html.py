"""Build a Google-Docs-friendly HTML of the brief.

Drive's markdown importer does NOT parse markdown tables — it emits an empty
header row and dumps the cell content as escaped literal markdown, so every
"watch it" link arrives dead. Uploading text/html instead converts to real Doc
tables with real hyperlinks.
"""
import markdown, pathlib, re

HERE = pathlib.Path(__file__).parent
SRC = HERE / "CELESTE-BRIEF-V2.md"
OUT = HERE / "_brief_doc.html"

body = markdown.markdown(
    SRC.read_text(encoding="utf-8"),
    extensions=["tables", "attr_list", "sane_lists"],
)
body = re.sub(r"<thead>\s*<tr>(?:\s*<th[^>]*>\s*</th>)+\s*</tr>\s*</thead>", "", body)

# Docs ignores most CSS but honours inline-ish basics; keep it simple and let
# the Doc's own styles carry the typography.
CSS = """
body { font-family: Arial, sans-serif; font-size: 10pt; color: #1a1a1a; }
h1 { font-size: 20pt; color: #2d1b3d; }
h2 { font-size: 13pt; color: #2d1b3d; }
h3 { font-size: 11pt; color: #4c2a6b; }
table { border-collapse: collapse; width: 100%; }
th { background: #f3eff9; text-align: left; padding: 5px 7px;
     border: 1px solid #d9d2e6; font-weight: bold; }
td { padding: 5px 7px; border: 1px solid #e6e1ee; vertical-align: top; }
a { color: #6d28d9; }
hr { border: 0; border-top: 1px solid #ddd; }
"""

OUT.write_text(
    f"<!doctype html><html><head><meta charset='utf-8'>"
    f"<title>Celeste Creator Brief</title><style>{CSS}</style></head>"
    f"<body>{body}</body></html>",
    encoding="utf-8",
)
print(f"wrote {OUT}  ({OUT.stat().st_size:,} bytes)")
