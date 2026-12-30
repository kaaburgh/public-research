from joint import *
from pathlib import Path
import collections
def replay(r):
 n=r['n'];w=r['w']
 s=r['source'].split('b"',1)[1].split('"')[0]
 b=np.searchsorted(chars,list(s.encode()))
 l,rr,H=design(r['k'],w,n)
 U=np.zeros((24*w,10))
 np.add.at(U,l,B[b]);np.add.at(U,rr,H[b])
 p=(matrix(w)[v]@U).argmin(1)
 assert int((p==y[v]).sum())==r['correct']
 return p
groups=collections.defaultdict(list)
for r in map(json.loads,open('joint-final.jsonl')):
 if r['step']==1399:groups[r['seed'],r['w'],r['n']>300].append(r)
best={}
for group in groups.values():
 a,b,c=group
 assert a['size']==c['size'] and b['n']==c['n']
 p,q,z=map(replay,group)
 def info(p):
  m=np.bincount(y[v]*10+p,minlength=100)
  return [int((p==y[v]).sum()),int(m[79]),int(m[97]),int(m[89])]
 print(a['size'],a['seed'],info(p),info(q),info(z),int(((p!=y[v])&(z==y[v])).sum()),int(((p==y[v])&(z!=y[v])).sum()))
 if c['correct']>best.get(c['size'],0):
  best[c['size']]=c['correct']
  Path('dual%d.py'%c['size']).write_bytes(c['source'].encode())
