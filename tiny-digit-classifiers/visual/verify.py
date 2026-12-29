from search import *
from pathlib import Path
import json
def records():
 for line in Path('runs.txt').read_text().splitlines():
  *fields,seconds,s=line.split(' ',9)
  k,w,n,seed,i,size,tr,va=map(int,fields)
  code=source(k,w,s)
  assert len(code.encode())==size and n==len(s)
  yield size,va,code
def verify(code):
 z=compile(code,'model','exec')
 env={}
 for j in v:
  env['X']=X[j].astype(float)
  exec(z,env)
  yield int(env['p'])
if __name__=='__main__':
 best={}
 for size,count,code in records():
  if count>best.get(size,(0,''))[0]:best[size]=count,code
 high=0
 for size,(count,code) in sorted(best.items()):
  if count<=high:continue
  high=count
  start=time.time()
  p=np.array(list(verify(code)))
  print(size,count,(p==y[v]).sum(),round(time.time()-start,2),flush=True)
  Path('m%d.py'%size).write_bytes(code.encode())
  np.save('p%d'%size,p)
