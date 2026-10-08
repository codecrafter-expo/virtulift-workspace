"""Render the creator brief markdown to a print-ready HTML, then Chrome prints it to PDF."""
import markdown, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).parent
SRC = HERE / "CELESTE-CORE-CREATORS-BRIEF.md"
HTML = HERE / "_brief.html"
PDF = HERE / "Celeste Core Creators - Creative Brief.pdf"

body = markdown.markdown(
    SRC.read_text(encoding="utf-8"),
    extensions=["tables", "attr_list", "sane_lists"],
)

# The two-column fact tables are written with a blank header row (`| | |`), which
# renders as an empty grey bar. Drop any thead whose cells are all empty.
import re as _re
body = _re.sub(
    r"<thead>\s*<tr>(?:\s*<th[^>]*>\s*</th>)+\s*</tr>\s*</thead>", "", body
)

CSS = """
@page { size: Letter; margin: 13mm 14mm; }
* { box-sizing: border-box; }
body {
  font-family: "Segoe UI", -apple-system, Helvetica, Arial, sans-serif;
  font-size: 10pt; line-height: 1.42; color: #1a1a1a; margin: 0;
  -webkit-print-color-adjust: exact; print-color-adjust: exact;
}
h1 {
  font-size: 19pt; letter-spacing: -0.4pt; margin: 0 0 3pt;
  color: #2d1b3d; border-bottom: 2.5pt solid #7c3aed; padding-bottom: 5pt;
  page-break-after: avoid; page-break-before: always;
}
h1:first-of-type { page-break-before: avoid; }
h2 {
  font-size: 13pt; margin: 15pt 0 5pt; color: #2d1b3d;
  page-break-after: avoid;
}
h3 {
  font-size: 11.5pt; margin: 11pt 0 3pt; color: #4c2a6b; font-weight: 600;
  page-break-after: avoid;
}
p { margin: 0 0 6pt; }
strong { color: #14121a; }
em { color: #4a4458; }
ul, ol { margin: 0 0 8pt; padding-left: 18pt; }
li { margin-bottom: 3pt; }
hr { border: 0; border-top: 1pt solid #ddd8e4; margin: 16pt 0; }
a { color: #7c3aed; text-decoration: none; }

table {
  border-collapse: collapse; width: 100%; margin: 6pt 0 10pt;
  font-size: 9pt; page-break-inside: avoid;
}
th {
  background: #f3eff9; color: #2d1b3d; text-align: left;
  padding: 4pt 6pt; border: 0.6pt solid #ddd8e4; font-weight: 600;
}
td { padding: 4pt 6pt; border: 0.6pt solid #e6e1ee; vertical-align: top; }
tr:nth-child(even) td { background: #faf8fd; }
/* first column of the timing tables reads as a label */
table td:first-child { white-space: nowrap; font-variant-numeric: tabular-nums; }

blockquote {
  margin: 8pt 0; padding: 7pt 12pt; background: #f7f4fc;
  border-left: 3pt solid #7c3aed; color: #3b3348; font-size: 10pt;
}
blockquote p { margin: 0; }

code {
  background: #f3eff9; padding: 1.5pt 4pt; border-radius: 3pt;
  font-family: "Consolas", monospace; font-size: 9.5pt; color: #5b21b6;
}

/* checklist lines */
li { page-break-inside: avoid; }
h2, h3, table, blockquote { page-break-inside: avoid; }
"""

HTML.write_text(
    f"<!doctype html><html><head><meta charset='utf-8'>"
    f"<title>Celeste Core Creators Brief</title><style>{CSS}</style></head>"
    f"<body>{body}</body></html>",
    encoding="utf-8",
)

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
res = subprocess.run(
    [chrome, "--headless", "--disable-gpu", "--no-pdf-header-footer",
     f"--print-to-pdf={PDF}", HTML.as_uri()],
    capture_output=True, text=True, timeout=120,
)
if not PDF.exists():
    sys.exit(f"PDF not produced.\n{res.stdout}\n{res.stderr}")
print(f"OK  {PDF}  {PDF.stat().st_size:,} bytes")
