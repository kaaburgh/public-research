// SPDX-License-Identifier: MIT
// Standalone abstract correctness model; no external project code or game data.
function run() {
  let passed=0;
  const eq=(x,y,msg)=>{if(x!==y)throw Error(`${msg}: ${x} != ${y}`);passed++};
  // Models synchronized, explicitly known byte writes. Not an emulator or D3D12 implementation.
  const n=128, chunk=64;
  const zero=()=>new Uint8Array(n);
  function chunkUpload(cpu,gpu,last) {
    for(let i=0;i<n;i+=chunk) {
      let dirty=false;
      for(let j=i;j<i+chunk;j++)if(cpu[j]!==last[j])dirty=true;
      if(dirty){gpu.set(cpu.subarray(i,i+chunk),i);last.set(cpu.subarray(i,i+chunk),i)}
    }
  }
  function exactUpload(cpu,gpu,dirty) {
    for(const i of dirty)gpu[i]=cpu[i];
  }
  {
    const cpu=zero(),gpu=zero(),last=zero();
    gpu[1]=99;cpu[0]=42;
    chunkUpload(cpu,gpu,last);
    eq(gpu[1],0,"counterexample: whole chunk overwrites unseen GPU data");
  }
  {
    const cpu=zero(),gpu=zero(),last=zero();
    gpu[1]=99;cpu[64]=42;
    chunkUpload(cpu,gpu,last);
    eq(gpu[1],99,"different chunks preserved");
    eq(gpu[64],42,"different chunk uploaded");
  }
  {
    const cpu=zero(),gpu=zero(),last=zero();
    gpu[0]=99;cpu[0]=0;
    chunkUpload(cpu,gpu,last);
    eq(gpu[0],99,"counterexample: same-value CPU store invisible to comparison");
    exactUpload(cpu,gpu,[0]);eq(gpu[0],0,"explicit store event preserves ordered intent");
  }
  let seed=0x5eed1234;
  function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}
  for(let t=0;t<1000;t++){
    const cpu=zero(),gpu=zero(),ref=zero(),dirty=new Set();
    for(let j=0;j<20;j++){let i=rand()%n,v=(rand()>>>16)&255;gpu[i]=v;ref[i]=v}
    for(let j=0;j<20;j++){let i=rand()%n,v=(rand()>>>16)&255;cpu[i]=v;ref[i]=v;dirty.add(i)}
    exactUpload(cpu,gpu,dirty);
    for(let i=0;i<n;i++)if(gpu[i]!==ref[i])throw Error("random byte oracle mismatch");
    passed++;
  }
  // Resource identity is generation + offset, not just address. A stale copy must not land.
  function land(job, resource, completed) {
    if(completed<job.fence||job.generation!==resource.generation)return false;
    resource.data[job.offset]=job.value;return true;
  }
  const resource={generation:2,data:zero()};
  eq(land({fence:3,generation:1,offset:0,value:7},resource,3),false,"stale generation");
  eq(land({fence:4,generation:2,offset:0,value:8},resource,3),false,"unfinished fence");
  eq(resource.data[0],0,"no early publication");
  eq(land({fence:4,generation:2,offset:0,value:8},resource,4),true,"finished current generation");
  eq(resource.data[0],8,"correct publication");
  // Simplified slot lifetime across queues, completion is per fence timeline.
  const slot={last:{upload:5,graphics:12}};
  const reusable=(s,done)=>Object.entries(s.last).every(([q,v])=>(done[q]??0)>=v);
  eq(reusable(slot,{upload:5,graphics:11}),false,"upload completion alone insufficient");
  eq(reusable(slot,{upload:4,graphics:12}),false,"graphics completion alone insufficient");
  eq(reusable(slot,{upload:5,graphics:12}),true,"both consumers completed");
  return {checks:passed,randomizedCases:1000,expectedCounterexamples:2,seed:"0x5eed1234"};
}
console.log(JSON.stringify(run(), null, 2));
