const test=require("node:test");
const assert=require("node:assert/strict");
const {Monitor,neutral,demo,calibrate,measure}=require("./signals");
const closed={...neutral,eye:.09};
function sequence(s,n,step=.1){
  const m=new Monitor();
  for(let i=0;i<n;i++)m.update(i*step,s);
  return m;
}
test("a short blink stays below threshold",()=>assert.equal(sequence(closed,4).events.length,0));
test("sustained closure triggers once",()=>assert.equal(sequence(closed,80).events.length,1));
test("mouth duration",()=>assert.equal(sequence({...neutral,mouth:.6},16).events[0].trigger,1.5));
test("offset in either direction",()=>{
  for(const offset of [-.35,.35])assert.equal(sequence({...neutral,offset},13).events.length,1);
});
test("neutral observations",()=>assert.deepEqual(sequence(neutral,1000).events,[]));
test("tracking loss resets timers",()=>{
 const m=sequence(closed,10);m.update(1,null);m.update(1.1,closed);m.update(1.4,closed);
 assert.deepEqual(m.events,[]);
});
test("time gap splits runs",()=>{
 const m=sequence(closed,10);m.update(1.6,closed);assert.deepEqual(m.events,[]);
});
test("simultaneous events",()=>assert.equal(sequence({...closed,offset:.5,mouth:.6},22).events.length,3));
test("monotonic timestamps",()=>assert.throws(()=>sequence(neutral,1).update(0,neutral)));
test("median resists outlier",()=>assert.deepEqual(calibrate([...Array(19).fill(neutral),closed]),neutral));
test("bad calibration",()=>assert.throws(()=>calibrate(Array(20).fill(closed))));
test("absent or collapsed landmarks",()=>{
 assert.equal(measure([]),null);assert.equal(measure(Array(68).fill({x:20,y:25})),null);
});
test("second episode after recovery",()=>{
 const m=sequence(closed,15);m.update(1.5,neutral);
 for(let i=16;i<=32;i++)m.update(i/10,closed);
 assert.equal(m.events.length,2);
});
test("15-second replay",()=>{
 const m=new Monitor();
 for(let i=0;i<=150;i++)m.update(i/10,demo(i/10));
 assert.deepEqual(m.events.map(e=>e.trigger),[3.2,6.5,9.7]);
});
