// SPDX-License-Identifier: MIT
// Independent importer for the documented VIctory Chrome trace format.
import { readFileSync } from 'node:fs';
function analyzeTrace(input, summaryText = null) {
  const events = Array.isArray(input) ? input : input?.traceEvents;
  if (!Array.isArray(events)) throw new Error("expected Chrome traceEvents array");
  const warnings = [];
  if (summaryText === null) warnings.push("companion summary absent; lost-event count unknown");
  else {
    const m = summaryText.match(/(\d+) events were lost: the buffer was full/);
    if (m && Number(m[1]) > 0) warnings.push(`${m[1]} events lost; coverage incomplete`);
  }
  const names = new Map(), spans = [], markers = [];
  let sent = 0, gpuSpans = 0, ignored = 0, invalid = 0;
  const key = e => `${e.pid}:${e.tid}`;
  for (const e of events) {
    if (!e || typeof e !== "object") { invalid++; continue; }
    if (e.ph === "M" && e.name === "thread_name") { names.set(key(e), String(e.args?.name ?? key(e))); continue; }
    if (e.ph === "i" && e.name === "a frame ends") {
      if (Number.isFinite(e.ts)) markers.push(e.ts); else invalid++;
      continue;
    }
    if (e.ph !== "X") { ignored++; continue; }
    if (!Number.isFinite(e.ts) || !Number.isFinite(e.dur) || e.dur < 0 ||
        !Number.isFinite(e.ts + e.dur) || !Number.isInteger(e.pid) || !Number.isInteger(e.tid)) {
      invalid++; continue;
    }
    const gpu = e.pid === 1 && e.tid === 0 && /^submission \d+$/.test(e.name);
    if (gpu) gpuSpans++;
    if (e.cat === "Sent") sent++;
    spans.push({start:e.ts,end:e.ts+e.dur,thread:key(e),kind:gpu?"gpu":e.cat==="wait"?"wait":"host",
      label:e.cat==="wait"?String(e.args?.what??"unknown wait"):String(e.name??"unnamed"), category:e.cat??""});
  }
  if (invalid) warnings.push(`${invalid} malformed events ignored`);
  if (gpuSpans === 0) warnings.push("no recorded GPU submission timestamps");
  if (sent !== gpuSpans) warnings.push(`Sent events (${sent}) and GPU intervals (${gpuSpans}) differ; coverage not established`);
  const bounds = [...new Set(markers)].sort((a,b)=>a-b);
  if (bounds.length !== markers.length) warnings.push("duplicate frame markers");
  if (bounds.length < 2) warnings.push("fewer than two frame-end markers; no complete frame interval");
  const union = xs => {
    let end=-Infinity, sum=0;
    for (const [a,b] of xs.sort((x,y)=>x[0]-y[0])) {
      if (b<=a) continue;
      sum += Math.max(0,b-Math.max(a,end)); end=Math.max(end,b);
    }
    return sum;
  };
  const intersect = (xs,a,b)=>xs.filter(x=>x.start<b&&x.end>a).map(x=>[Math.max(x.start,a),Math.min(x.end,b)]);
  const frames = [];
  for(let i=1;i<bounds.length;i++) {
    const a=bounds[i-1],b=bounds[i], relevant=spans.filter(x=>x.start<b&&x.end>a);
    const gpu=relevant.filter(x=>x.kind==="gpu");
    const groups=new Map();
    for(const x of relevant.filter(x=>x.kind!=="gpu")) {
      if(!groups.has(x.thread)) groups.set(x.thread,[]);
      groups.get(x.thread).push(x);
    }
    const threads=[];
    for(const [thread,xs] of groups) {
      const byLabel=new Map();
      for(const x of xs) {
        const k=JSON.stringify([x.kind,x.category,x.label]);
        if(!byLabel.has(k)) byLabel.set(k,[]);
        byLabel.get(k).push(x);
      }
      const labels=[...byLabel].map(([k,ys])=>{
        const [kind,category,label]=JSON.parse(k);
        return {kind,category,label,events:ys.length,unionUs:union(intersect(ys,a,b))};
      }).sort((x,y)=>y.unionUs-x.unionUs);
      threads.push({thread,name:names.get(thread)??thread,hostSpanUnionUs:union(intersect(xs.filter(x=>x.kind==="host"),a,b)),
        waitUnionUs:union(intersect(xs.filter(x=>x.kind==="wait"),a,b)),labels});
    }
    threads.sort((x,y)=>x.thread.localeCompare(y.thread));
    const gpuUnion=union(intersect(gpu,a,b));
    frames.push({startUs:a,endUs:b,frameUs:b-a,recordedGpuUnionUs:gpuSpans?gpuUnion:null,
      gpuIntervalCoverageEstablished:false,threads});
  }
  return {format:"victory-chrome-trace-v1",units:"us",warnings,counts:{events:events.length,frameMarkers:markers.length,
    completeIntervals:frames.length,sent,gpuSpans,ignored,invalid},frames,
    caveat:"Host spans include waits and nesting, not CPU utilization. GPU intervals are only recorded submissions, not proven device occupancy. No critical-path or idle-time inference."};
}
function selfTest(){
 const eq=(x,y,m)=>{if(x!==y)throw Error(`${m}: ${x} != ${y}`)};
 const X=(tid,ts,dur,name,cat="Span",args={})=>({ph:"X",pid:1,tid,ts,dur,name,cat,args});
 const mark=ts=>({ph:"i",pid:1,tid:2,ts,name:"a frame ends"});
 const fixture={traceEvents:[
  {ph:"M",pid:1,tid:2,name:"thread_name",args:{name:"submit"}},
  mark(10),mark(30),mark(50),
  X(2,5,20,"refreshes of copies"),X(2,12,8,"refreshes of copies"),X(2,15,20,"other"),
  X(2,18,8,"wait","wait",{what:"fence"}),X(2,22,10,"wait","wait",{what:"lock"}),
  X(3,10,5,"worker"),X(0,8,12,"submission 1",""),X(0,15,20,"submission 2",""),
  X(2,7,1,"sent","Sent"),X(2,14,1,"sent","Sent"),
  {ph:"s",pid:1,tid:2,ts:18,name:"woke"},{ph:"X",pid:1,tid:2,ts:20,dur:-1,name:"bad"}]};
 const r=analyzeTrace(fixture,"2 events were lost: the buffer was full");
 const f=r.frames[0],t=f.threads.find(x=>x.thread==="1:2");
 eq(r.frames.length,2,"complete frame intervals");eq(f.frameUs,20,"duration");
 eq(f.recordedGpuUnionUs,20,"overlapping GPU intervals union");eq(r.frames[1].recordedGpuUnionUs,5,"cross frame clipping");
 eq(t.hostSpanUnionUs,20,"nested host spans union");eq(t.waitUnionUs,12,"overlap waits union");
 eq(t.labels.find(x=>x.label==="refreshes of copies").unionUs,15,"nested same-label union");
 eq(t.name,"submit","thread metadata");eq(r.counts.invalid,1,"invalid event");eq(r.counts.ignored,1,"flow ignored");
 eq(r.warnings.some(x=>x.includes("2 events lost")),true,"loss warning");
 eq(analyzeTrace({traceEvents:[mark(1),mark(2)]}).frames[0].recordedGpuUnionUs,null,"absent GPU not zero");
 eq(analyzeTrace([mark(1)]).frames.length,0,"partial trace");
 eq(analyzeTrace([mark(1),mark(1),mark(2)]).warnings.includes("duplicate frame markers"),true,"duplicates");
 let threw=false;try{analyzeTrace({})}catch{threw=true}eq(threw,true,"malformed root");
 return {checks:15,completeIntervals:r.frames.length,firstFrame:{frameUs:f.frameUs,recordedGpuUnionUs:f.recordedGpuUnionUs,hostSpanUnionUs:t.hostSpanUnionUs,waitUnionUs:t.waitUnionUs},warnings:r.warnings};
}
const args=process.argv.slice(2);
if(args.length===1 && args[0]==='--self-test') console.log(JSON.stringify(selfTest(),null,2));
else if(args.length===1 || args.length===2) console.log(JSON.stringify(analyzeTrace(JSON.parse(readFileSync(args[0],'utf8')),args[1]?readFileSync(args[1],'utf8'):null),null,2));
else { console.error('usage: node trace-import.mjs TRACE.json [SUMMARY.txt] | --self-test'); process.exitCode=2; }
