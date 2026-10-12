"""Build the editable brief from its Markdown source. Requires python-docx."""
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor

root = Path(__file__).resolve().parent
doc = Document()
section = doc.sections[0]
section.top_margin = section.bottom_margin = Inches(0.65)
section.left_margin = section.right_margin = Inches(0.65)
normal = doc.styles['Normal']
normal.font.name = 'Aptos'
normal.font.size = Pt(10)
normal.paragraph_format.space_after = Pt(6)
for name in ['Title', 'Heading 1', 'Heading 2']:
    doc.styles[name].font.color.rgb = RGBColor.from_string('243E3A')
lines = (root / 'CELESTE-BRIEF.md').read_text(encoding='utf-8').splitlines()
i = 0
while i < len(lines):
    line = lines[i]
    if line.startswith('|'):
        table = doc.add_table(rows=0, cols=2)
        table.style = 'Light Shading Accent 1'
        table.autofit = False
        table.columns[0].width = Inches(2.15)
        table.columns[1].width = Inches(4.95)
        while i < len(lines) and lines[i].startswith('|'):
            cells = [c.strip() for c in lines[i].strip('|').split('|')]
            if not all(set(c) <= set('-: ') for c in cells):
                row = table.add_row()
                for cell, value in zip(row.cells, cells):
                    cell.text = value.replace('**', '').replace('`', '')
            i += 1
        doc.add_paragraph()
        continue
    elif line.startswith('# '):
        doc.add_heading(line[2:], 0)
    elif line.startswith('## '):
        doc.add_heading(line[3:], 1)
    elif line.strip():
        doc.add_paragraph(line.replace('**', '').replace('`', ''))
    i += 1
section.footer.paragraphs[0].text = 'Celeste L’Amour | BOGO creative brief | Prepared October 12, 2026'
output = root / 'CELESTE-BRIEF.docx'
doc.save(output)
check = Document(output)
assert len(check.tables) == 8
assert sum(len(t.rows) for t in check.tables) > 65
assert any('BUY 1 GET 1 FREE' in c.text for t in check.tables for r in t.rows for c in r.cells)
print(f'Created and reopened {output.name}; {len(check.tables)} editable section tables.')
