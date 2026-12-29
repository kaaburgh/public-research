from search import *
import itertools,json
from residual import program
from pathlib import Path
from functools import lru_cache

@lru_cache(None)
def matrix(h,w):
 a=features(w,h*w*6).astype('f')
 a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-10)
 return a

def layouts(h,w,budget):
 d=h*w*6
 grid=np.arange(d).reshape(h,w,2,3)
 for axis,length in enumerate(grid.shape):
  for m in range(length,length+3):
   for r in itertools.product(range(length),repeat=m):
    if len(set(r))<length:continue
    ix=[slice(None)]*4;ix[axis]=list(r)
    desc=[':'+str(h),':'+str(w),':',':']
    desc[axis]='['+','.join(map(str,r))+']'
    yield ','.join(desc[:max(2,axis+1)]),grid[tuple(ix)].flatten()
 yield ':%d,:%d'%(h,w),np.arange(d)

def code(desc,s):
 if desc=='oracle':return 'ORACLE ONLY '+s
 if desc.endswith('.T#'):return program(4,3,len(s),s).replace('[:4,:3]','[:4,:3].T')
 return program(4,3,len(s),s).replace('[:4,:3]','['+desc+']')

def rank(h,w,budget,training):
 # Estimate reduction in quantization error of margins against closest rival.
 a=matrix(h,w);d=a.shape[1]
 ids=np.random.default_rng(411).choice(training,48000,False)
 x=a[ids[:32000]];Y=np.eye(10,dtype='f')[y[ids[:32000]]]
 u=np.linalg.solve(x.T@x+np.eye(d,dtype='f')*3,-x.T@Y)
 u*=.55/u.std()
 x=a[ids[32000:]];c=y[ids[32000:]]
 z=x@u;z[np.arange(len(c)),c]=np.inf
 r=z.argmin(1)
 # small teacher margins have highest leverage
 margin=z.min(1)-(x*u[:,c].T).sum(1)
 weights=np.exp(-abs(margin)/.35)
 weights*=1+2*(((c==7)&(r==9))|((c==9)&(r==7))|((c==8)&(r==9)))
 costs=[]
 for _ in range(10):
  costs.append((((u[:,c]-u[:,r]).T*x)**2*weights[:,None]).sum(0))
  u-=B[(2*u@B.T-(B*B).sum(1)).argmax(1)]
 costs=np.array(costs)
 options={}
 for desc,seq in layouts(h,w,budget):
  n=budget-len(code(desc,'@'*120))+120
  if n<100:n+=1
  idx=np.resize(seq,n)
  count=np.bincount(idx,minlength=d)
  loss=costs[count,np.arange(d)].sum()
  if desc.startswith(':') and '[' not in desc:key='base'
  else:key='axis'+str(desc.split('[')[0].count(','))
  if key not in options or loss<options[key][0]:
   options[key]=(float(loss),desc,idx)
 return options
def train(h,w,seed,entry,training,validation,steps=1400):
 score,desc,index=entry;n=len(index)
 start=time.time()
 d=h*w*6
 a=matrix(h,w)

 rng=np.random.default_rng(seed)
 ids=rng.choice(training,32000,False)
 x=a[ids];Y=np.eye(10,dtype='f')[y[ids]]
 u=np.linalg.solve(x.T@x+np.eye(d,dtype='f')*3,-x.T@Y)
 u*=.55/u.std()
 b=np.zeros(n,int)

 for j,k in enumerate(index):
  b[j]=(2*u[k]@B.T-(B*B).sum(1)).argmax()
  u[k]-=B[b[j]]
 for i in range(steps):
  if i%100==0:
   ids=rng.choice(training,4096,False);x=a[ids];Y=np.eye(10,dtype='f')[y[ids]]
   xx=x*x
  T=.12 if i<700 else .08
  U=np.zeros((d,10),'f');np.add.at(U,index,B[b])
  z=-x@U/T
  p=np.exp(z-z.max(1,keepdims=True));p/=p.sum(1,keepdims=True)
  grad=x.T@(Y-p)*T
  C=(.55+rng.random()*.55)*(xx.T@(p*(1-p)))[index]
  G=grad[index]-2*C*B[b]
  cost=G@B.T+C@(B*B).T
  cost-=cost[np.arange(n),b,None]
  j=cost.min(1).argsort()[:(3 if i<300 else 1)]
  b[j]=cost[j].argmin(1)
  if i in (599,1399):
   s=bytes(chars[b].tolist()).decode()
   U.fill(0);np.add.at(U,index,B[b])

   pred=(a[validation]@U).argmin(1)
   print(json.dumps(dict(seed=seed,desc=desc,step=i,score=score,correct=int((pred==y[validation]).sum()),size=len(code(desc,s)),elapsed=round(time.time()-start,2),source=code(desc,s))),flush=True)
if __name__=='__main__':
 seed,h,w,budget=map(int,sys.argv[1:5])
 perm=np.random.default_rng(301272).permutation(t)
 training,validation=perm[24000:],perm[:24000]
 if 'full' in sys.argv:training,validation=t,v
 opts=rank(h,w,budget,training)
 for key in sys.argv[5].split(','):
  train(h,w,seed,opts[key],training,validation)
