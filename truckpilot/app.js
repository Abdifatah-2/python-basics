"use strict";
const $ = s=>document.querySelector(s);
const money = x=>x===null?'—':x.toLocaleString("en-US",{style:"currency",currency:"USD"});
const fmt = x=>x.toLocaleString("en-US",{maximumFractionDigits:3});
const sample = Ledger.validate([
 ["2026-09-29","L-102","MN",316,15,50,189,940,182],
 ["2026-10-04","L-103","IA",210,35,100,372,1350,95],
 ["2026-10-04","L-103","IL",165,10,0,0,0,60],
 ["2026-10-05","L-103","IN",120,0,10,37,0,75],
 ["2026-10-13","L-104","IN",286,44,55,195,1020,205],
 ["2026-10-16","L-105","IL",318,40,47,181,1250,238],
 ["2026-10-23","L-106","IA",404,32,70,259,1430,295]
].map(([date,trip,state,loaded,empty,gallons,fuel,revenue,other])=>
  ({date,trip,state,loaded,empty,gallons,fuel,revenue,other})));
const key="truckpilot.ledger.v1";
let personal=[], demo=[...sample], demoMode=true, editing=-1, readable=true;
try {
  const saved=localStorage.getItem(key);
  if(saved!==null){personal=Ledger.validate(JSON.parse(saved));demoMode=false;}
} catch {
  readable=false;
  $("#warning").textContent="Saved data unavailable. Changes are temporary. Download backups before closing.";
}
function all(){return demoMode?demo:personal;}
function commit(rows){
  const valid=Ledger.validate(rows);
  if(demoMode){demo=valid;return;}
  if(readable){
    try{localStorage.setItem(key,JSON.stringify(valid));}
    catch{throw Error("Storage failed. Back up your ledger and free browser space.");}
  }
  personal=valid;
}
function visible(){
  return all().filter(r=>!$("#period").value||Ledger.quarter(r.date)===$("#period").value);
}
function table(container,headers,rows,actions){
  const table=document.createElement("table");
  const head=table.createTHead().insertRow();
  for(const name of headers){
    const th=document.createElement("th");th.textContent=name;head.append(th);
  }
  const body=table.createTBody();
  rows.forEach((row,i)=>{
    const tr=body.insertRow();
    for(const value of row)tr.insertCell().textContent=value;
    if(actions)actions(tr.insertCell(),i);
  });
  $(container).replaceChildren(rows.length?table:"No entries for this period.");
}
function render(period=$("#period").value){
  $("#mode").textContent=demoMode?"Open my ledger →":"View sample";
  $("#banner").textContent=demoMode?"Sample ledger · Fictional trips. Changes here are temporary. Open your ledger to save personal entries.":"My ledger · Keep regular backups. Only data in this browser is available.";
  $("#reset").hidden=!demoMode;
  $("#restore").hidden=demoMode;
  const periods=[...new Set(all().map(r=>Ledger.quarter(r.date)))].sort().reverse();
  $("#period").replaceChildren(new Option("All quarters",""),...periods.map(s=>new Option(s,s)));
  $("#period").value=periods.includes(period)?period:"";
  const rows=visible().sort((a,b)=>b.date.localeCompare(a.date));
  const t=Ledger.summarize(rows);
  const card=(name,value,note)=>'<article><small>'+name+'</small><b>'+value+'</b>'+note+'</article>';
  $("#metrics").innerHTML=card("Cash after costs",money(t.net),money(t.perMile)+" per total mile")+
    card("Total revenue",money(t.revenue),new Set(rows.map(r=>r.trip)).size+" load IDs")+
    card("Recorded costs",money(t.other+t.fuel),money(t.fuel)+" fuel")+
    card("Total miles",fmt(t.miles),fmt(t.empty)+" unpaid miles");
  const states=Ledger.grouped(rows,"state");
  $("#bars").replaceChildren();
  if(!states.length)$("#bars").textContent="Add your first trip to see distances.";
  for(const r of states){
    const node=document.createElement("div");
    node.innerHTML='<div class="row"><b>'+r.id+'</b><span>'+fmt(r.miles)+' mi</span></div>'+
      '<div class="track"><div style="width:'+100*r.miles/(states[0].miles||1)+'%"></div></div>';
    $("#bars").append(node);
  }
  table("#stateTable",["State","Loaded mi","Empty mi","Bought gal","Fuel paid"],
    states.map(s=>[s.id,fmt(s.loaded),fmt(s.empty),fmt(s.gallons),money(s.fuel)]));
  table("#records",["Date","Load","State","Miles","Revenue","Fuel","Other","Actions"],
    rows.map(r=>[r.date,r.trip,r.state,fmt(Ledger.summarize([r]).miles),money(r.revenue),money(r.fuel),money(r.other)]),
    (cell,i)=>{
      const index=all().indexOf(rows[i]);
      const edit=document.createElement("button"),del=document.createElement("button");
      edit.textContent="Edit";edit.onclick=()=>openForm(index);
      del.textContent="Delete";del.className="danger";
      del.onclick=()=>{
        if(confirm("Delete this "+rows[i].trip+" entry?")){
          try{commit(all().filter((r,j)=>j!==index));render();}
          catch(e){alert(e.message);}
        }
      };
      cell.append(edit,del);
    });
  $("#export").disabled=!rows.length;
  $("#export").textContent=$("#period").value?"Export quarter CSV ↓":"Export all CSV ↓";
}
function field(parent,name,label,value,type="number"){
  const l=document.createElement("label");
  l.textContent=label;
  const f=document.createElement(type==="select"?"select":"input");
  if(type==="select")Ledger.states.forEach(s=>f.add(new Option(s,s)));
  else f.type=type;
  if(type==="number"){f.min=0;f.step=name==="gallons"?".001":".01";}
  f.required=true;f.value=value;f.name=name;l.append(f);$(parent).append(l);
}
function openForm(index){
  editing=index;
  $("#error").textContent="";
  $("#formTitle").textContent=(editing<0?"Add":"Edit")+(demoMode?" sample entry":" ledger entry");
  const now=new Date();
  const r=all()[index]||{date:new Date(now-now.getTimezoneOffset()*60000).toISOString().slice(0,10),trip:"",state:"IA"};
  $("#fields").replaceChildren();
  field("#fields","date","Date",r.date,"date");
  field("#fields","trip","Load ID",r.trip,"text");
  field("#fields","state","State",r.state,"select");
  for(const [k,v] of Object.entries({loaded:"Loaded mi",empty:"Empty mi",gallons:"Gallons bought",fuel:"Fuel paid ($)",revenue:"Revenue ($)",other:"Other costs ($)"}))
    field("#fields",k,v,r[k]??0);
  $("dialog").showModal();
}
$("#entry").onsubmit=e=>{
  e.preventDefault();
  try{
    const r=Ledger.parse(Object.fromEntries(new FormData(e.target)));
    const copy=[...all()];copy[editing<0?copy.length:editing]=r;commit(copy);
    $("dialog").close();render(Ledger.quarter(r.date));
  }catch(err){$("#error").textContent=err.message;}
};
$("#cancel").onclick=()=>$("dialog").close();
$("#add").onclick=()=>openForm(-1);
$("#period").onchange=()=>render();
$("#mode").onclick=()=>{demoMode=!demoMode;tab(false);render("");};
$("#reset").onclick=()=>{demo=[...sample];render("2026 Q4");};
function download(text,name,type){
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob([text],{type}));a.download=name;a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),2000);
}
$("#export").onclick=()=>download(Ledger.csv(visible()),"TruckPilot-"+($("#period").value||"all")+".csv","text/csv");
$("#backup").onclick=()=>download(JSON.stringify(all(),null,2),demoMode?"sample.json":"truckpilot-backup.json","application/json");
$("#restore").onclick=()=>$("#file").click();
$("#file").onchange=async e=>{
  const file=e.target.files[0];if(!file)return;
  try{
    if(file.size>5000000)throw Error("Backup exceeds 5 MB.");
    const rows=Ledger.validate(JSON.parse(await file.text()));
    if(!demoMode&&confirm("Replace all personal records with "+rows.length+" backup entries?")){
      commit(rows);render("");
    }
  }catch(err){alert("Restore cancelled. "+err.message);}
  e.target.value="";
};
function tab(calc){
  $("#ledger").hidden=calc;$("#calculator").hidden=!calc;
  $("#ledgerTab").classList.toggle("active",!calc);
  $("#quoteTab").classList.toggle("active",calc);
  $("#banner").hidden=calc;
}
$("#quoteTab").onclick=()=>tab(true);$("#ledgerTab").onclick=()=>tab(false);
for(const [k,label,value] of [
 ["loaded","Loaded miles",500],["empty","Empty miles to pickup",75],["mpg","Truck MPG",6.5],
 ["price","Diesel per gallon ($)",3.8],["costs","Other costs ($)",420],
 ["offer","Load offer ($)",1450],["target","Target net per mile ($)",1.25]
])field("#quote",k,label,value);
function calculate(){
  try{
    const q=Ledger.quote(Object.fromEntries(new FormData($("#quote"))));
    $("#estimate").innerHTML="<small>OFFER VS TARGET</small><b>"+money(Math.abs(q.gap))+
      (q.gap>=0?" above target":" below target")+"</b>Target offer<b>"+money(q.minimum)+
      "</b>Estimated cash after costs<b>"+money(q.margin)+"</b><p>"+fmt(q.miles)+
      " total miles · "+money(q.fuel)+" estimated fuel</p>";
  }catch(err){$("#estimate").textContent=err.message;}
}
$("#quote").oninput=calculate;
$("#quote").onsubmit=e=>e.preventDefault();
calculate();render(demoMode?"2026 Q4":"");
