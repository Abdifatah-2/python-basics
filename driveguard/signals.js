"use strict";
const Signals = (() => {
  const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
  const mid=(a,b)=>({x:(a.x+b.x)/2,y:(a.y+b.y)/2});
  function eye(points){
    return (distance(points[1],points[5])+distance(points[2],points[4]))/
      (2*distance(points[0],points[3]));
  }
  function measure(p){
    if(!p||p.length!==68)return null;
    const a=mid(p[36],p[39]), b=mid(p[42],p[45]), center=mid(a,b);
    const span=distance(a,b);
    if(span<24)return null;
    const x=(p[30].x-center.x)*(b.x-a.x)+(p[30].y-center.y)*(b.y-a.y);
    const s={eye:(eye(p.slice(36,42))+eye(p.slice(42,48)))/2,
      mouth:distance(p[62],p[66])/distance(p[60],p[64]),offset:x/(span*span)};
    return Object.values(s).every(Number.isFinite)?s:null;
  }
  const rules=[
    ["Low eye opening",1.2,(s,c)=>s.eye<c.eye*.65],
    ["Mouth open",1.5,(s,c)=>s.mouth>Math.max(.45,c.mouth+.3)],
    ["Head offset",1.2,(s,c)=>Math.abs(s.offset-c.offset)>.27]
  ];
  const neutral={eye:.30,mouth:.08,offset:0};
  function calibrate(samples){
    if(samples.length<12)throw Error("Need at least 12 clear frames.");
    const c={};
    for(const k of Object.keys(neutral)){
      const a=samples.map(s=>s[k]).sort((a,b)=>a-b);
      c[k]=a[Math.floor(a.length/2)];
    }
    if(!Object.values(c).every(Number.isFinite)||c.eye<.14||c.mouth>.35||Math.abs(c.offset)>.25)
      throw Error("Look straight ahead with eyes open and mouth relaxed. Restart camera.");
    return c;
  }
  class Monitor {
    constructor(baseline=neutral){
      this.base=baseline;
      this.active=new Map();
      this.events=[];
      this.last=-1;
    }
    update(t,s){
      if(!Number.isFinite(t)||t<0||t<=this.last)throw Error("Use increasing seconds.");
      if(!s||t-this.last>.5)this.active.clear();
      this.last=t;
      if(!s)return [];
      const current=[];
      for(const [name,hold,match] of rules){
        if(!match(s,this.base)){this.active.delete(name);continue;}
        if(!this.active.has(name))this.active.set(name,{start:t});
        const entry=this.active.get(name);
        if(t-entry.start+1e-8>=hold){
          if(!entry.event){
            entry.event={name,start:entry.start,trigger:t,end:t};
            this.events.push(entry.event);
          }
          entry.event.end=t;
          current.push(name);
        }
      }
      return current;
    }
  }
  function demo(t){
    if(t>=12&&t<13)return null;
    return {eye:t>=2&&t<4 ? .09 : .30+.012*Math.sin(5*t),
      mouth:t>=5&&t<7.5 ? .66 : .08,offset:t>=8.5&&t<11 ? .38 : .01*Math.sin(3*t)};
  }
  return {measure,Monitor,calibrate,demo,neutral};
})();
if(typeof module!=="undefined")module.exports=Signals;
