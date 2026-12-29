from allocate import *
def free(h,w,n,training):
 a=matrix(h,w);d=h*w*6
 ids=np.random.default_rng(411).choice(training,48000,False)
 x=a[ids[:32000]];Y=np.eye(10,dtype='f')[y[ids[:32000]]]
 u=np.linalg.solve(x.T@x+np.eye(d,dtype='f')*3,-x.T@Y)
 u*=.55/u.std()
 x=a[ids[32000:]];c=y[ids[32000:]]
 z=x@u;z[np.arange(len(c)),c]=np.inf
 r=z.argmin(1)
 weight=np.exp(-abs(z.min(1)-(x*u[:,c].T).sum(1))/.35)
 weight*=1+2*(((c==7)&(r==9))|((c==9)&(r==7))|((c==8)&(r==9)))
 costs=[]
 for _ in range(5):
  costs.append((((u[:,c]-u[:,r]).T*x)**2*weight[:,None]).sum(0))
  u-=B[(2*u@B.T-(B*B).sum(1)).argmax(1)]
 costs=np.array(costs)
 count=np.ones(d,int)
 for _ in range(n-d):
  gain=(costs[count,np.arange(d)]-costs[np.minimum(4,count+1),np.arange(d)])
  gain[count>=4]=-np.inf
  count[gain.argmax()]+=1
 idx=np.concatenate([np.flatnonzero(count>i) for i in range(4)])
 return float(costs[count,np.arange(d)].sum()),'oracle',idx

if __name__=='__main__':
 seed=int(sys.argv[1])
 perm=np.random.default_rng(301272).permutation(t)
 training,validation=perm[24000:],perm[:24000]
 grid=np.arange(72).reshape(4,3,2,3)
 for e in [free(4,3,127,training),(0,':4,:3].T#',np.resize(grid.T.flatten(),125)),(0,':4,:3][::-1',np.resize(grid[::-1].flatten(),121))]:
  train(4,3,seed,e,training,validation)
