/* Shared presentation calculations; no changes to the 12-month business model. */
(function(root){
 function value(key,row,rows,a){
  if(key==='dailyBuyers')return row.newCustomers/30;
  if(key==='dailyAds')return row.adSpend/30;
  if(key==='membershipRevenue')return row.mrr;
  if(key==='setupExpense')return row.month===1?a.setup:0;
  if(key==='afterSetup')return row.profit-(row.month===1?a.setup:0);
  if(key==='prelaunchInventory')return row.month===1?a.initialUnits*a.cost:0;
  if(key==='prelaunchCash')return row.month===1?a.initialUnits*a.cost+a.setup:0;
  if(/^cohort[123]Paid$/.test(key)){
   const start=+key[6],age=row.month-start;if(age<=0)return 0;
   let count=rows[start-1].newFreeMembers;
   for(let i=1;i<=age;i++)count*=1-a['churn'+Math.min(i,4)]/100;
   return count;
  }
  if(key in row)return row[key];
  if(key in a)return a[key];
  throw Error('Unknown target metric: '+key);
 }
 function aggregate(values,mode){if(mode==='end')return values.at(-1);if(mode==='start')return values[0];const sum=values.reduce((s,v)=>s+v,0);return mode==='avg'?sum/values.length:sum;}
 function period(rows,a,spec,n){return spec.map(group=>({title:group.title,rows:group.rows.map(([key,label,mode,format,note])=>{const values=rows.slice(0,n).map(r=>value(key,r,rows,a));return {key,label,mode,format,note,values,total:aggregate(values,mode)};})}));}
 const api={value,aggregate,period};root.VipTargets=api;if(typeof module!=='undefined')module.exports=api;
})(typeof window==='undefined'?globalThis:window);
