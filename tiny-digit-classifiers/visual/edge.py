from data import *
def edge(x,k):
 g=np.array(np.gradient(x,axis=(1,2)))
 z=[abs(g),g*g,x*g,g][k]
 return np.fft.irfftn(z,axes=(0,2,3)).transpose(1,3,2,0)[:,:17,:8].copy()
def shard(k):
 a=np.concatenate([edge(X[i:i+500]*1.,k) for i in range(0,len(X),500)])
 np.save('e'+str(k),a.astype('f'))
if __name__=='__main__':
 import multiprocessing as mp
 with mp.Pool(3) as pool:pool.map(shard,range(4))
