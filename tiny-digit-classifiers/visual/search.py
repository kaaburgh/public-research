from inspect_digits import *
import sys
chars=np.array([i for i in range(32,127) if i not in (34,92)])
B=W(bytes(chars.tolist()).decode()).T.astype('f')
B-=B.mean(1,keepdims=True)
def source(k,w,s):
 if k>=10:
  from residual import program
  return program(k-10,w,len(s),s)
 expr=['abs(d(X))','array(d(X))**2','X*d(X)','d(X)','X*d(d(X))','abs(X*d(d(X)))','d(X)*d(d(X))','abs(d(d(X)))'][k]
 return 'from numpy import*\nd=gradient\np=argmin([*b"'+s+'"]**c_[11:21]@fft.irfftn('+expr+').T[:,:'+str(w)+'].flat[:'+str(len(s))+'])'
def learn(k,w,n,seed):
 start=time.time()
 if k>=10:
  h=k-10
  a=np.tile(features(w,h*w*6).astype('f'),(1,(n-1)//(h*w*6)+1))[:,:n].copy()
 elif k>=5:a=np.concatenate([np.load('v%d-%d.npy'%(k,i))[:,:,:w].reshape(10000,-1)[:,:n] for i in range(0,len(y),10000)])
 else:a=features(w,n).astype('f') if k==4 else np.load('e%d.npy'%k,mmap_mode='r')[:,:,:w].reshape(len(y),-1)[:,:n].copy()
 assert a.shape[1]==n
 a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-10)
 rng=np.random.default_rng(seed)
 # greedy block update via local quadratic approximation of cross entropy
 ids=rng.choice(t,16000,False)
 x=a[ids];Y=np.eye(10,dtype='f')[y[ids]]
 u=np.linalg.solve(x.T@x+np.eye(n,dtype='f')*3,-x.T@Y)
 u*=.42/u.std()
 def select(h):return (2*h@B.T-(B*B).sum(1)).argmax(1)
 b=select(u)
 for i in range(600):
  if i%100==0:
   ids=rng.choice(t,8192,False);x=a[ids];Y=np.eye(10,dtype='f')[y[ids]]
   xx=x*x
  T=.14 if i<300 else .085
  z=-x@B[b]/T
  p=np.exp(z-z.max(1,keepdims=True));p/=p.sum(1,keepdims=True)
  grad=x.T@(Y-p)*T
  curv=xx.T@(p*(1-p))
  D=B[None,:,:]-B[b,None,:]
  cost=(D*(grad[:,None,:]+(.5+rng.random()*.7)*curv[:,None,:]*D)).sum(2)
  j=cost.min(1).argsort()[:(4 if i<200 else 1)]
  b[j]=cost[j].argmin(1)
  if i in (199,599,1199):
   s=bytes(chars[b].tolist()).decode()
   print(k,w,n,seed,i,len(source(k,w,s)),(np.argmin(a[t]@B[b],1)==y[t]).sum(),(np.argmin(a[v]@B[b],1)==y[v]).sum(),round(time.time()-start,2),s,flush=True)
if __name__=='__main__':learn(*map(int,sys.argv[1:]))
