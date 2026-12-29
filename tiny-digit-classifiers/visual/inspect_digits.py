from data import *
from frozen import *
from PIL import Image
def features(w,n):
 return np.concatenate([np.load(str(i)+'.npy',mmap_mode='r')[:,:,:w].reshape(10000,-1)[:,:n].copy() for i in range(0,len(y),10000)])
def W(s):return np.array(list(s.encode()))**np.c_[11:21]/2.**63
def grid(rows,name):
 a=np.vstack([np.hstack(row) for row in rows])
 Image.fromarray(a.astype('uint8')).save(name+'.png')
if __name__=='__main__':
 a=features(3,128)
 for b in [orig,power,sine]:
  z=a[v,:len(b)]
  for w in ([W(b)] if b!=sine else [np.sin(1.75*np.c_[j:j+10]*list(b.encode())+1) for j in [0,1,11]]):
   print((np.argmin(z@w.T,1)==y[v]).sum(),(np.argmax(z@w.T,1)==y[v]).sum())
 s=a[t]@W(power).T/np.linalg.norm(a[t],axis=1)[:,None]
 p=s.argmin(1);m=np.diff(np.sort(s)[:,:2]).ravel()
 rows=[]
 for c in range(10):
  ok=np.where((y[t]==c)&(p==c))[0];bad=np.where((y[t]==c)&(p!=c))[0]
  pair=np.bincount(p[bad]).argmax();u=bad[p[bad]==pair]
  print(c,pair,len(u))
  rows.append([*X[t[np.r_[ok[:4],bad[:4],bad[m[bad].argsort()[-5:]],ok[m[ok].argsort()[:4]],u[:5]]]],X[t[u]].mean(0)])
 grid(rows,'errors')
