// SPDX-License-Identifier: MIT
// Independent, sequential abstract model; not production allocator code.
function selfTest(){
 const check=(v,m)=>{if(!v)throw Error(m)};
 let checks=0;const eq=(a,b,m)=>{check(a===b,m);checks++};
 // A binding carries a generation and one physical backing. A recording
 // pin bridges the period before a fence has been assigned at submission.
 class Table {
  constructor(){this.live=new Map;this.retired=[];this.free=new Set;this.gens=new Map;this.last={upload:0,direct:0,download:0};this.completed={...this.last};}
  map(addr,phys){if(this.live.has(addr)||[...this.live.values(),...this.retired].some(r=>r.phys===phys))throw Error("backing busy");let gen=(this.gens.get(addr)??0)+1;this.gens.set(addr,gen);this.free.delete(phys);this.live.set(addr,{addr,gen,phys,pins:0,uses:{},retired:false});return {addr,gen};}
  resolve(h){let r=this.live.get(h.addr);if(!r||r.gen!==h.gen)throw Error("stale handle");return r}
  pin(h){let r=this.resolve(h);r.pins++;return {r,active:true}}
  drop(t){if(!t.active)throw Error("inactive pin");t.active=false;t.r.pins--;}
  submit(t,q,n){if(!t.active||!Object.hasOwn(this.last,q)||!Number.isSafeInteger(n)||n<=this.last[q])throw Error("invalid submit");this.last[q]=n;t.r.uses[q]=n;this.drop(t);}
  unmap(h){let r=this.resolve(h);this.live.delete(h.addr);r.retired=true;this.retired.push(r);}
  complete(q,n){if(!Object.hasOwn(this.last,q)||!Number.isSafeInteger(n)||n<this.completed[q]||n>this.last[q])throw Error("invalid completion");this.completed[q]=n}
  collect(){const keep=[];for(const r of this.retired){if(r.pins===0&&Object.entries(r.uses).every(([q,n])=>this.completed[q]>=n))this.free.add(r.phys);else keep.push(r)}this.retired=keep}
 }
 const reject=(f,m)=>{let hit=false;try{f()}catch{hit=true}eq(hit,true,m)};
 // Generate all queue-completion orderings that preserve the independent
 // queue timelines. No cross-queue dependencies assumed, so conservative.
 function schedules(left,path=[],out=[]){if(left.every(x=>x===0)){out.push(path);return out}for(let i=0;i<left.length;i++)if(left[i]){let l=left.slice();l[i]--;schedules(l,[...path,i],out)}return out}
 const qs=["upload","direct","download"];const all=schedules([2,2,2]);
 let unsafeScalar=0,unsafeLast=0,unsafeNoPins=0;
 for(const schedule of all){
  const t=new Table;let h=t.map(0,7);let tokens=[t.pin(h),t.pin(h),t.pin(h)];
  // Record then unmap before assigning any fences. Replacement uses
  // separate physical backing; old command recordings remain valid.
  t.unmap(h);let newH=t.map(0,8);
  reject(()=>t.resolve(h),"old generation");eq(t.resolve(newH).phys,8,"new mapping");
  t.collect();eq(t.free.has(7),false,"recording pins");unsafeNoPins++;
  reject(()=>t.map(1,7),"no premature reuse");
  for(let i=0;i<3;i++){t.submit(tokens[i],qs[i],1);const x=t.pin(newH);t.submit(x,qs[i],2)}
  t.collect();eq(t.free.has(7),false,"in flight");
  let c=[0,0,0];for(let i of schedule){
   c[i]++;t.complete(qs[i],c[i]);t.collect();
   const ready=c.every(x=>x>=1);eq(t.free.has(7),ready,"all queues complete");
   if(!ready&&Math.max(...c)>=1)unsafeScalar++;
   if(!ready&&c[2]>=1)unsafeLast++;
  }
  eq(t.retired.length,0,"old record reclaimed");t.unmap(newH);t.collect();eq(t.free.has(8),true,"new record reclaimed");
  const reused=t.map(0,7);eq(reused.gen,3,"no generation ABA");
  reject(()=>t.resolve(h),"old handle rejected after physical reuse");reject(()=>t.resolve(newH),"second generation stale");
 }
 // Cancellation of a recording does not create a fence obligation.
 const t=new Table;let h=t.map(9,99);let a=t.pin(h),b=t.pin(h);
 t.unmap(h);t.drop(a);t.collect();eq(t.free.has(99),false,"remaining pin");
 reject(()=>t.drop(a),"double drop");t.drop(b);t.collect();eq(t.free.has(99),true,"cancelled pins retired");
 const x=t.map(9,99),p=t.pin(x);t.submit(p,"upload",3);
 reject(()=>t.submit(p,"direct",1),"double submit");reject(()=>t.complete("upload",4),"unsubmitted fence");
 t.complete("upload",3);reject(()=>t.complete("upload",2),"nonmonotonic completion");
 t.unmap(x);t.collect();eq(t.free.has(99),true,"valid retirement");
 return {checks,schedules:all.length,unsafeScalarCompletionStates:unsafeScalar,unsafeLastQueueCompletionStates:unsafeLast,unsafeIgnoringRecordingPins:unsafeNoPins};
}
console.log(JSON.stringify(selfTest(),null,2));
