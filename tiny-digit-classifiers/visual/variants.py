from data import *
def shard(i):
 a=[[],[],[]]
 for j in range(i,i+10000,150):
  x=X[j:min(j+150,i+10000)]*1.
  g=np.array(np.gradient(x,axis=(1,2)))
  h=np.array(np.gradient(g,axis=(0,2,3)))
  for l,q in zip(a,[abs(x*h),g*h,abs(h)]):
   l.append(np.fft.irfftn(q,axes=(0,1,3,4)).transpose(2,4,3,1,0)[:,:8,:5].copy())
 for k,l in enumerate(a):np.save('v%d-%d'%(k+5,i),np.concatenate(l).astype('f'))
if __name__=='__main__':
 import multiprocessing as mp
 with mp.Pool(4) as pool:pool.map(shard,range(0,len(y),10000))
