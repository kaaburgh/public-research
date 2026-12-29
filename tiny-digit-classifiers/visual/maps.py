from inspect_digits import *
from sklearn.cluster import KMeans
rows=[]
for c in range(10):
 a=X[t[y[t]==c][:3000]].reshape(-1,784)*1.
 k=KMeans(8,random_state=42,n_init=2).fit(a)
 rows.append(k.cluster_centers_.reshape(-1,28,28))
grid(rows,'styles')
def show(x):return 127+127*x/max(abs(x).max(),1e-10)
rows=[]
for c in [7,9,8,4]:
 x=X[t[y[t]==c][0]]*1.
 g=np.gradient(x);h=np.array(np.gradient(g));q=x*h
 rows.append([x,*map(show,g),*map(show,h[:,0]),*map(show,h[:,1]),*map(show,q.reshape(-1,28,28))])
 rows.append([show(z[:,:28]) for z in np.fft.irfftn(q).reshape(-1,28,54)]+[show(z) for z in (spec((x+np.eye(784).reshape(-1,28,28)))[:,:,:3].reshape(784,-1)-spec(x[None])[:,:,:3].reshape(1,-1))[:,[0,1,6,9,18,21,36,56,127]].T.reshape(-1,28,28)])
grid(rows,'maps')
ws=[W(orig),W(power),np.sin(1.75*np.c_[11:21]*list(sine.encode())+1),-np.load('lr100.npy')]
rows=[]
for w in ws:
 w=w-w.mean(0)
 print(np.round(np.linalg.svd(w,compute_uv=False)/np.linalg.norm(w),2))
 rows.extend([np.pad(show(np.vstack([w,w[7]-w[9],w[8]-w[9],w[3]-w[5]])),((0,2),(0,128-w.shape[1])))])
Image.fromarray(np.vstack(rows).astype('uint8')).resize((768,360),0).save('weights.png')
