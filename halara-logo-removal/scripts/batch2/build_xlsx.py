"""Build the top-600 Excel from the scraped TSV. Numbers are parsed to real
numerics so the sheet can be sorted and summed; the Kalodata display string is
kept alongside each one."""
import csv, os, re, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

SD = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(SD, "halara_top600.tsv")
OUT = os.environ["XLSX_OUT"]

PRODUCTS = {
    "1729568240189804836": "【Creator's Pick】UltraSculpt High Waisted Scrunch Butt Lifting Tummy Control Pocket Shaping Training Leggings",
    "1729406821413261604": "【Creator's Pick】UltraSculpt High Waisted Tummy Control Pocket Shaping Training Leggings (A)",
    "1730356078947897636": "【Creator's Pick】UltraSculpt High Waisted Tummy Control Pocket Shaping Training Leggings (B)",
    "1730069349916840228": "UltraSculpt™ High Waisted Butt Lifting Tummy Control Pocket Shaping Workout Leggings",
}

def num(v):
    if v is None: return None
    s = str(v).strip().replace("$","").replace(",","").replace("%","")
    if s in ("","-"): return None
    mult = 1.0
    if s and s[-1].lower() in "kmb":
        mult = {"k":1e3,"m":1e6,"b":1e9}[s[-1].lower()]; s = s[:-1]
    try: return float(s)*mult
    except ValueError: return None

def pdate(s):
    try: return dt.datetime.strptime(s.strip(), "%Y/%m/%d %H:%M:%S")
    except Exception: return None

rows = list(csv.DictReader(open(SRC, encoding="utf-8"), delimiter="\t"))
wb = Workbook(); ws = wb.active; ws.title = "Top 600 by Revenue"

HDR = ["Rank","Video ID","Creator","Revenue (USD)","Revenue (shown)","Views","Views (shown)",
       "Items Sold","Published","Duration (s)","Duration (shown)","Is Ad","AI Video",
       "Product ID","Product","Video URL","Description"]
ws.append(HDR)
for c in range(1, len(HDR)+1):
    cell = ws.cell(row=1, column=c)
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="244317")
    cell.alignment = Alignment(vertical="center", wrap_text=True)
ws.freeze_panes = "A2"

for r in rows:
    pids = [x for x in (r["product_ids"] or "").split("|") if x]
    # show the product that actually matched the filter, not merely the first listed
    pid = next((x for x in pids if x in PRODUCTS), pids[0] if pids else "")
    ws.append([
        int(r["rank"]), r["video_id"], r["creator_handle"],
        num(r["revenue"]), r["revenue"],
        num(r["views"]), r["views"],
        num(r["item_sold"]),
        pdate(r["publish_date"]),
        num(r["original_duration_sec"]), r["duration"],
        "Yes" if r["is_ad"] == "1" else "No",
        "Yes" if r["is_ai"] == "1" else "No",
        pid, PRODUCTS.get(pid, "(other)"),
        r["video_url"], r["description"],
    ])

for col, w in zip("ABCDEFGHIJKLMNOPQ",
                  [6,21,20,15,14,13,12,11,19,13,13,7,9,21,46,52,80]):
    ws.column_dimensions[col].width = w
for i in range(2, len(rows)+2):
    ws.cell(row=i, column=4).number_format = '$#,##0'
    ws.cell(row=i, column=6).number_format = '#,##0'
    ws.cell(row=i, column=8).number_format = '#,##0'
    ws.cell(row=i, column=9).number_format = 'yyyy-mm-dd hh:mm'
    ws.cell(row=i, column=10).number_format = '0.0'
ws.auto_filter.ref = f"A1:Q{len(rows)+1}"

# summary tab
s = wb.create_sheet("Summary")
s.append(["Halara US — top 600 videos by revenue"]); s["A1"].font = Font(bold=True, size=13)
s.append([])
s.append(["Shop", "Halara US (7495304734897637668)"])
s.append(["Window", "2025-10-25 to 2026-10-24 (365 days)"])
s.append(["Ranking", "Global across all 4 products, not per-product"])
s.append(["Videos", len(rows)])
tot = sum(num(r["revenue"]) or 0 for r in rows)
s.append(["Total revenue", tot]); s["B7"].number_format = '$#,##0'
s.append(["Revenue range", f"{rows[0]['revenue']} down to {rows[-1]['revenue']}"])
s.append([])
s.append(["Product ID","Product","Videos","Revenue"])
for k, t in PRODUCTS.items():
    sub = [r for r in rows if k in (r["product_ids"] or "").split("|")]
    s.append([k, t, len(sub), sum(num(r["revenue"]) or 0 for r in sub)])
for i in range(11, 11+len(PRODUCTS)):
    s.cell(row=i, column=4).number_format = '$#,##0'
for col, w in zip("ABCD", [22, 76, 9, 15]):
    s.column_dimensions[col].width = w
for c in range(1,5):
    s.cell(row=10, column=c).font = Font(bold=True)

wb.save(OUT)
print("wrote", OUT)
print("rows:", len(rows), "| total revenue: $%,.0f".replace("%,","{:,}").format(tot) if False else f"total revenue: ${tot:,.0f}")
