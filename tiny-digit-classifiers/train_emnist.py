"""Discrete weight-only training; test split is evaluated only after selection."""
import gzip, json, re, urllib.request, struct
from pathlib import Path
import numpy as np
from evaluate import HERE, load_test_split, evaluate, sha256
from numba import njit, prange

def load_train():
    arrays=[]
    for kind, magic, shape in [('images',2051,(240000,28,28)),('labels',2049,(240000,))]:
        name=f'emnist-digits-train-{kind}-idx{3 if kind=="images" else 1}-ubyte.gz'
        path=HERE/'data'/name
        path.parent.mkdir(exist_ok=True)
        if not path.exists():
            urllib.request.urlretrieve('https://huggingface.co/datasets/Royc30ne/emnist-digits/resolve/main/'+name,path)
        raw=gzip.decompress(path.read_bytes())
        header=struct.unpack('>'+str(len(shape)+1)+'I',raw[:4*(len(shape)+1)])
        assert header==(magic,*shape)
        arrays.append(np.frombuffer(raw,np.uint8,offset=4*(len(shape)+1)).reshape(shape))
        print(name,sha256(path.read_bytes()),flush=True)
    x,y=arrays
    assert np.all(np.bincount(y,minlength=10)==24000)
    return x.transpose(0,2,1),y

def features(images):
    out=np.empty((len(images),57))
    for i,img in enumerate(images):
        X=np.ascontiguousarray(img,dtype=np.float64)
        out[i]=np.fft.irfftn(X*np.gradient(np.gradient(X))).T[:,:3].flat[:57]
    return out

@njit(parallel=True)
def candidate_loss(base, f, y, weights):
    losses=np.zeros(len(weights))
    for k in prange(len(weights)):
        loss=0.
        for i in range(len(y)):
            true=base[i,y[i]]+f[i]*weights[k,y[i]]
            other=1e300
            for c in range(10):
                if c!=y[i]:
                    other=min(other,base[i,c]+f[i]*weights[k,c])
            # Smooth-ish margin objective, with normalized feature vectors.
            z=true-other
            loss+=max(0.,z+0.05)
        losses[k]=loss
    return losses

def main():
    source=(HERE/'classifier154.py').read_bytes()
    original=re.search(rb'b"([^"]+)"',source).group(1)
    alphabet=np.array([i for i in range(32,127) if i not in (34,92)],dtype=np.int64)
    table=(alphabet[:,None]**np.arange(11,21,dtype=np.int64)[None,:]).astype(np.float64)/2**63
    initial=np.array([np.where(alphabet==b)[0][0] for b in original])
    x,y=load_train()
    rng=np.random.default_rng(20261228)
    train=[]; val=[]
    for c in range(10):
        ids=rng.permutation(np.flatnonzero(y==c))
        val.extend(ids[:2400]); train.extend(ids[2400:])
    train=np.array(train); val=np.array(val)
    f=features(x)
    # Positive per-image scaling leaves argmin unchanged.
    f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-100)
    def acc(ids,s):
        return float(np.mean(np.argmin(f[ids]@table[s],axis=1)==y[ids]))
    best=initial.copy(); bestval=acc(val,best)
    history=[dict(stage='original',validation=bestval)]
    print(history[-1],flush=True)
    # Iterated local search with bounded budget and validation plateau.
    stale=0
    for restart in range(80):
        before=bestval
        s=initial.copy() if restart==0 else best.copy()
        if restart:
            j=rng.choice(57,[1,2,4,8,12][restart%5],replace=False); s[j]=rng.integers(len(alphabet),size=len(j))
        for sweep,n in enumerate([12000,24000,48000,96000,216000,216000,216000,216000] if restart==0 else [48000,96000,216000,216000,216000]):
            ids=rng.choice(train,n,replace=False)
            a=f[ids]; b=y[ids]; scores=a@table[s]
            for j in rng.permutation(57):
                base=scores-a[:,j,None]*table[s[j]]
                loss=candidate_loss(base,a[:,j],b,table)
                s[j]=np.argmin(loss)
                scores=base+a[:,j,None]*table[s[j]]
            v=acc(val,s)
            history.append(dict(restart=restart,sweep=sweep,training_subset=n,validation=v))
            print(history[-1],flush=True)
            if v>bestval:
                bestval=v; best=s.copy()
        stale=0 if bestval>before else stale+1
        checkpoint=dict(history=history,validation_accuracy=bestval,weights=bytes(alphabet[best].tolist()).decode(),stale=stale)
        (HERE/'results'/'emnist-search-checkpoint.json').write_text(json.dumps(checkpoint,indent=2)+'\n')
        if stale>=20:
            break
    new=source.replace(original,bytes(alphabet[best].tolist()),1)
    assert len(new)==154
    # Compare literal execution to optimized feature evaluation on validation.
    check=rng.choice(val,1000,replace=False)
    literal=evaluate(new,x[check],y[check])
    assert abs(literal['accuracy_percent']/100-acc(check,best))<1e-12
    (HERE/'classifier154_emnist.py').write_bytes(new)
    test_x,test_y=load_test_split(HERE/'data','emnist-digits',False)
    result=dict(history=history,validation_accuracy=bestval,train_accuracy=acc(train,best),weights=bytes(alphabet[best].tolist()).decode(),test=evaluate(new,test_x,test_y),mnist_test=evaluate(new,*load_test_split(HERE/'data','mnist',False)))
    (HERE/'results'/'emnist-retrained.json').write_text(json.dumps(result,indent=2)+'\n')
    print('FINAL',json.dumps(result),flush=True)

if __name__=='__main__':
    main()
