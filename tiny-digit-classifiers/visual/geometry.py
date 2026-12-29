from inspect_digits import *
from verify import records
a=features(3,128)
p=(a@W(power).T).argmin(1)
ids=t[y[t]==7]
# synthetic horizontal crossbar and equal-length vertical control
x=X[ids].astype(float)
for axis in [0,1]:
 z=x.copy()
 if axis==0:z[:,14:16,8:20]=255
 else:z[:,9:21,13:15]=255
 q=np.concatenate([spec(b)[:,:,:3].reshape(len(b),-1)[:,:128] for b in np.array_split(z,120)])
 pred=(q@W(power).T).argmin(1)
 print('7 -> 9, original and modified',axis,(p[ids]==9).sum(),(pred==9).sum(),(pred==7).sum())
for size in [154,227,340,484,550,700]:
 choices=[r for r in records() if r[0]==size]
 if not choices:continue
 _,correct,code=max(choices)
 s=code.split('b"')[1].split('"')[0]
 if 'resize' not in code:continue
 h,w=map(int,code.split('.T[:')[1].split(']')[0].split(',:'))
 u=features(w,h*w*6)[v]
 A=np.zeros((10,u.shape[1]))
 for i,col in enumerate(W(s).T):A[:,i%u.shape[1]]+=col
 b=(u@A.T).argmin(1)
 print(size,correct,(b==y[v]).sum(),'gains losses',((b==y[v])&(p[v]!=y[v])).sum(),((b!=y[v])&(p[v]==y[v])).sum())
 for i,j in [(7,9),(9,7),(8,9),(4,9),(3,5)]:
  print(i,j,*[np.sum((y[v]==i)&(r==j)) for r in [p[v],b]])
