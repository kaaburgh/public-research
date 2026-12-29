from allocate import *
from collections import defaultdict
def predict(source):
 # Execute exact program per image on a sample and compare with matrix replay.
 desc=source.split('.T[')[1].rsplit('],',1)[0]
 s=source.split('b"')[1].split('"')[0]
 w=4 if desc in (':4,:4',':4,[0,3,2,1,1,2]') else 3
 grid=np.arange(4*w*6).reshape(4,w,2,3)
 if desc==':4,[0,3,2,1,1,2]':grid=grid[:,[0,3,2,1,1,2]]
 elif desc==':4,:3,:,[0,1,2,2]':grid=grid[:,:,:,[0,1,2,2]]
 else:assert desc==':4,:'+str(w)
 idx=np.resize(grid.flatten(),len(s))
 a=matrix(4,w)[v][:,idx]
 p=(a@W(s).T).argmin(1)
 env={};z=compile(source,'model','exec')
 for j in range(0,len(v),113):
  env['X']=X[v[j]]*1.
  exec(z,env)
  assert env['p']==p[j]
 return p
if __name__=='__main__':
 pairs=defaultdict(list)
 for r in map(json.loads,open('confirmation.jsonl')):
  assert len(r['source'].encode())==r['size']
  p=predict(r['source'])
  assert (p==y[v]).sum()==r['correct']
  if r['step']==1399:pairs[r['size'],r['seed']].append(p)
 for key,(a,b) in sorted(pairs.items()):
  def info(p):
   c=np.bincount(y[v]*10+p,minlength=100)
   return [(p==y[v]).sum().item(),int(c[79]),int(c[97]),int(c[89])]
  print(*key,info(a),info(b),((a!=y[v])&(b==y[v])).sum(),((a==y[v])&(b!=y[v])).sum())
