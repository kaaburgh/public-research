import numpy as np,gzip,glob,time
def read(k,b):
 return np.frombuffer(gzip.open(glob.glob('emnist-digits-train-'+k+'*.gz')[0]).read(),np.uint8)[b:]
X=read('images',16).reshape(-1,28,28).transpose(0,2,1)
y=read('labels',8)
def spec(x):
 g=np.gradient(x,axis=(1,2))
 h=np.gradient(np.array(g),axis=(0,2,3))
 return np.fft.irfftn(np.array(h)*x,axes=(0,1,3,4)).transpose(2,4,3,1,0).reshape(len(x),54,28,6)
rng=np.random.default_rng(20261228)
v=np.concatenate([rng.permutation(np.flatnonzero(y==c))[:2400] for c in range(10)])
t=np.setdiff1d(np.arange(len(y)),v)
def shard(i):
 a=np.concatenate([spec(X[j:j+100]*1.)[:,:12,:8].copy() for j in range(i,i+10000,100)])
 np.save(str(i),a)
if __name__=='__main__':
 import multiprocessing as mp
 with mp.Pool(5) as pool:pool.map(shard,range(0,len(y),10000))
