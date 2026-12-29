from inspect_digits import *
from sklearn.linear_model import LogisticRegression
a=features(3,128)
a/=np.linalg.norm(a,axis=1)[:,None]
for C in [1,100]:
 l=LogisticRegression(C=C).fit(a[t],y[t])
 print(C,(l.predict(a[v])==y[v]).sum(),flush=True)
 np.save('lr'+str(C),l.coef_)
