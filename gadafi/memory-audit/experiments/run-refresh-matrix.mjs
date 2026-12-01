// SPDX-License-Identifier: MIT
// Independent experiment driver. Requires a reviewed, trusted checkout.
import {spawnSync} from 'node:child_process';
import {mkdirSync,writeFileSync,appendFileSync,existsSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {cpus,totalmem,release} from 'node:os';
function parseBench(stdout) {
  const pattern=/^(wide|small): 4096 spans, (8|64) flushes, 64 submissions, median (\d+(?:\.\d+)?) ms, p95 (\d+(?:\.\d+)?) ms[ \t]*$/gm;
  const rows={};
  for(const m of stdout.replace(/\r\n/g,"\n").matchAll(pattern)){
    if(rows[m[1]])throw Error("duplicate fixture "+m[1]);
    if((m[1]==="wide"?8:64)!==Number(m[2]))throw Error("unexpected flush count");
    const medianMs=Number(m[3]),p95Ms=Number(m[4]);
    if(!(medianMs>0&&p95Ms>=medianMs))throw Error("invalid timing");
    rows[m[1]]={medianMs,p95Ms};
  }
  if(!rows.wide||!rows.small||!/test result: ok\.\s+1 passed;\s+0 failed;/.test(stdout))throw Error("missing fixtures or one successful test");
  if(/nothing measured|test result: FAILED|\btest .+ \.\.\. FAILED\b/i.test(stdout))throw Error("failed or skipped benchmark");
  return rows;
}
function makePlan(blocks,seed=0x5eed1234) {
 if(!Number.isInteger(blocks)||blocks<6||blocks>40)throw Error("blocks must be 6..40");
 let s=seed>>>0;
 const rand=()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s};
 const out=[];
 for(let block=0;block<blocks;block++){
  const modes=[{ask:0,sift:0},{ask:0,sift:1},{ask:1,sift:0},{ask:1,sift:1}];
  for(let i=modes.length-1;i>0;i--){const j=rand()%(i+1);[modes[i],modes[j]]=[modes[j],modes[i]]}
  for(const mode of modes)out.push({block,...mode});
 }
 return out;
}
function selfTest(){
 const eq=(x,y)=>{if(x!==y)throw Error(`${x} != ${y}`)};
 let n=0;const good="wide: 4096 spans, 8 flushes, 64 submissions, median 1.070 ms, p95 1.220 ms\nsmall: 4096 spans, 64 flushes, 64 submissions, median 2.100 ms, p95 2.300 ms\ntest result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 123 filtered out";
 eq(parseBench(good).wide.medianMs,1.07);n++;
 eq(parseBench(good).small.p95Ms,2.3);n++;
 eq(parseBench(good.replace(/\n/g,"\r\n")).wide.medianMs,1.07);n++;
 for(const invalid of [good.replace("1 passed","0 passed"),good.replace("small:","other:"),good+"\n"+good,good.replace("1.220","0.220"),good+"\nnothing measured"]){let failed=false;try{parseBench(invalid)}catch{failed=true}eq(failed,true);n++}
 const p=makePlan(6);eq(p.length,24);n++;
 for(let i=0;i<6;i++){eq(new Set(p.filter(x=>x.block===i).map(x=>`${x.ask}/${x.sift}`)).size,4);n++}
 eq(JSON.stringify(p),JSON.stringify(makePlan(6)));n++;
 return {checks:n,runs:p.length,blocks:6};
}
function runMatrix(checkout, output, blocks=6){
 if(process.platform!=="win32")throw Error("Windows required");
 const root=resolve(checkout),out=resolve(output);
 const expected="5fabb46eaf6ed8771321787f8871051abde69b9b";
 const git=(...args)=>{
  const r=spawnSync("git",args,{cwd:root,encoding:"utf8",timeout:30000});
  if(r.error||r.status!==0)throw Error(r.error??r.stderr);
  return r.stdout.trim();
 };
 if(git("rev-parse","HEAD")!==expected)throw Error("checkout must match pinned baseline");
 if(git("status","--porcelain","--untracked-files=normal"))throw Error("checkout must be clean");
 if(existsSync(out))throw Error("output already exists");
 const plan=makePlan(blocks);
 const env=Object.fromEntries(Object.entries(process.env).filter(([k])=>!k.toUpperCase().startsWith("VICTORY_")));
 Object.assign(env,{VICTORY_LIGHT_REFRESH:"1",VICTORY_WIDE_REFRESH:"1",VICTORY_NEW_BATCH:"0",VICTORY_WIDE_THREADS:"3"});
 const args=["test","--locked","--release","-p","victory-gpu","--lib","write_watched_submission_throughput","--","--ignored","--nocapture"];
 mkdirSync(out,{recursive:true});
 writeFileSync(join(out,"metadata.json"),JSON.stringify({commit:expected,plan,args,cpu:cpus()[0]?.model,logicalCpus:cpus().length,ramBytes:totalmem(),osRelease:release(),node:process.version,baseOverrides:Object.fromEntries(Object.entries(env).filter(([k])=>k.startsWith("VICTORY_")))},null,2));
 for(let i=0;i<plan.length;i++){
  const x=plan[i],id=String(i).padStart(3,"0")+"-a"+x.ask+"-s"+x.sift;
  const r=spawnSync("cargo",args,{cwd:root,env:{...env,VICTORY_ASK_ONCE:String(x.ask),VICTORY_FLUSH_SIFT:String(x.sift)},encoding:"utf8",timeout:1200000,maxBuffer:32*1024*1024});
  writeFileSync(join(out,id+".stdout.log"),r.stdout??"");
  writeFileSync(join(out,id+".stderr.log"),r.stderr??"");
  let row={id,...x,status:r.status,error:r.error?.message??null};
  try{
   if(r.error||r.status!==0)throw Error(r.error??("exit "+r.status));
   row={...row,fixtures:parseBench(r.stdout??"")};
  }catch(e){row.error=String(e);appendFileSync(join(out,"runs.jsonl"),JSON.stringify(row)+"\n");throw e}
  appendFileSync(join(out,"runs.jsonl"),JSON.stringify(row)+"\n");
  console.log(id,JSON.stringify(row.fixtures));
 }
}
const a=process.argv.slice(2);
if(a.length===1&&a[0]==="--self-test")console.log(JSON.stringify(selfTest(),null,2));
else if((a.length===3||a.length===4)&&a[0]==="--run")runMatrix(a[1],a[2],a[3]===undefined?6:Number(a[3]));
else {console.error("usage: node run-refresh-matrix.mjs --self-test | --run CHECKOUT OUTPUT [BLOCKS]");process.exitCode=2;}
