import additive as a, numpy as np
perm=np.random.default_rng(20261230).permutation(a.t)
a.v,a.t=perm[:24000],perm[24000:]
for n in (72,127):
 a.train(4,3,n,51)
