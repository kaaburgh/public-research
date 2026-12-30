from joint import *
from pathlib import Path
size=int(sys.argv[1])
rows=[r for r in map(json.loads,open('joint-final.jsonl')) if r['size']==size and r['k']==('base' if size in (198,311,431) else 'dual') and r['step']==1399]
r=max(rows,key=lambda a:a['correct'])
code=r['source']
if r['k']=='base':Path('tile%d.py'%size).write_bytes(code.encode())
env={}
exec(code.split('\n')[0],env)
body=compile(code.split('\n',1)[1],'dual','exec')
start=time.time()
c=0
for j in v:
 env['X']=X[j]*1.
 exec(body,env)
 c+=int(env['p']==y[j])
assert c==r['correct'] and len(code.encode())==size
print(size,r['seed'],c,round(time.time()-start,2))
