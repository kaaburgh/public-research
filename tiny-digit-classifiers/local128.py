"""Run one bounded coordinate-search block; persist JSON checkpoint after each coordinate."""
import argparse, gzip, json, time, hashlib
from pathlib import Path
import numpy as np
from numba import njit, prange

@njit(parallel=True)
def losses(base, f, y, table):
    out=np.zeros(len(table))
    for k in prange(len(table)):
        for i in range(len(y)):
            true=base[i,y[i]]+f[i]*table[k,y[i]]
            other=1e300
            for c in range(10):
                if c!=y[i]:
                    other=min(other,base[i,c]+f[i]*table[k,c])
            out[k]+=max(0.,true-other+0.05)
    return out

def save(path,s):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(s,indent=2))
    tmp.replace(path)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--data',type=Path,required=True)
    p.add_argument('--state',type=Path,required=True)
    p.add_argument('--cache',type=Path,required=True)
    p.add_argument('--seconds',type=float,default=15)
    p.add_argument('--seed-weights',required=True)
    a=p.parse_args()
    start=time.monotonic()
    a.cache.mkdir(parents=True,exist_ok=True)
    y=np.frombuffer(gzip.decompress((a.data/'emnist-digits-train-labels-idx1-ubyte.gz').read_bytes()),np.uint8,offset=8)
    assert len(y)==240000 and np.all(np.bincount(y)==24000)
    rng=np.random.default_rng(20261228)
    val=np.concatenate([rng.permutation(np.flatnonzero(y==c))[:2400] for c in range(10)])
    train=np.setdiff1d(np.arange(len(y)),val)
    alphabet=np.array([i for i in range(32,127) if i not in (34,92)],dtype=np.int64)
    table=(alphabet[:,None]**np.arange(11,21,dtype=np.int64)[None,:]).astype(np.float64)/2**63
    # Prepare independent, atomically written feature shards.
    missing=[i for i in range(0,len(y),10000) if not (a.cache/f'{i}.npy').exists()]
    if missing:
        raw=gzip.decompress((a.data/'emnist-digits-train-images-idx3-ubyte.gz').read_bytes())
        x=np.frombuffer(raw,np.uint8,offset=16).reshape(-1,28,28)
        for i in missing:
            f=np.array([np.fft.irfftn(X*np.gradient(np.gradient(X))).T[:,:3].flat[:128] for X in x[i:i+10000].transpose(0,2,1).astype(np.float64)])
            f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-100)
            tmp=a.cache/f'{i}.tmp'
            with tmp.open('wb') as h: np.save(h,f)
            tmp.replace(a.cache/f'{i}.npy')
            print('feature shard',i,hashlib.sha256((a.cache/f'{i}.npy').read_bytes()).hexdigest(),flush=True)
            if time.monotonic()-start>=a.seconds: return
        return
    f=np.concatenate([np.load(a.cache/f'{i}.npy') for i in range(0,len(y),10000)])
    def encode(w): return np.searchsorted(alphabet,np.frombuffer(w.encode('ascii'),np.uint8))
    def decode(w): return bytes(alphabet[w].tolist()).decode('ascii')
    def acc(w): return float(np.mean(np.argmin(f[val]@table[w],axis=1)==y[val]))
    if a.state.exists():
        s=json.loads(a.state.read_text())
        rng.bit_generator.state=s['rng']
    else:
        w=encode(a.seed_weights)
        assert len(w)==128 and decode(w)==a.seed_weights
        s=dict(weights=decode(w),best=decode(w),best_accuracy=acc(w),sweep=0,pos=0,history=[],rng=rng.bit_generator.state)
    w=encode(s['weights'])
    while time.monotonic()-start<a.seconds:
        if s['pos']==0:
            s['order']=rng.permutation(128).tolist()
            s['sample_seed']=int(rng.integers(2**32))
        n=[24000,48000,96000,216000][min(s['sweep'],3)]
        ids=np.random.default_rng(s['sample_seed']).choice(train,n,replace=False)
        z=f[ids]; b=y[ids]
        j=s['order'][s['pos']]
        base=z@table[w]-z[:,j,None]*table[w[j]]
        w[j]=np.argmin(losses(base,z[:,j],b,table))
        s['pos']+=1
        if s['pos']==128:
            v=acc(w)
            s['history'].append(dict(sweep=s['sweep'],validation=v))
            if v>s['best_accuracy']: s.update(best=decode(w),best_accuracy=v)
            s['sweep']+=1; s['pos']=0
        s.update(weights=decode(w),rng=rng.bit_generator.state)
        save(a.state,s)
        print('coordinate',j,'sweep',s['sweep'],'position',s['pos'],'best',s['best_accuracy'],flush=True)

if __name__=='__main__': main()
