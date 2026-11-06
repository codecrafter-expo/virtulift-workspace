/* Pure cohort model. USD. All assumptions are editable estimates, not actuals. */
(function(root){
const defaults={customers:100,vip:80,guestConvert:0,guestRepeat:0,cac:40,mix2:65,mix4:25,mix6:10,p2:64.95,p4:114.95,p6:154.95,guestPrice:78,guestShip:6.95,repeatPrice:44,fee:12.95,cost:11,ship2:6,ship4:8,ship6:10,shipRepeat:6,processing:2.9,transaction:.30,refund:8,returnLabel:6,exchange:6,memberRefund:2,dispute:.3,disputeFee:15,churn1:35,churn2:20,churn3:15,churn4:12,reorder:8,delay2:2,delay4:4,delay6:6,overhead:750,owner:0,initialUnits:700,buffer:1,setup:1500};
function calculate(a){
 const sumMix=a.mix2+a.mix4+a.mix6;if(sumMix<=0)throw Error('Bundle weights must total more than zero.');
 const tiers=[{n:2,w:a.mix2/sumMix,p:a.p2,s:a.ship2,d:a.delay2},{n:4,w:a.mix4/sumMix,p:a.p4,s:a.ship4,d:a.delay4},{n:6,w:a.mix6/sumMix,p:a.p6,s:a.ship6,d:a.delay6}];
 const cohorts=[],rows=[];let guests=0,cumulative=0,stock=a.initialUnits,cash=-stock*a.cost-a.setup;
 for(let month=1;month<=12;month++){
  let paid=0,lost=0,repeat=0,eligible=0,firstPaid=0,renewalPaid=0,opening=cohorts.reduce((s,c)=>s+c.count,0);
  for(const c of cohorts){const age=month-c.start;const churn=[a.churn1,a.churn2,a.churn3][age-1]??a.churn4;const prior=c.count;c.count*=1-churn/100;lost+=prior-c.count;paid+=c.count;if(age===1)firstPaid+=c.count;else renewalPaid+=c.count;if(age>=c.delay){eligible+=c.count;repeat+=c.count*a.reorder/100;}}
  const guestOpening=guests,converted=guestOpening*a.guestConvert/100;guests-=converted;
  const guestOrders=guests*a.guestRepeat/100;
  const newVip=a.customers*a.vip/100,newGuests=a.customers-newVip;
  let introRevenue=0,introUnits=0,introShip=0;const counts=[];
  for(const t of tiers){const n=newVip*t.w;counts.push(n);introRevenue+=n*t.p;introUnits+=n*t.n;introShip+=n*t.s;cohorts.push({start:month,count:n,delay:t.d});}
  if(converted)cohorts.push({start:month,count:converted,delay:1});
  guests+=newGuests;
  const guestProduct=(newGuests+guestOrders)*a.guestPrice,guestShipping=(newGuests+guestOrders)*a.guestShip;
  const repeatRevenue=repeat*a.repeatPrice,productRevenue=introRevenue+guestProduct+repeatRevenue,mrr=paid*a.fee;
  const grossRevenue=productRevenue+guestShipping+mrr;
  const orders=a.customers+guestOrders+repeat,units=introUnits+newGuests+guestOrders+repeat;
  const productRefund=(productRevenue+guestShipping)*a.refund/100,subscriptionRefund=mrr*a.memberRefund/100;
  const refunds=productRefund+subscriptionRefund,netRevenue=grossRevenue-refunds;
  const exchanges=orders*a.exchange/100,replacementUnits=exchanges,totalUnits=units+replacementUnits;
  const cogs=units*a.cost,replacementCogs=replacementUnits*a.cost;
  const outbound=introShip+(newGuests+guestOrders+repeat)*a.shipRepeat;
  const refundLabels=orders*a.refund/100*a.returnLabel;
  const exchangeShipping=exchanges*(a.returnLabel+a.shipRepeat);
  const fees=grossRevenue*a.processing/100+(orders+paid)*a.transaction;
  const disputeLoss=netRevenue*a.dispute/100,disputeFees=(orders+paid)*a.dispute/100*a.disputeFee;
  const adSpend=a.customers*a.cac,overhead=a.overhead+a.owner;
  const costs=cogs+replacementCogs+outbound+refundLabels+exchangeShipping+fees+disputeLoss+disputeFees+adSpend+overhead;
  const profit=netRevenue-costs;cumulative+=profit;
  const openingStock=stock,purchases=Math.max(0,totalUnits*(1+a.buffer)-stock);stock+=purchases-totalUnits;
  const inventoryPayment=purchases*a.cost,operatingCash=profit+cogs+replacementCogs-inventoryPayment;cash+=operatingCash;
  rows.push({month,newCustomers:a.customers,newVip,newGuests,guestOpening,guestConversions:converted,guestPool:guests,guestRepeatOrders:guestOrders,bundle2:counts[0],bundle4:counts[1],bundle6:counts[2],openingMembers:opening,cancellations:lost,firstPaid,renewalPaid,paidMembers:paid,newFreeMembers:newVip+converted,endMembers:paid+newVip+converted,eligibleReorders:eligible,repeatOrders:repeat,introRevenue,guestProduct,guestShipping,repeatRevenue,mrr,grossRevenue,productRefund,subscriptionRefund,netRevenue,orders,units,replacementUnits,totalUnits,cogs,replacementCogs,outbound,refundLabels,exchangeShipping,fees,disputeLoss,disputeFees,adSpend,overhead,costs,profit,cumulative,openingStock,purchaseUnits:purchases,inventoryPayment,endingStock:stock,operatingCash,cumulativeCash:cash});
 }
 const total=k=>rows.reduce((s,r)=>s+r[k],0);
 return {rows,tiers,summary:{revenue:total('netRevenue'),gross:total('grossRevenue'),profit:total('profit'),afterSetup:total('profit')-a.setup,mrr:rows[11].mrr,adSpend:total('adSpend'),funding:-Math.min(-a.initialUnits*a.cost-a.setup,...rows.map(r=>r.cumulativeCash)),endingCash:cash,initialCash:a.initialUnits*a.cost+a.setup,inventory:stock*a.cost}};
}
const presets={base:{...defaults},original:{...defaults,vip:100,churn1:25,churn2:15,churn3:10,churn4:8,reorder:12,delay2:1,delay4:1,delay6:1},downside:{...defaults,vip:60,cac:50,churn1:50,churn2:30,churn3:20,churn4:18,refund:12,exchange:10,reorder:4},upside:{...defaults,vip:90,cac:30,churn1:25,churn2:15,churn3:10,churn4:8,refund:5,exchange:4,reorder:12}};
root.VipModel={defaults,calculate,presets};if(typeof module!=='undefined')module.exports=root.VipModel;
})(typeof window==='undefined'?globalThis:window);
