from search import *
def train(h,w,n,seed):
 start=time.time()
 d=h*w*6
 a=features(w,d).astype('f')
 a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-10)
 rng=np.random.default_rng(seed)
 ids=rng.choice(t,32000,False)
 x=a[ids];Y=np.eye(10,dtype='f')[y[ids]]
 u=np.linalg.solve(x.T@x+np.eye(d,dtype='f')*3,-x.T@Y)
 u*=.55/u.std()
 b=np.zeros(n,int)
 for j in range(0,n,d):
  q=u[:min(d,n-j)]
  r=(2*q@B.T-(B*B).sum(1)).argmax(1)
  b[j:j+d]=r
  q-=B[r]
 index=np.arange(n)%d
 for i in range(1400):
  if i%100==0:
   ids=rng.choice(t,4096,False);x=a[ids];Y=np.eye(10,dtype='f')[y[ids]]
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
   print(10+h,w,n,seed,i,len(source(10+h,w,s)),(np.argmin(a[t]@U,1)==y[t]).sum(),(np.argmin(a[v]@U,1)==y[v]).sum(),round(time.time()-start,2),s,flush=True)
if __name__=='__main__':train(*map(int,sys.argv[1:]))
