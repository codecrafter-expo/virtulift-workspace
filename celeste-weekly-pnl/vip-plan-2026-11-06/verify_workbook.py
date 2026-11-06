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
def run(overrides,expected,target_views,weekly_views):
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
 for n,view in enumerate(target_views,start=1):
  sh=['Month 1','Month 1 + 2','Month 1 + 2 + 3'][n-1];rr=8
  for group in view:
   rr+=1
   for metric in group['rows']:
    for cc,val in enumerate(metric['values']+[metric['total']],start=2):
     addr=f'{get_column_letter(cc)}{rr}';actual=cell(sh,addr)
     assert abs(actual-val)<1e-6,(overrides,sh,addr,metric['key'],actual,val);count+=1
    rr+=1
 rr=7
 for month in weekly_views:
  rr+=2
  for group in month['groups']:
   rr+=2
   for block in group['rows']:
    for cc,field in enumerate(group['fields'],start=2):
     addr=f'{get_column_letter(cc)}{rr}';val=block['values'][field[0]];actual=cell('Weekly Targets',addr)
     assert abs(actual-val)<1e-6,(overrides,'Weekly Targets',addr,actual,val);count+=1
    rr+=1
   for cc,field in enumerate(group['fields'],start=2):
    addr=f'{get_column_letter(cc)}{rr}';val=group['totals'][field[0]];actual=cell('Weekly Targets',addr)
    assert abs(actual-val)<1e-6,(overrides,'Weekly Targets',addr,actual,val);count+=1
   rr+=2
 if not overrides:
  for sh in wb:
   for rr in sh:
    for c in rr:
     if c.data_type=='f':
      assert abs(cell(sh.title,c.coordinate)-cached[sh.title][c.coordinate].value)<1e-6,(sh.title,c.coordinate)
 return count
def target_model(change):
 code="const m=require('./model.js'),t=require('./targets.js'),s=require('./target-spec.json'),weekly=require('./weekly.js');const a={...m.defaults,..."+json.dumps(change)+"};const rows=m.calculate(a).rows;console.log(JSON.stringify({rows,views:[1,2,3].map(n=>t.period(rows,a,s,n)),weeks:weekly.calculate(rows)}))"
 return json.loads(subprocess.check_output(['node','-e',code],cwd=P,text=True))
base_targets=target_model({})
count=run({},data['rows'],base_targets['views'],base_targets['weeks'])
change={'vip':55,'guestConvert':5,'guestRepeat':2,'cac':47,'churn1':42,'refund':11,'owner':1000,'mix2':30,'mix4':40,'mix6':30}
changed_targets=target_model(change)
count+=run(change,changed_targets['rows'],changed_targets['views'],changed_targets['weeks'])
assert len(wb['Dashboard']._charts)==4
assert cached.active.title=='Weekly Targets'
print(f'PASS: {count} monthly, launch and weekly outputs independently recalculated, all base cached formulas match, changed-input scenario matches JS, weekly target sheet and four Excel charts present.')
