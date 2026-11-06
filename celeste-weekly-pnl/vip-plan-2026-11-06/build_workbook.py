"""Create a formula-driven Excel workbook with cached values from the JS model."""
import json, re, html
from pathlib import Path
import xlsxwriter
from xlsxwriter.utility import xl_col_to_name as col

HERE=Path(__file__).resolve().parent
data=json.loads((HERE/'base-model.json').read_text())
a=data['assumptions']; rows=data['rows']; summary=data['summary']
out=HERE/'Celeste-VIP-12-Month-Plan.xlsx'
w=xlsxwriter.Workbook(out)
w.set_properties({'title':'Celeste VIP 12-month business model','subject':'Editable planning assumptions; not actual results','author':'Celeste L’Amour','comments':'Built November 6, 2026. Base model: 100 total new buyers/month, 80% VIP.'})
navy='#183F34'; green='#166653'; gold='#BC7543'; purple='#7956A0'
title=w.add_format({'bold':True,'font_size':23,'font_color':navy})
head=w.add_format({'bold':True,'bg_color':navy,'font_color':'white','border':0,'text_wrap':True})
label=w.add_format({'font_color':navy})
money=w.add_format({'num_format':'$#,##0.00;[Red]($#,##0.00);$0.00'})
num=w.add_format({'num_format':'#,##0.00;[Red](#,##0.00);0'})
integer=w.add_format({'num_format':'0'})
note=w.add_format({'text_wrap':True,'valign':'top','font_color':'#586C60'})
inputfmt=w.add_format({'num_format':'0.00','font_color':'#1565C0','bg_color':'#EBF4FC','locked':False})
boldmoney=w.add_format({'bold':True,'num_format':'$#,##0;[Red]($#,##0)','font_color':green,'bg_color':'#EDF4EC'})
boldnum=w.add_format({'bold':True,'num_format':'0.0','font_color':green})
dash=w.add_worksheet('Dashboard')
launch_sheets=[w.add_worksheet(name) for name in ['Month 1','Month 1 + 2','Month 1 + 2 + 3']]
weekly_sheet=w.add_worksheet('Weekly Targets')
ass=w.add_worksheet('Assumptions'); monthly=w.add_worksheet('Monthly Model'); cohort=w.add_worksheet('VIP Cohorts'); scen=w.add_worksheet('Scenario Snapshots'); notes=w.add_worksheet('Methodology')
for sh in [dash,*launch_sheets,weekly_sheet,ass,monthly,cohort,scen,notes]:
 sh.hide_gridlines(2);sh.set_tab_color(green);sh.set_default_row(20)
descriptions={
'customers':('New customers each month','All newly acquired buyers, VIP plus guests.'),
'vip':('New buyers choosing VIP (%)','80 means 80 VIP signups and 20 guests out of 100. Not a measured rate.'),
'guestConvert':('Existing guests joining VIP / month (%)','Applies to prior guest pool. Default zero; no speculative conversions. New converts get a free month and no intro bundle.'),
'guestRepeat':('Existing guests reordering / month (%)','Prior guest pool after conversions; one full-price pair per repeat order.'),
'cac':('Acquisition / ad cost per new buyer ($)','100 x $40 = $4,000 monthly. CAC applies equally to guests and VIPs.'),
'mix2':('Two-pair bundle weight','Weights normalized by their total; default 65% of new VIP orders.'),
'mix4':('Four-pair bundle weight','Default 25% of new VIP orders.'),'mix6':('Six-pair bundle weight','Default 10% of new VIP orders.'),
'p2':('Two-pair introductory price ($)','Free shipping to VIP buyer.'),'p4':('Four-pair introductory price ($)','Free shipping to VIP buyer.'),'p6':('Six-pair introductory price ($)','Free shipping to VIP buyer.'),
'guestPrice':('Guest single-pair price ($)','Guest buys one pair; no membership or introductory bundle.'),'guestShip':('Shipping charged to guests ($)','Collected on each guest order.'),'repeatPrice':('VIP repeat single-pair price ($)','Optional product order; separate from membership fee.'),'fee':('Monthly VIP fee ($)','First charge in following month; free enrollment month. No store credit or automatic shipment.'),
'cost':('Product + outbound shipping per pair ($)','User-confirmed $11 includes product and outbound shipping, also applied to replacement pairs. No salvage value for returns.'),
'ship2':('Two-pair extra outbound + fulfillment ($)','Zero: outbound shipping is already included in $11 per pair. Enter only additional costs beyond that quote.'),'ship4':('Four-pair extra outbound + fulfillment ($)','Zero: outbound shipping is already included in $11 per pair. Enter only additional costs beyond that quote.'),'ship6':('Six-pair extra outbound + fulfillment ($)','Zero: outbound shipping is already included in $11 per pair. Enter only additional costs beyond that quote.'),'shipRepeat':('Single-pair extra outbound + fulfillment ($)','Zero: guest orders, VIP reorders and exchange reship are included in the $11 pair cost.'),
'processing':('Payment processing percentage (%)','Applied to gross receipts; no refunded-fee recovery.'),'transaction':('Payment fixed fee / transaction ($)','Charged per product order and paid membership renewal.'),
'refund':('Product refund rate (%)','Revenue refund rate and full-order return-label incidence; includes guest shipping refunds.'),'returnLabel':('Inbound return label ($)','Applies to refund returns and exchange returns.'),'exchange':('Orders with one-pair exchange (%)','Additional to refunds; one replacement pair plus return and outbound label.'),'memberRefund':('Membership fees refunded (%)','Reduces net revenue but not displayed gross MRR.'),'dispute':('Additional dispute rate (%)','Incremental to ordinary refunds; percentage of post-refund revenue and transaction count.'),'disputeFee':('Fee per dispute ($)','Placeholder, not a verified processor rate.'),
'churn1':('Loss before first paid renewal (%)','Includes cancellation and unrecovered failed payments.'),'churn2':('Loss before second paid renewal (%)','Applied by cohort age, not calendar month.'),'churn3':('Loss before third paid renewal (%)','Same curve for each bundle tier.'),'churn4':('Loss at each later renewal (%)','Fourth paid renewal onward; no reactivations or skip months.'),
'reorder':('Eligible paying VIPs reordering (%)','One extra pair per reorder. Applied only after tier-specific delay.'),'delay2':('Two-pair reorder eligibility age (months)','2 = first eligible in Month 3 for Month 1 signups.'),'delay4':('Four-pair reorder eligibility age (months)','4 = first eligible in Month 5.'),'delay6':('Six-pair reorder eligibility age (months)','6 = first eligible in Month 7.'),
'overhead':('Fixed monthly overhead ($)','$150 platform/apps + $400 support/ops + $200 creative, all placeholders.'),'owner':('Monthly owner compensation ($)','Defaults to zero; add realistic salary to assess business earnings.'),'initialUnits':('Prelaunch inventory pairs','Purchased before Month 1; $7,700 at default settings.'),'buffer':('Ending stock target in months of usage','Uses current-month usage as demand proxy, immediate receipt, no lead-time lag.'),'setup':('One-time setup cash ($)','Prelaunch expense; deducted separately from operating profit.')}
ass.merge_range('A1:D1','Editable assumptions',title);ass.merge_range('A2:D2','Blue cells are inputs. Percentages use whole numbers: 35 means 35%. Excel recalculates formulas automatically.',note)
ass.write_row(3,0,['Key','Assumption','Value','Definition / basis'],head); ar={}
for i,(k,v) in enumerate(a.items(),start=4):
 ar[k]=i+1;ass.write(i,0,k);ass.write(i,1,descriptions[k][0],label);ass.write(i,2,v,inputfmt);ass.write(i,3,descriptions[k][1],note);ass.set_row(i,38)
 maxv=100 if k in ['vip','guestConvert','guestRepeat','processing','refund','exchange','memberRefund','dispute','churn1','churn2','churn3','churn4','reorder'] else 100000
 ass.data_validation(i,2,i,2,{'validate':'decimal','criteria':'between','minimum':1 if k.startswith('delay') else 0,'maximum':12 if k.startswith('delay') else maxv,'input_title':'Planning assumption','input_message':'Edit blue inputs; all amounts are USD.','error_title':'Outside allowed range','error_message':'Enter a valid nonnegative number.','error_type':'stop'})
ass.set_column('A:A',18);ass.set_column('B:B',46);ass.set_column('C:C',15);ass.set_column('D:D',85);ass.freeze_panes(4,2)
def A(k):return f"Assumptions!$C${ar[k]}"
mix=f"({A('mix2')}+{A('mix4')}+{A('mix6')})"
ass.write(len(a)+5,1,'Bundle weight total (must be > 0)',head);ass.write_formula(len(a)+5,2,'='+mix,num,100)
ass.conditional_format(len(a)+5,2,len(a)+5,2,{'type':'cell','criteria':'<=','value':0,'format':w.add_format({'bg_color':'#FFC7CE'})})
labels={
'month':'Month','newCustomers':'New customers','newVip':'New buyers joining VIP','newGuests':'New guest buyers','guestOpening':'Existing guest pool at month start','guestConversions':'Existing guests joining VIP','guestPool':'Guest pool at month end','guestRepeatOrders':'Guest repeat product orders','bundle2':'Two-pair introductory orders','bundle4':'Four-pair introductory orders','bundle6':'Six-pair introductory orders','openingMembers':'Opening VIPs incl. prior free month','cancellations':'VIP losses before billing','firstPaid':'First paid renewals','renewalPaid':'Later paid renewals','paidMembers':'Paying VIPs this month','newFreeMembers':'New free-month VIPs','endMembers':'VIPs at month end incl. free month','eligibleReorders':'VIPs eligible for reorders','repeatOrders':'VIP repeat single-pair orders','introRevenue':'VIP introductory product revenue','guestProduct':'Guest product revenue','guestShipping':'Guest shipping revenue','repeatRevenue':'VIP repeat product revenue','mrr':'Membership MRR before refunds','grossRevenue':'Gross revenue / receipts','productRefund':'Product + guest shipping refunds','subscriptionRefund':'Membership refunds','netRevenue':'Net revenue after refunds','orders':'All product orders','units':'Product pairs shipped','replacementUnits':'Exchange replacement pairs','totalUnits':'Total pairs used','cogs':'Product cost of goods','replacementCogs':'Exchange replacement product cost','outbound':'Outbound shipping + fulfillment','refundLabels':'Refund return labels','exchangeShipping':'Exchange return + reship shipping','fees':'Payment processing fees','disputeLoss':'Additional disputed revenue loss','disputeFees':'Dispute fees','adSpend':'Ad / acquisition spend','overhead':'Fixed overhead + owner pay','costs':'Total operating expenses','profit':'Operating profit before tax & setup','cumulative':'Cumulative operating profit','openingStock':'Opening inventory pairs','purchaseUnits':'Inventory pairs purchased','inventoryPayment':'Inventory cash purchases','endingStock':'Ending inventory pairs','operatingCash':'Cash movement after inventory purchases','cumulativeCash':'Cash since launch before funding'}
keys=list(rows[0]);mr={k:i+5 for i,k in enumerate(keys)}
cashkeys=set(keys[keys.index('introRevenue'):keys.index('orders')]+keys[keys.index('cogs'):keys.index('openingStock')]+['inventoryPayment','operatingCash','cumulativeCash'])
monthly.merge_range('A1:M1','Monthly operating model · USD',title);monthly.merge_range('A2:M2','Formula driven. Edit Assumptions. Expected customer counts may be fractional. Costs/refunds are positive deductions.',note)
monthly.write(3,0,'Metric',head)
for m in range(1,13):monthly.write(3,m,f'Month {m}',head)
monthly.write(3,13,'Year total / M12 balance',head)
monthly.set_column('A:A',46);monthly.set_column('B:N',17);monthly.freeze_panes(4,1);monthly.autofilter(3,0,len(keys)+3,12)
cohort.merge_range('A1:P1','VIP cohorts · expected retained members',title);cohort.merge_range('A2:P2','Enrollment month is free; later cells are paying members after that renewal’s loss. Cohorts include tier-specific new VIPs and later guest converts.',note)
cohort.write_row(3,0,['Signup month','Source / bundle','Reorder age','Initial members']+[f'M{m}' for m in range(1,13)],head)
cohort.set_column('A:A',14);cohort.set_column('B:B',22);cohort.set_column('C:P',13);cohort.freeze_panes(4,4)
cr=[]
for start in range(1,13):
 for ti,tier in enumerate([2,4,6,0]):
  rr=4+(start-1)*4+ti;excelrow=rr+1;delay=a[f'delay{tier}'] if tier else 1
  init=rows[start-1][f'bundle{tier}'] if tier else rows[start-1]['guestConversions']
  cohort.write(rr,0,start);cohort.write(rr,1,f'{tier}-pair VIP' if tier else 'Guest conversion')
  cohort.write_formula(rr,2,'='+A(f'delay{tier}'),integer,delay) if tier else cohort.write(rr,2,1)
  cohort.write_formula(rr,3,f"='Monthly Model'!{col(start)}{mr[f'bundle{tier}' if tier else 'guestConversions']}",num,init)
  vals=[]
  for month in range(1,13):
   cc=month+3
   if month<start:val=0;formula='=0'
   elif month==start:val=init;formula=f'=$D{excelrow}'
   else:
    age=month-start;ch=f'churn{min(age,4)}';val=vals[-1]*(1-a[ch]/100);formula=f'={col(cc-1)}{excelrow}*(1-{A(ch)}/100)'
   vals.append(val);cohort.write_formula(rr,cc,formula,num,val)
  cr.append((start,tier,excelrow,vals))
cohort.conditional_format('E5:P52',{'type':'3_color_scale','min_color':'#FFFFFF','mid_color':'#D9EADA','max_color':'#50916D'})
for month,r in enumerate(rows,start=1):
 c=col(month);prev=col(month-1)
 def R(k):return f'{c}{mr[k]}'
 def P(k):return f'{prev}{mr[k]}'
 paid_refs=[f"'VIP Cohorts'!{col(month+3)}{rr}" for start,t,rr,vs in cr if start<month]
 first_refs=[f"'VIP Cohorts'!{col(month+3)}{rr}" for start,t,rr,vs in cr if start==month-1]
 eligible=[f"IF({month}-'VIP Cohorts'!$A{rr}>='VIP Cohorts'!$C{rr},'VIP Cohorts'!{col(month+3)}{rr},0)" for start,t,rr,vs in cr if start<month]
 F={'month':f'={month}','newCustomers':'='+A('customers'),'newVip':f"={R('newCustomers')}*{A('vip')}/100",'newGuests':f"={R('newCustomers')}-{R('newVip')}",
 'guestOpening':'=0' if month==1 else '='+P('guestPool'),'guestConversions':f"={R('guestOpening')}*{A('guestConvert')}/100",'guestPool':f"={R('guestOpening')}-{R('guestConversions')}+{R('newGuests')}",'guestRepeatOrders':f"=({R('guestOpening')}-{R('guestConversions')})*{A('guestRepeat')}/100",
 'openingMembers':'=0' if month==1 else '='+P('endMembers'),'paidMembers':'='+('+'.join(paid_refs) or '0'),'firstPaid':'='+('+'.join(first_refs) or '0'),'renewalPaid':f"={R('paidMembers')}-{R('firstPaid')}",'cancellations':f"={R('openingMembers')}-{R('paidMembers')}",'newFreeMembers':f"={R('newVip')}+{R('guestConversions')}",'endMembers':f"={R('paidMembers')}+{R('newFreeMembers')}",'eligibleReorders':'='+('+'.join(eligible) or '0'),'repeatOrders':f"={R('eligibleReorders')}*{A('reorder')}/100",
 'introRevenue':'='+ '+'.join(f"{R('bundle'+str(t))}*{A('p'+str(t))}" for t in [2,4,6]),'guestProduct':f"=({R('newGuests')}+{R('guestRepeatOrders')})*{A('guestPrice')}",'guestShipping':f"=({R('newGuests')}+{R('guestRepeatOrders')})*{A('guestShip')}",'repeatRevenue':f"={R('repeatOrders')}*{A('repeatPrice')}",'mrr':f"={R('paidMembers')}*{A('fee')}",
 'grossRevenue':'='+ '+'.join(R(k) for k in ['introRevenue','guestProduct','guestShipping','repeatRevenue','mrr']),
 'productRefund':f"=({R('introRevenue')}+{R('guestProduct')}+{R('guestShipping')}+{R('repeatRevenue')})*{A('refund')}/100",'subscriptionRefund':f"={R('mrr')}*{A('memberRefund')}/100",'netRevenue':f"={R('grossRevenue')}-{R('productRefund')}-{R('subscriptionRefund')}",'orders':f"={R('newCustomers')}+{R('guestRepeatOrders')}+{R('repeatOrders')}",
 'units':'='+ '+'.join([f"{R('bundle'+str(t))}*{t}" for t in [2,4,6]]+[R(k) for k in ['newGuests','guestRepeatOrders','repeatOrders']]),'replacementUnits':f"={R('orders')}*{A('exchange')}/100",'totalUnits':f"={R('units')}+{R('replacementUnits')}",'cogs':f"={R('units')}*{A('cost')}",'replacementCogs':f"={R('replacementUnits')}*{A('cost')}",
 'outbound':'='+ '+'.join([f"{R('bundle'+str(t))}*{A('ship'+str(t))}" for t in [2,4,6]]+[f"({R('newGuests')}+{R('guestRepeatOrders')}+{R('repeatOrders')})*{A('shipRepeat')}"]),
 'refundLabels':f"={R('orders')}*{A('refund')}/100*{A('returnLabel')}",'exchangeShipping':f"={R('replacementUnits')}*({A('returnLabel')}+{A('shipRepeat')})",'fees':f"={R('grossRevenue')}*{A('processing')}/100+({R('orders')}+{R('paidMembers')})*{A('transaction')}",'disputeLoss':f"={R('netRevenue')}*{A('dispute')}/100",'disputeFees':f"=({R('orders')}+{R('paidMembers')})*{A('dispute')}/100*{A('disputeFee')}",'adSpend':f"={R('newCustomers')}*{A('cac')}",'overhead':f"={A('overhead')}+{A('owner')}",
 'costs':'='+ '+'.join(R(k) for k in ['cogs','replacementCogs','outbound','refundLabels','exchangeShipping','fees','disputeLoss','disputeFees','adSpend','overhead']),
 'profit':f"={R('netRevenue')}-{R('costs')}",'cumulative':f"={R('profit')}"+(f"+{P('cumulative')}" if month>1 else ''),
 'openingStock':'='+A('initialUnits') if month==1 else '='+P('endingStock'),'purchaseUnits':f"=MAX(0,{R('totalUnits')}*(1+{A('buffer')})-{R('openingStock')})",'inventoryPayment':f"={R('purchaseUnits')}*{A('cost')}",'endingStock':f"={R('openingStock')}+{R('purchaseUnits')}-{R('totalUnits')}",'operatingCash':f"={R('profit')}+{R('cogs')}+{R('replacementCogs')}-{R('inventoryPayment')}",'cumulativeCash':f"={R('operatingCash')}"+(f"+{P('cumulativeCash')}" if month>1 else f"-{A('initialUnits')}*{A('cost')}-{A('setup')}")}
 for t in [2,4,6]:F['bundle'+str(t)]=f"={R('newVip')}*{A('mix'+str(t))}/MAX(0.000001,{mix})"
 for k in keys:
  rr=mr[k]-1
  if month==1:monthly.write(rr,0,labels[k],head if k in ['profit','netRevenue','mrr','cumulativeCash'] else label)
  monthly.write_formula(rr,month,F[k],money if k in cashkeys else num,r[k])
balances=['month','guestOpening','guestPool','openingMembers','endMembers','paidMembers','eligibleReorders','mrr','cumulative','openingStock','endingStock','cumulativeCash']
for k in keys:
 rr=mr[k]-1;formula=f'=M{rr+1}' if k in balances else f'=SUM(B{rr+1}:M{rr+1})';cached=rows[-1][k] if k in balances else sum(r[k] for r in rows)
 monthly.write_formula(rr,13,formula,money if k in cashkeys else num,cached)
monthly.write(len(keys)+6,0,'MRR, customer pools and stock use Month 12 balance in total column.',note)
monthly.conditional_format(4,1,len(keys)+3,13,{'type':'cell','criteria':'<','value':0,'format':w.add_format({'font_color':'#B94343'})})
# Short-horizon target sheets: transaction flows sum, balances do not.
target_spec=json.loads((HERE/'target-spec.json').read_text(encoding='utf-8'))
target_head=w.add_format({'bold':True,'bg_color':'#E3EEE2','font_color':navy,'text_wrap':True,'valign':'vcenter'})
target_label=w.add_format({'font_color':navy,'text_wrap':True,'valign':'vcenter'})
target_money=w.add_format({'num_format':'$#,##0.00;[Red]($#,##0.00);$0.00','valign':'vcenter'})
target_count=w.add_format({'num_format':'0.00;[Red](0.00);0','valign':'vcenter'})
target_percent=w.add_format({'num_format':'0.0"%"','valign':'vcenter'})
def target_cell(key,month):
 r=rows[month-1];c=col(month)
 def ref(k):return f"'Monthly Model'!{c}{mr[k]}"
 if key in mr:return '='+ref(key),r[key]
 if key in a:return '='+A(key),a[key]
 if key in ['dailyBuyers','dailyAds']:
  k='newCustomers' if key=='dailyBuyers' else 'adSpend'
  return '='+ref(k)+'/30',r[k]/30
 if key=='membershipRevenue':return '='+ref('mrr'),r['mrr']
 if key=='setupExpense':return ('='+A('setup'),a['setup']) if month==1 else ('=0',0)
 if key=='afterSetup':return '='+ref('profit')+('-'+A('setup') if month==1 else ''),r['profit']-(a['setup'] if month==1 else 0)
 if key in ['prelaunchInventory','prelaunchCash']:
  if month!=1:return '=0',0
  extra=key=='prelaunchCash'
  return f"={A('initialUnits')}*{A('cost')}"+('+'+A('setup') if extra else ''),a['initialUnits']*a['cost']+(a['setup'] if extra else 0)
 if re.match(r'cohort[123]Paid$',key):
  start=int(key[6]);cohort_rows=[(rr,vs) for st,t,rr,vs in cr if st==start and month>start]
  return '='+('+'.join(f"'VIP Cohorts'!{col(month+3)}{rr}" for rr,vs in cohort_rows) or '0'),sum(vs[month-1] for rr,vs in cohort_rows)
 raise ValueError(key)
for n,sh in enumerate(launch_sheets,start=1):
 total_col=n+1;note_col=n+2;lastcol=note_col
 sh.merge_range(0,0,0,lastcol,sh.name+' | launch targets',title);sh.set_row(0,36)
 sh.merge_range(1,0,2,lastcol,'Read each month separately, then the period column. Sales, costs and profit sum across the selected months. MRR and member/stock balances use the final month; opening balances use the beginning. These are planning targets, not actual results.',note)
 sh.merge_range(3,0,4,lastcol,'Delivery remains included in $11 per pair. Membership starts billing the month after signup. Refunds and losses are allowances to stay below, not goals to maximize. Fractional customer/order counts are expected values; round up for whole-person operating goals. Daily pacing uses 30 days.',note)
 sh.write_row(6,0,['Target / allowance']+[f'Month {m}' for m in range(1,n+1)]+[f'Through Month {n}','Aggregation / interpretation'],head);sh.set_row(6,32)
 sh.set_column(0,0,45);sh.set_column(1,total_col,19);sh.set_column(note_col,note_col,70);sh.freeze_panes(7,1)
 sh.set_landscape();sh.set_paper(9);sh.fit_to_pages(1,0);sh.repeat_rows(0,6)
 rr=7
 for group in target_spec:
  sh.merge_range(rr,0,rr,lastcol,group['title'],target_head);sh.set_row(rr,26);rr+=1
  for key,lab,mode,fmt,detail in group['rows']:
   style=target_money if fmt=='money' else target_percent if fmt=='percent' else target_count
   sh.write(rr,0,lab,target_label);sh.set_row(rr,42)
   values=[]
   for month in range(1,n+1):
    formula,val=target_cell(key,month);values.append(val);sh.write_formula(rr,month,formula,style,val)
   excelrow=rr+1
   if mode=='sum':formula=f'=SUM(B{excelrow}:{col(n)}{excelrow})';val=sum(values);meaning='PERIOD TOTAL'
   elif mode=='avg':formula=f'=SUM(B{excelrow}:{col(n)}{excelrow})/{n}';val=sum(values)/n;meaning='DAILY AVERAGE'
   elif mode=='start':formula=f'=B{excelrow}';val=values[0];meaning='PERIOD OPENING'
   else:formula=f'={col(n)}{excelrow}';val=values[-1];meaning='CURRENT ASSUMPTION' if fmt=='percent' or key=='cac' else 'FINAL-MONTH VALUE'
   sh.write_formula(rr,total_col,formula,style,val);sh.write(rr,note_col,meaning+' — '+detail,note);rr+=1
 sh.print_area(0,0,rr-1,lastcol)
 sh.conditional_format(7,1,rr-1,total_col,{'type':'cell','criteria':'<','value':0,'format':w.add_format({'font_color':'#B94343'})})
weekly_data=json.loads((HERE/'weekly-base.json').read_text(encoding='utf-8'))
sh=weekly_sheet
sh.merge_range('A1:K1','First 90 days | weekly operating targets',title);sh.set_row(0,36)
sh.merge_range('A2:K3','Four 7-day weeks + a 2-day closeout in each 30-day planning month. These are even daily pacing targets, not calendar dates. Fractional customers and orders are expected averages: aim for the cumulative pace instead of rounding every weekly metric upward. Inputs link to Assumptions and the monthly model.',note)
sh.merge_range('A4:K5','Net revenue means after refunds but before operating expenses, not profit. Membership revenue is prorated for pacing; actual collection timing depends on signup anniversaries. MRR is a monthly run rate and is not added as a weekly metric. $11 already includes product and delivery; figures round for display.',note)
sh.set_column('A:A',31);sh.set_column('B:K',17);sh.freeze_panes(6,1)
sh.set_landscape();sh.set_paper(9);sh.fit_to_pages(1,0);sh.repeat_rows(0,4)
rr=6
for month in weekly_data:
 m=month['month'];sh.merge_range(rr,0,rr,10,f'Month {m} — launch days {(m-1)*30+1}–{m*30}',target_head);sh.set_row(rr,28);rr+=2
 for group in month['groups']:
  fields=group['fields'];sh.merge_range(rr,0,rr,10,group['title'],target_head);rr+=1
  sh.write_row(rr,0,['Planning period']+[f[1] for f in fields],head);sh.set_row(rr,48);rr+=1
  first_row=rr
  for block in group['rows']:
   sh.write(rr,0,f"{block['label']} | month days {block['start']}–{block['end']}",target_label);sh.set_row(rr,28)
   for cc,field in enumerate(fields,start=1):
    key,lab,source,fmt,*rest=field;factor=block['end'] if rest else block['days']
    formula=f"='Monthly Model'!{col(m)}{mr[source]}*{factor}/30"
    sh.write_formula(rr,cc,formula,target_money if fmt=='money' else target_count,block['values'][key])
   rr+=1
  sh.write(rr,0,f'Month {m} total / final pace',target_head);sh.set_row(rr,28)
  for cc,field in enumerate(fields,start=1):
   key,lab,source,fmt,*rest=field
   formula=f'={col(cc)}{rr}' if rest else f'=SUM({col(cc)}{first_row+1}:{col(cc)}{rr})'
   sh.write_formula(rr,cc,formula,target_money if fmt=='money' else target_count,group['totals'][key])
  rr+=2
sh.merge_range(rr,0,rr+2,10,'Pacing assumption: new orders, renewals, reorders and refund allowances are evenly spread over the days in each model month. These weekly targets are not an intramonth cash forecast. Member-renewal rows are billing events, not unique-member totals across multiple months. See Monthly Model for profit and inventory cash.',note)
sh.print_area(0,0,rr+2,10)
weekly_sheet.activate()
# Dashboard and charts all link to formulas, not static screenshots.
dash.set_column('A:A',3);dash.set_column('B:D',24);dash.set_column('E:E',3);dash.set_column('F:H',24)
dash.merge_range('B2:H3','Celeste L’Amour | VIP economics',title);dash.merge_range('B4:H5','12-month planning model · 100 total new customers/month by default · USD. Edit blue cells in Assumptions; charts and financials update in Excel.',note)
kpis=[('Year 1 net revenue',f"=SUM('Monthly Model'!B{mr['netRevenue']}:M{mr['netRevenue']})",summary['revenue']),('Operating profit before tax',f"=SUM('Monthly Model'!B{mr['profit']}:M{mr['profit']})",summary['profit']),('Month 12 membership MRR',f"='Monthly Model'!M{mr['mrr']}",summary['mrr']),('Year 1 ad / acquisition spend',f"=SUM('Monthly Model'!B{mr['adSpend']}:M{mr['adSpend']})",summary['adSpend']),('Profit after one-time setup',f"=SUM('Monthly Model'!B{mr['profit']}:M{mr['profit']})-{A('setup')}",summary['afterSetup']),('Modeled funding floor',f"=-MIN(-{A('initialUnits')}*{A('cost')}-{A('setup')},'Monthly Model'!B{mr['cumulativeCash']}:M{mr['cumulativeCash']})",summary['funding'])]
for i,(lab,formula,val) in enumerate(kpis):
 rr=6+(i//2)*3;cc=1 if i%2==0 else 5;dash.merge_range(rr,cc,rr,cc+2,lab,head);dash.merge_range(rr+1,cc,rr+1,cc+2,'',boldmoney);dash.write_formula(rr+1,cc,formula,boldmoney,val)
charts=[('Monthly operating profit',[('profit',green)],'B17'),('Revenue streams before refunds',[('introRevenue',green),('guestProduct',gold),('repeatRevenue','#4095B2'),('mrr',purple)],'F17'),('Paying VIPs and guest customer pool',[('paidMembers',purple),('guestPool',gold)],'B33'),('Profit versus inventory cash',[('cumulative',gold),('cumulativeCash',green)],'F33')]
for titletext,series,pos in charts:
 ch=w.add_chart({'type':'line'})
 for k,color in series:ch.add_series({'name':labels[k],'categories':['Monthly Model',3,1,3,12],'values':['Monthly Model',mr[k]-1,1,mr[k]-1,12],'line':{'color':color,'width':2.5},'marker':{'type':'circle','size':4}})
 ch.set_title({'name':titletext});ch.set_size({'width':530,'height':290});ch.set_legend({'position':'bottom'});ch.set_y_axis({'num_format':'#,##0' if 'pool' in titletext else '$#,##0','major_gridlines':{'visible':True,'line':{'color':'#E2E7E0'}}});ch.set_chartarea({'border':{'none':True}});dash.insert_chart(pos,ch)
dash.merge_range('B50:H52','Operating profit includes ad spend, product costs, shipping, fees, refunds, exchanges, disputes and fixed overhead. Owner pay defaults to $0. Funding floor uses month-end cash only and excludes supplier lead-time/payout buffers. Read Methodology before relying on outputs.',note)
dash.freeze_panes(5,1)
scen.merge_range('A1:F1','Scenario snapshots · fixed comparisons',title);scen.merge_range('A2:F3','These are saved scenarios, not formulas linked to current blue inputs. To reproduce a scenario, set the Assumptions values listed below or select it in the HTML dashboard.',note)
scen.write_row(4,0,['Scenario','Year net revenue','Year operating profit','M12 MRR','Annual ad spend','Funding floor'],head)
for i,(name,p) in enumerate(data['presets'].items(),start=5):scen.write(i,0,name);scen.write_row(i,1,[p['summary'][k] for k in ['revenue','profit','mrr','adSpend','funding']],money)
scen.write_row(11,0,['Assumption']+list(data['presets']),head)
for i,k in enumerate(a,start=12):scen.write(i,0,descriptions[k][0]);scen.write_row(i,1,[p['assumptions'][k] for p in data['presets'].values()],num)
scen.set_column('A:A',47);scen.set_column('B:F',22);scen.freeze_panes(12,1)
notes.merge_range('A1:D1','Methodology, definitions and evidence',title);notes.set_column('A:A',5);notes.set_column('B:D',40)
text=(HERE/'template.html').read_text(encoding='utf-8')
items=re.findall(r'<li>(.*?)</li>',text,re.S)
items+=['Evidence: https://share.google/aimode/CJsKIS8rpCaYM6bqx — prices and thread scenario only; claims about guaranteed profit were not adopted.', 'Cohort methodology: https://docs.recurly.com/recurly-subscriptions/docs/subscriber-retention — paying subscriber tracking, not validation of assumed churn.', 'The Excel file stores cached starting values and formulas. Excel recalculates automatically after edits. Some previewers show only the cached base. The HTML and Excel are independent copies; changes in one do not sync to the other.', 'Scenario Snapshots are fixed reference values. All other financial outputs and charts reference editable inputs. There is no live Shopify connection.', 'No universal realistic churn rate exists for this unlaunched club. Base 35/20/15/12 percent is a cautious hypothesis, with downside and upside scenarios. All presets assume 100 new customers per month.']
for i,item in enumerate(items):
 plain=html.unescape(re.sub('<[^>]+>','',item));rr=3+i*5;notes.merge_range(rr,1,rr+3,3,plain,note)
w.close()
print(out)
