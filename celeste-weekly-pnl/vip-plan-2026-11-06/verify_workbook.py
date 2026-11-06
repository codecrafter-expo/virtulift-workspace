"""Independently evaluate the workbook's simple formulas and compare with JS outputs."""
import json,re,subprocess
from pathlib import Path
from functools import lru_cache
import openpyxl
from openpyxl.utils.cell import range_boundaries,get_column_letter
P=Path(__file__).resolve().parent
wb=openpyxl.load_workbook(P/'Celeste-VIP-12-Month-Plan.xlsx',data_only=False)
cached=openpyxl.load_workbook(P/'Celeste-VIP-12-Month-Plan.xlsx',data_only=True)
data=json.loads((P/'base-model.json').read_text())
keys=list(data['rows'][0]); ar={wb['Assumptions'].cell(r,1).value:r for r in range(5,5+len(data['assumptions']))}
def run(overrides,expected):
 @lru_cache(None)
 def cell(sheet,addr):
  c=wb[sheet][addr];value=c.value
  if sheet=='Assumptions' and c.column==3:
   key=wb[sheet].cell(c.row,1).value
   if key in overrides:return overrides[key]
  if not isinstance(value,str) or not value.startswith('='):return value or 0
  expr=value[1:];tokens={}
  def token(v):
   k=f'zz{len(tokens)}zz';tokens[k]=v;return k
  def refs(m):
   sh=m.group(1) or m.group(2) or sheet;start=m.group(3).replace('$','');end=m.group(4)
   if not end:return token(cell(sh,start))
   x1,y1,x2,y2=range_boundaries(start+':'+end.replace('$',''))
   return token([cell(sh,f'{get_column_letter(x)}{y}') for y in range(y1,y2+1) for x in range(x1,x2+1)])
  expr=re.sub(r"(?:(?:'([^']+)'|([A-Za-z][A-Za-z ]*))!)?(\$?[A-Z]+\$?\d+)(?::(\$?[A-Z]+\$?\d+))?",refs,expr)
  def flat(v):return [x for item in v for x in (item if isinstance(item,list) else [item])]
  env={**tokens,'SUM':lambda *v:sum(flat(v)),'MIN':lambda *v:min(flat(v)),'MAX':lambda *v:max(flat(v)),'IF':lambda c,t,f:t if c else f}
  return eval(expr,{'__builtins__':{}},env)
 count=0
 for m,row in enumerate(expected,start=2):
  for idx,key in enumerate(keys,start=5):
   addr=f'{get_column_letter(m)}{idx}';actual=cell('Monthly Model',addr)
   assert abs(actual-row[key])<1e-6,(overrides,addr,key,actual,row[key]);count+=1
 if not overrides:
  for sh in wb:
   for rr in sh:
    for c in rr:
     if c.data_type=='f':
      assert abs(cell(sh.title,c.coordinate)-cached[sh.title][c.coordinate].value)<1e-6,(sh.title,c.coordinate)
 return count
count=run({},data['rows'])
change={'vip':55,'guestConvert':5,'guestRepeat':2,'cac':47,'churn1':42,'refund':11,'owner':1000,'mix2':30,'mix4':40,'mix6':30}
code="const m=require('./model.js');console.log(JSON.stringify(m.calculate({...m.defaults,..."+json.dumps(change)+"}).rows))"
expected=json.loads(subprocess.check_output(['node','-e',code],cwd=P,text=True))
count+=run(change,expected)
assert len(wb['Dashboard']._charts)==4
print(f'PASS: {count} monthly outputs independently recalculated, all base cached formulas match, changed-input scenario matches JS, four Excel charts present.')
