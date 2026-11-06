const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const model=require('./model.js'),base=model.calculate(model.defaults);
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-7,`${a} != ${b}`);
near(base.rows[0].outbound,0);near(base.rows[0].exchangeShipping,36);near(base.rows[0].replacementCogs,66);near(base.rows[0].newVip,80);near(base.rows[0].newGuests,20);near(base.rows[0].bundle2,52);near(base.rows[0].bundle4,20);near(base.rows[0].bundle6,8);near(base.rows[1].paidMembers,52);near(base.rows[2].paidMembers,93.6);near(base.rows[1].repeatOrders,0);
for(const r of base.rows){near(r.openingMembers-r.cancellations,r.paidMembers);near(r.newVip+r.newGuests,100);near(r.netRevenue-r.costs,r.profit);near(r.openingStock+r.purchaseUnits-r.totalUnits,r.endingStock);near(r.operatingCash,r.profit+r.cogs+r.replacementCogs-r.inventoryPayment);near(r.adSpend,4000);}
near(base.summary.endingCash,base.summary.profit-model.defaults.setup-base.summary.inventory);
const zero=model.calculate({...model.defaults,vip:0,guestConvert:0});near(zero.summary.mrr,0);
const all=model.calculate({...model.defaults,vip:100});near(all.rows[0].bundle2,65);
const fullChurn=model.calculate({...model.defaults,churn1:100});near(fullChurn.summary.mrr,0);
const converted=model.calculate({...model.defaults,vip:0,guestConvert:100});near(converted.rows[1].guestConversions,100);near(converted.rows[1].paidMembers,0);near(converted.rows[2].paidMembers,65);
const targets=require('./targets.js'),targetSpec=JSON.parse(fs.readFileSync(path.join(__dirname,'target-spec.json'),'utf8'));
for(let n=1;n<=3;n++){
 const view=targets.period(base.rows,model.defaults,targetSpec,n).flatMap(g=>g.rows);
 const get=k=>view.find(r=>r.key===k).total;
 near(get('newCustomers'),100*n);near(get('adSpend'),4000*n);near(get('mrr'),base.rows[n-1].mrr);
 near(get('profit'),base.rows.slice(0,n).reduce((s,r)=>s+r.profit,0));near(get('afterSetup'),get('profit')-1500);
 near(get('paidMembers'),get('cohort1Paid')+get('cohort2Paid')+get('cohort3Paid'));
 near(get('prelaunchCash'),9200);near(get('openingStock'),700);
 assert.ok(view.every(r=>r.values.every(Number.isFinite)&&Number.isFinite(r.total)));
}
const weekly=require('./weekly.js'),weeklyBase=weekly.calculate(base.rows);
for(const scenario of Object.values(model.presets))for(const month of weekly.calculate(model.calculate(scenario).rows))for(const group of month.groups){
 near(group.rows.reduce((s,r)=>s+r.days,0),30);
 for(const [key,,,format,mode] of group.fields){
  if(mode==='cumulative')near(group.rows.at(-1).values[key],group.totals[key]);
  else near(group.rows.reduce((s,r)=>s+r.values[key],0),group.totals[key]);
 }
}
for(const month of weeklyBase){
 const sales=month.groups[0].rows,rev=month.groups[1].rows;
 for(let i=0;i<5;i++){const s=sales[i].values,r=rev[i].values;near(s.newVip+s.newGuests,s.newCustomers);near(s.bundle2+s.bundle4+s.bundle6,s.newVip);near(s.adSpend,40*s.newCustomers);near(r.grossRevenue-r.productRefund-r.subscriptionRefund,r.netRevenue);}
}
const html=fs.readFileSync(path.join(__dirname,'template.html'),'utf8').replace('/* MODEL */',()=>fs.readFileSync(path.join(__dirname,'model.js'),'utf8')).replace('/* TARGETS */',()=>fs.readFileSync(path.join(__dirname,'targets.js'),'utf8')+'\nconst targetSpec='+JSON.stringify(targetSpec)+';\n'+fs.readFileSync(path.join(__dirname,'weekly.js'),'utf8')).replace('/* APP */',()=>fs.readFileSync(path.join(__dirname,'app.js'),'utf8'));
fs.writeFileSync(path.join(__dirname,'Celeste-VIP-12-Month-Dashboard.html'),html);
fs.writeFileSync(path.join(__dirname,'base-model.json'),JSON.stringify({assumptions:model.defaults,...base,presets:Object.fromEntries(Object.entries(model.presets).map(([k,a])=>[k,{assumptions:a,...model.calculate(a)}]))},null,2));
fs.writeFileSync(path.join(__dirname,'weekly-base.json'),JSON.stringify(weeklyBase,null,2));
const wf=weekly.groups.flatMap(g=>g.fields),weeklyHeader=['Month','Period','Days',...wf.map(f=>f[1])];
fs.writeFileSync(path.join(__dirname,'weekly-targets.csv'),weeklyHeader.join(',')+'\n'+weeklyBase.flatMap(m=>m.groups[0].rows.map((r,i)=>[m.month,r.label,r.days,...m.groups.flatMap(g=>g.fields.map(f=>g.rows[i].values[f[0]].toFixed(4)))].join(','))).join('\n'));
const keys=Object.keys(base.rows[0]);fs.writeFileSync(path.join(__dirname,'monthly-base.csv'),keys.join(',')+'\n'+base.rows.map(r=>keys.map(k=>r[k]).join(',')).join('\n'));
console.log('PASS: cohort, guest conversion, churn, inventory, profit, and cash reconciliation. Built dashboard and base exports.');
