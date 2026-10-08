"""Render the v2 creator brief to a compact 3-page PDF."""
import markdown, pathlib, subprocess, sys, re

HERE = pathlib.Path(__file__).parent
SRC = HERE / "CELESTE-BRIEF-V2.md"
HTML = HERE / "_brief_v2.html"
PDF = HERE / "Celeste Creator Brief.pdf"

body = markdown.markdown(
    SRC.read_text(encoding="utf-8"),
    extensions=["tables", "attr_list", "sane_lists"],
)
# blank header rows render as an empty grey bar
body = re.sub(r"<thead>\s*<tr>(?:\s*<th[^>]*>\s*</th>)+\s*</tr>\s*</thead>", "", body)

CSS = """
@page { size: Letter; margin: 7mm 8mm; }
* { box-sizing: border-box; }
body {
  font-family: "Segoe UI", -apple-system, Helvetica, Arial, sans-serif;
  font-size: 7.6pt; line-height: 1.24; color: #1a1a1a; margin: 0;
  -webkit-print-color-adjust: exact; print-color-adjust: exact;
}
h1 {
  font-size: 16pt; letter-spacing: -0.4pt; margin: 0 0 2pt; color: #2d1b3d;
  border-bottom: 2pt solid #7c3aed; padding-bottom: 3pt;
}
h2 {
  font-size: 9.5pt; margin: 6pt 0 2pt; color: #fff; background: #2d1b3d;
  padding: 2.5pt 6pt; border-radius: 3pt; page-break-after: avoid;
}
h3 {
  font-size: 9pt; margin: 7pt 0 2pt; color: #4c2a6b; font-weight: 700;
  page-break-after: avoid;
}
p { margin: 0 0 3pt; }
strong { color: #14121a; }
hr { display: none; }
a { color: #6d28d9; text-decoration: none; font-weight: 600; white-space: nowrap; }

ol, ul { margin: 0 0 5pt; padding-left: 14pt; }
li { margin-bottom: 2pt; }

table {
  border-collapse: collapse; width: 100%; margin: 3pt 0 4pt;
  font-size: 7.4pt; page-break-inside: avoid;
}
th {
  background: #f3eff9; color: #2d1b3d; text-align: left;
  padding: 2pt 4pt; border: 0.5pt solid #d9d2e6; font-weight: 700;
}
td { padding: 2pt 4pt; border: 0.5pt solid #e6e1ee; vertical-align: top; }
tr:nth-child(even) td { background: #faf8fd; }
em { color: #3b3348; }

/* Only cells that actually hold a "watch it" link get centred + kept on one
   line. Blanket td:last-child rules right-align prose in the tables that have
   no link column. */
td:has(> a) { text-align: center; white-space: nowrap; width: 1%; }

/* Two-column checklist. attr_list attaches {: .check } to the last <li>, not
   the <ul>, so select the parent that contains it. The ☐ is the marker, so
   the list bullet is turned off. */
ul:has(li.check) { columns: 2; column-gap: 16pt; list-style: none;
  padding-left: 0; margin: 3pt 0 5pt; }
ul:has(li.check) li { break-inside: avoid; margin-bottom: 1.5pt; }

blockquote { margin: 4pt 0; padding: 4pt 8pt; background: #f7f4fc;
  border-left: 2.5pt solid #7c3aed; }
blockquote p { margin: 0; }
h2, h3, table { page-break-inside: avoid; }
"""

HTML.write_text(
    f"<!doctype html><html><head><meta charset='utf-8'>"
    f"<title>Celeste Creator Brief</title><style>{CSS}</style></head>"
    f"<body>{body}</body></html>",
    encoding="utf-8",
)

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
subprocess.run(
    [chrome, "--headless", "--disable-gpu", "--no-pdf-header-footer",
     f"--print-to-pdf={PDF}", HTML.as_uri()],
    capture_output=True, text=True, timeout=120,
)
if not PDF.exists():
    sys.exit("PDF not produced")

pages = PDF.read_bytes().count(b"/Type /Page") or PDF.read_bytes().count(b"/Type/Page")
print(f"OK  {PDF.name}  {PDF.stat().st_size:,} bytes  —  {pages} pages")
if pages > 3:
    print(f"!! over budget: {pages} pages, target 3")
