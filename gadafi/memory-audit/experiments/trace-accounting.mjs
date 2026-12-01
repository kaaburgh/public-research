// SPDX-License-Identifier: MIT
// Synthetic trace accounting checks; no game data or external code.
function selfTest(){
 const assert=(x,m)=>{if(!x)throw Error(m)};
 // A trace of intervals in one clock domain; not a dependency-graph critical path.
 function union(xs,a,b){
   let end=a,sum=0;
   for(const [s,t] of xs.map(([s,t])=>[Math.max(a,s),Math.min(b,t)]).filter(([s,t])=>t>s).sort((x,y)=>x[0]-y[0])){
     sum+=Math.max(0,t-Math.max(s,end));end=Math.max(end,t);
   }
   return sum;
 }
 function analyze(frame,events){
   const [a,b]=frame;if(!(Number.isFinite(a)&&Number.isFinite(b)&&b>a))throw Error("invalid frame");
   for(const e of events)if(!Number.isFinite(e.start)||!Number.isFinite(e.end)||e.end<e.start)throw Error("invalid interval");
   const intervals=kind=>events.filter(e=>e.kind===kind).map(e=>[e.start,e.end]);
   const gpu=intervals("gpu"),cpu=intervals("cpu"),wait=intervals("wait");
   const reasons={};
   for(const reason of new Set(events.filter(e=>e.kind==="wait").map(e=>e.reason??"unknown")))reasons[reason]=union(events.filter(e=>e.kind==="wait"&&(e.reason??"unknown")===reason).map(e=>[e.start,e.end]),a,b);
   const intersections=(x,y)=>x.flatMap(([s,t])=>y.map(([u,v])=>[Math.max(s,u),Math.min(t,v)]));
   const busy=union(gpu,a,b),cpuBusy=union(cpu,a,b);
   return {frame:b-a,gpuBusy:busy,gpuIdle:b-a-busy,cpuBusy,cpuGpuOverlap:union(intersections(cpu,gpu),a,b),waitUnion:union(wait,a,b),waitGpuOverlap:union(intersections(wait,gpu),a,b),waitReasons:reasons};
 }
 const fixture=[{kind:"gpu",start:0,end:10},{kind:"gpu",start:5,end:15},{kind:"cpu",start:10,end:20},{kind:"wait",reason:"read",start:2,end:8},{kind:"wait",reason:"ring",start:6,end:12}];
 const observed=analyze([0,20],fixture);
 assert(observed.gpuBusy===15,"overlap double count");assert(observed.gpuIdle===5,"idle");assert(observed.cpuGpuOverlap===5,"cpu gpu overlap");assert(observed.waitUnion===10,"overlapping reasons");assert(observed.waitGpuOverlap===10,"wait on busy gpu");assert(observed.waitReasons.read===6&&observed.waitReasons.ring===6,"per reason");
 assert(analyze([5,10],fixture).gpuBusy===5,"frame clipping");assert(analyze([0,20],[]).gpuIdle===20,"empty trace");
 let rejected=false;try{analyze([0,20],[{kind:"gpu",start:4,end:3}])}catch{rejected=true}assert(rejected,"invalid interval");
 return {checks:9,fixture:observed};
}
console.log(JSON.stringify(selfTest(), null, 2));
