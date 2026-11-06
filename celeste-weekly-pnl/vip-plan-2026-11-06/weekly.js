/* Weekly pacing of monthly targets. These are expected rates, not dated cash receipts. */
(function(root){
 const blocks=[{label:'Week 1',start:1,end:7},{label:'Week 2',start:8,end:14},{label:'Week 3',start:15,end:21},{label:'Week 4',start:22,end:28},{label:'2-day closeout',start:29,end:30}];
 const groups=[
  {title:'Acquisition and bundle-sales targets',fields:[
   ['adSpend','Ad spend','adSpend','money'],['newCustomers','New customers','newCustomers','count'],['newVip','New-buyer VIP signups','newVip','count'],['newGuests','New guest buyers','newGuests','count'],['bundle2','2-pair bundles','bundle2','count'],['bundle4','4-pair bundles','bundle4','count'],['bundle6','6-pair bundles','bundle6','count'],['customerPace','Cumulative new buyers in month','newCustomers','count','cumulative']
  ]},
  {title:'Revenue targets before and after refunds',fields:[
   ['introRevenue','VIP bundle revenue','introRevenue','money'],['guestProduct','Guest product revenue','guestProduct','money'],['guestShipping','Guest shipping collected','guestShipping','money'],['repeatRevenue','VIP repeat revenue','repeatRevenue','money'],['membershipRevenue','Membership fees billed','mrr','money'],['grossRevenue','Gross revenue','grossRevenue','money'],['productRefund','Product refund allowance','productRefund','money'],['subscriptionRefund','Membership refund allowance','subscriptionRefund','money'],['netRevenue','Net revenue after refunds','netRevenue','money'],['revenuePace','Cumulative net revenue in month','netRevenue','money','cumulative']
  ]},
  {title:'Member renewals and repeat-order pacing',fields:[
   ['guestConversions','Existing guests joining VIP','guestConversions','count'],['newFreeMembers','All new VIP enrollments','newFreeMembers','count'],['firstPaid','First paid renewals','firstPaid','count'],['renewalPaid','Later paid renewals','renewalPaid','count'],['renewalTransactions','Total membership billings','paidMembers','count'],['repeatOrders','VIP repeat orders','repeatOrders','count'],['guestRepeatOrders','Guest repeat orders','guestRepeatOrders','count']
  ]}
 ];
 function calculate(rows){return rows.slice(0,3).map(month=>({month:month.month,groups:groups.map(g=>({title:g.title,fields:g.fields,rows:blocks.map(b=>{const days=b.end-b.start+1,values={};for(const [key,,source,,mode] of g.fields)values[key]=month[source]*(mode==='cumulative'?b.end:days)/30;return {...b,days,values};}),totals:Object.fromEntries(g.fields.map(([key,,source])=>[key,month[source]]))}))}));}
 const api={blocks,groups,calculate};root.VipWeekly=api;if(typeof module!=='undefined')module.exports=api;
})(typeof window==='undefined'?globalThis:window);
