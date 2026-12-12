const test=require("node:test");
const assert=require("node:assert/strict");
const L=require("./ledger");
const row={date:"2026-09-30",trip:"ia-01",state:"IA",loaded:100,empty:25,fuel:100.30,gallons:30.112,revenue:300.40,other:40};
const q={loaded:500,empty:75,mpg:6.5,price:3.8,costs:420,offer:1450,target:1.25};
test("Normalize load IDs",()=>assert.equal(L.parse(row).trip,"IA-01"));
test("Quarter boundary",()=>assert.deepEqual([L.quarter(row.date),L.quarter("2026-10-01")],["2026 Q3","2026 Q4"]));
test("Invalid day",()=>assert.throws(()=>L.parse({...row,date:"2026-02-29"})));
test("Reject unknown state",()=>assert.throws(()=>L.parse({...row,state:"ZZ"})));
test("Reject negative costs",()=>assert.throws(()=>L.parse({...row,fuel:-1})));
test("Reject spreadsheet formula ID",()=>assert.throws(()=>L.parse({...row,trip:"=SUM(A1)"})));
test("Count empty miles",()=>assert.equal(L.summarize([row]).miles,125));
test("Exact cents across repeat purchases",()=>assert.equal(L.summarize(Array(10).fill(row)).net,1601));
test("Fuel-only stop",()=>assert.equal(L.summarize([{...row,loaded:0,empty:0}]).perMile,null));
test("Keep gallons in purchase state",()=>{
 const r=L.grouped([row,{...row,state:"IL",fuel:0,gallons:0}],"state");
 assert.equal(r.find(s=>s.id==="IL").gallons,0);
});
test("Quote gap",()=>assert.equal(L.quote(q).gap.toFixed(2),"-24.90"));
test("Reject zero MPG",()=>assert.throws(()=>L.quote({...q,mpg:0})));
test("Reject partial backup",()=>assert.throws(()=>L.validate([row,{}])));
test("CSV has nine columns",()=>assert.equal(L.csv([row]).split("\r\n")[1].split(",").length,9));
test("10,000 rows reconcile to independent integer totals",()=>{
 let net=0,dist=0;
 const rows=Array.from({length:10000},(_,i)=>{
   const paid=i*13%91000, fuel=i*7%32000, cents=i*31%20000;
   net+=paid-fuel-cents;dist+=i%530+12;
   return {...row,loaded:i%530,empty:12,revenue:paid/100,fuel:fuel/100,other:cents/100};
 });
 const totals=L.summarize(rows);
 assert.equal(totals.net,net/100);assert.equal(totals.miles,dist);
 console.log('Reconciled',totals.net,totals.miles);
});
