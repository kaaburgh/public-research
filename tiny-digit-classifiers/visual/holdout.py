import search
import numpy as np
perm=np.random.default_rng(20261230).permutation(search.t)
search.v,search.t=perm[:24000],perm[24000:]
for k,n in [(4,129),(14,127)]:
 search.learn(k,4,n,44)
