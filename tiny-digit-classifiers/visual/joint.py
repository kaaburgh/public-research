from search import *
from functools import lru_cache
import json
def source2(k,w,s):
 n=len(s)
 b='[*b"'+s+'"]'
 pre='from numpy import*\nd=gradient\n'
 z=b+'**c_[11:21]'
 if k=='double':
  z=b[:-1]+'*2]**c_[11:21]';n*=2
 elif k.startswith('roll'):
  pre+='u='+z+'\n';z='(u+roll(u,'+k[4:]+',1)/2)'
 elif k=='dual':
  pre+='u='+b+'\n';z='(u**c_[11:21]+roll(u,1)**c_[21:31]/2)'
 elif k=='flip':
  pre+='u='+z+'\n';z='(u+u[::-1,::-1]/2)'
 return pre+'p=argmin('+z+'@resize(fft.irfftn(X*d(d(X))).T[:4,:'+str(w)+'],'+str(n)+'))'
def length(k,w,budget):
 return next(n for n in range(budget-98,0,-1) if len(source2(k,w,'@'*n))<=budget)
@lru_cache(None)
def matrix(w):
 a=features(w,24*w).astype('f')
 a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-10)
 return a
def design(k,w,n):
 i=np.arange(n);d=w*24
 if k=='double':return i%d,(i+n)%d,B
 if k.startswith('roll'):return i%d,((i+int(k[4:]))%n)%d,B/2
 if k=='flip':return i%d,i[::-1]%d,B[:,::-1]/2
 if k=='dual':
  c=(chars[:,None]**np.arange(21,31)/2.**64).astype('f')
  return i%d,((i+1)%n)%d,c-c.mean(1,keepdims=True)
 return i%d,(i+1)%d,B*0
def fit(k,w,budget,seed,train,val,n=None):
 a=matrix(w);start=time.time()
 if n is None:n=length(k,w,budget)
 l,r,H=design(k,w,n)
 rng=np.random.default_rng(seed)
 ids=rng.choice(train,32000,False)
 x=a[ids];Y=np.eye(10,dtype='f')[y[ids]]
 u=np.linalg.solve(x.T@x+np.eye(x.shape[1],dtype='f')*3,-x.T@Y)
 u*=.55/u.std()
 b=np.zeros(n,int)
 for j,(f,g) in enumerate(zip(l,r)):
  b[j]=(2*u[f]@B.T+2*u[g]@H.T-(B*B+H*H).sum(1)).argmax()
  u[f]-=B[b[j]];u[g]-=H[b[j]]
 def fold():
  U=np.zeros_like(u);np.add.at(U,l,B[b]);np.add.at(U,r,H[b])
  return U
 for i in range(1400):
  if i%100==0:
   ids=rng.choice(train,4096,False);x=a[ids];Y=np.eye(10,dtype='f')[y[ids]]
   xx=x*x
   # Only distinct pair products needed for off-diagonal feature terms
   pairs,inv=np.unique(l*x.shape[1]+r,return_inverse=True)
   cross=x[:,pairs//x.shape[1]]*x[:,pairs%x.shape[1]]
  T=.12 if i<700 else .08
  U=fold();z=-x@U/T
  p=np.exp(z-z.max(1,keepdims=True));p/=p.sum(1,keepdims=True)
  grad=x.T@(Y-p)*T
  var=p*(1-p)*(.55+rng.random()*.55)
  C=xx.T@var;D=(cross.T@var)[inv]
  F,G=B[b],H[b]
  cost=(grad[l]-2*(C[l]*F+D*G))@B.T+(grad[r]-2*(C[r]*G+D*F))@H.T
  cost+=C[l]@(B*B).T+C[r]@(H*H).T+2*D@(B*H).T
  cost-=cost[np.arange(n),b,None]
  j=cost.min(1).argsort()[:(3 if i<300 else 1)]
  b[j]=cost[j].argmin(1)
  if i in (599,1399):
   s=bytes(chars[b].tolist()).decode();code=source2(k,w,s)
   print(json.dumps(dict(k=k,w=w,n=n,seed=seed,step=i,size=len(code),correct=int(((a[val]@fold()).argmin(1)==y[val]).sum()),seconds=round(time.time()-start,2),source=code)),flush=True)
if __name__=='__main__':
 seed,w,budget=map(int,sys.argv[1:4])
 perm=np.random.default_rng(20261231).permutation(t)
 train,val=(t,v) if sys.argv[4]=='full' else (perm[24000:],perm[:24000])
 for k in sys.argv[5:]:
  if k.startswith('match'):fit('base',w,budget,seed,train,val,length(k[5:],w,budget))
  else:fit(k,w,budget,seed,train,val)
