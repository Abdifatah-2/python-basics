"use strict";
const $=s=>document.querySelector(s);
const video=$("video"),canvas=$("#face"),ctx=canvas.getContext("2d");
const plots=[...document.querySelectorAll(".plot")];
let generation=0,stream,session=new Signals.Monitor(),history=[],source="demo",audio,models;
const sec=n=>n.toFixed(2)+" s";

function status(title,message,alert=false){
  $("#status").textContent=title;
  $("#status").style.color=alert?"#ffc075":"white";
  $("#note").textContent=message;
}
function drawFace(s){
  ctx.clearRect(0,0,640,340);
  ctx.strokeStyle="#24435c";ctx.lineWidth=1;
  for(let i=0;i<640;i+=32){
    ctx.beginPath();ctx.moveTo(i,0);ctx.lineTo(i,340);ctx.stroke();
    ctx.beginPath();ctx.moveTo(0,i);ctx.lineTo(640,i);ctx.stroke();
  }
  if(!s)return;
  ctx.lineWidth=3;ctx.strokeStyle="#78e6d3";
  const x=320+s.offset*95;
  function oval(a,b,w,h){
    ctx.beginPath();ctx.ellipse(a,b,w,h,0,0,2*Math.PI);ctx.stroke();
  }
  oval(320,170,113,143);
  for(const a of [x-46,x+46]){
    oval(a,138,26,Math.max(1,s.eye*35));
    if(s.eye>.16)oval(a,138,6,6);
  }
  ctx.beginPath();ctx.moveTo(x,149);ctx.lineTo(x+s.offset*30,192);ctx.lineTo(x-12,192);ctx.stroke();
  oval(x,235,37,Math.max(2,s.mouth*48));
  ctx.fillStyle="#a9c5d6";ctx.font="14px monospace";ctx.fillText("SIMULATED",12,322);
}
function display(t,s){
  $("#time").textContent=t.toFixed(1)+" s";
  history.push({t,s});
  while(history[0].t<t-10)history.shift();
  ["eye","mouth","offset"].forEach((key,i)=>{
    $("#"+key).textContent=s?s[key].toFixed(3):"—";
    const g=plots[i].getContext("2d");
    g.clearRect(0,0,500,66);
    g.strokeStyle=["#0f826d","#3468bd","#a55d15"][i];g.lineWidth=3;
    g.beginPath();
    let last=-Infinity;
    for(const entry of history){
      if(!entry.s){last=-Infinity;continue;}
      const x=500-(t-entry.t)*50;
      const y=61-Math.max(0,Math.min(1,[2,1.1,1][i]*entry.s[key]+(i===2?.5:0)))*56;
      if(entry.t-last>.5)g.moveTo(x,y);else g.lineTo(x,y);
      last=entry.t;
    }
    g.stroke();
  });
}
function events(){
  const body=$("tbody");body.replaceChildren();
  $("#count").textContent=session.events.length;
  $("#empty").hidden=!!session.events.length;
  $("#export").disabled=!session.events.length;
  for(const e of session.events.slice(-40).reverse()){
    const row=body.insertRow();
    for(const value of [e.name,sec(e.start),sec(e.trigger),sec(e.end-e.start)])
      row.insertCell().textContent=value;
  }
}
function observe(t,s){
  const n=session.events.length;
  const slow=session.last>=0&&t-session.last>.5;
  const active=session.update(t,s);
  if(n!==session.events.length&&audio&&$("#sound").checked){
    const osc=audio.createOscillator(), gain=audio.createGain();
    gain.gain.value=.04;osc.connect(gain);gain.connect(audio.destination);
    osc.start();osc.stop(audio.currentTime+.18);
  }
  display(t,s);
  if(active.length||n!==session.events.length)events();
  if(!s)status("Tracking unavailable","Event timers reset until one face is visible.",true);
  else if(slow)status("Sampling too slowly","More than 0.5 seconds between frames. Event timers reset.",true);
  else if(active.length)status(active.join(" · "),"Sustained signal detected. This is an experimental observation.",true);
  else status("Monitoring signals","Watching for sustained changes in the three ratios.");
}
function finish(message="Session stopped",note="Export events before starting another run."){
  generation++;
  if(stream)stream.getTracks().forEach(track=>track.stop());
  stream=null;video.srcObject=null;ctx.clearRect(0,0,640,340);
  $("#stop").disabled=true;
  $("#camera").disabled=$("#demo").disabled=false;
  status(message,note);events();
}
function begin(mode){
  finish();source=mode;history=[];session=new Signals.Monitor();events();
  $("#stop").disabled=false;
  $("#camera").disabled=$("#demo").disabled=true;
  $("#source").textContent=mode==="demo"?"SYNTHETIC REPLAY":"LOCAL CAMERA";
  display(0,null);
  return generation;
}
function replay(){
  const id=begin("demo"),start=performance.now();
  let tick=0;
  function frame(now){
    if(id!==generation)return;
    const target=Math.min(150,Math.floor((now-start)/100));
    while(tick<=target){
      const t=tick++/10,s=Signals.demo(t);
      drawFace(s);observe(t,s);
    }
    if(tick>150){finish("Replay complete","Three sustained events and one tracking gap.");drawFace(Signals.neutral);}
    else requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
async function loadModels(){
  if(!window.faceapi)await new Promise((resolve,reject)=>{
    const script=document.createElement("script");script.src="vendor/face-api.min.js";
    script.onload=resolve;script.onerror=()=>reject(Error("Missing model package. Extract the full ZIP."));
    document.head.append(script);
  });
  await Promise.all([faceapi.nets.tinyFaceDetector.loadFromUri("vendor"),
    faceapi.nets.faceLandmark68TinyNet.loadFromUri("vendor")]);
}
async function camera(){
  if(location.protocol==="file:"){
    status("Open with the launcher","Run Start-Windows.bat or python start.py for camera mode.");return;
  }
  const id=begin("camera");
  try{
    status("Loading local models","Camera starts only with permission.");
    if(!models)models=loadModels().catch(e=>{models=null;throw e;});
    await models;
    if(id!==generation)return;
    const media=await navigator.mediaDevices.getUserMedia({video:{width:640,height:480},audio:false});
    if(id!==generation){media.getTracks().forEach(t=>t.stop());return;}
    stream=media;
    media.getVideoTracks()[0].onended=()=>{if(id===generation)finish("Camera disconnected");};
    video.srcObject=media;await video.play();
    const start=performance.now(),samples=[];
    const opts=new faceapi.TinyFaceDetectorOptions({inputSize:224,scoreThreshold:.45});
    let calibrated=false,previous=-1,lastFrame=start;
    while(id===generation){
      await new Promise(resolve=>requestAnimationFrame(resolve));
      if(id!==generation)return;
      if(video.currentTime===previous||video.readyState<2){
        if(performance.now()-lastFrame>1500)throw Error("Video stalled. Restart the camera.");
        continue;
      }
      previous=video.currentTime;lastFrame=performance.now();
      const faces=await faceapi.detectAllFaces(video,opts).withFaceLandmarks(true);
      if(id!==generation)return;
      const t=(lastFrame-start)/1000;
      const p=faces.length===1?faces[0].landmarks.positions:null;
      const s=Signals.measure(p);
      canvas.width=video.videoWidth;canvas.height=video.videoHeight;
      if(s){
        ctx.fillStyle="#68ffdc";
        for(const pt of p)ctx.fillRect(canvas.width-pt.x-1.5,pt.y-1.5,3,3);
      }
      if(!calibrated){
        if(s)samples.push(s);else samples.length=0;
        display(t,s);
        status("Calibrating "+samples.length+" / 20",s?"Look forward, eyes open, mouth relaxed.":"Center one face in good light.");
        if(samples.length>=20){session=new Signals.Monitor(Signals.calibrate(samples));calibrated=true;}
      }else observe(t,s);
    }
  }catch(e){if(id===generation)finish("Camera unavailable",e.message);}
}
$("#demo").onclick=replay;$("#camera").onclick=camera;$("#stop").onclick=()=>finish();
$("#sound").onchange=()=>{
  if($("#sound").checked){audio=audio||new AudioContext();audio.resume();}
};
$("#export").onclick=()=>{
  const text=["source,signal,start_s,trigger_s,last_seen_s,duration_s",...session.events.map(e=>
    [source,e.name,...[e.start,e.trigger,e.end,e.end-e.start].map(v=>v.toFixed(3))].join(","))].join("\r\n");
  const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([text],{type:"text/csv"}));
  a.download="DriveGuard-"+source+".csv";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
document.addEventListener("visibilitychange",()=>{if(document.hidden&&!$("#stop").disabled)finish();});
window.addEventListener("pagehide",()=>finish());
drawFace(Signals.neutral);
