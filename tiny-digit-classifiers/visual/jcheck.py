from joint import *
from pathlib import Path
import re
def test(row,ids):
 k,w,n,code=[row[i] for i in ('k','w','n','source')]
 assert len(code.encode())==row['size']
 s=code.split('b"',1)[1].split('"')[0]
 assert len(s)==n
 l,r,H=design(k,w,n)
 b=np.searchsorted(chars,list(s.encode()))
 U=np.zeros((24*w,10))
 np.add.at(U,l,B[b]);np.add.at(U,r,H[b])
 p=(matrix(w)[ids]@U).argmin(1)
 assert int((p==y[ids]).sum())==row['correct']
 env={};z=compile(code,'joint','exec')
 for j in range(0,len(ids),397):
  env['X']=X[ids[j]].astype(float)
  exec(z,env)
  assert env['p']==p[j],(k,n,j)
if __name__=='__main__':
 for name,ids in [('screen',np.random.default_rng(20261231).permutation(t)[:24000]),('final',v)]:
  rows=list(map(json.loads,open('joint-'+name+'.jsonl')))
  for row in rows:test(row,ids)
  print(name,len(rows),'ok',flush=True)
