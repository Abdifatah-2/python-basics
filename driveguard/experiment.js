"use strict";
const {Monitor,demo}=require("./signals");
console.log("rate_hz,samples,events,eye_trigger_s,mouth_trigger_s,offset_trigger_s");
for(const hz of [1,2,5,10,15,30]){
  const m=new Monitor();
  for(let i=0;i<=15*hz;i++)m.update(i/hz,demo(i/hz));
  const times=["Low eye opening","Mouth open","Head offset"].map(name=>
    m.events.find(e=>e.name===name)?.trigger.toFixed(3)??"");
  console.log([hz,15*hz+1,m.events.length,...times].join(","));
}
