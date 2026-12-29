from verify import *
import multiprocessing as mp
def run(item):
 size,count,code=item
 start=time.time()
 env={}
 init,body=code.split('\n',1)
 exec(init,env)
 z=compile(body,'model','exec')
 p=[]
 for j in v:
  env['X']=X[j].astype(float)
  exec(z,env)
  p.append(env['p'])
 p=np.array(p)
 assert (p==y[v]).sum()==count
 Path('model%d.py'%size).write_bytes(code.encode())
 base=(features(3,128)[v]@W(power).T).argmin(1)
 return dict(size=size,correct=int(count),seconds=round(time.time()-start,2),gained=int(((p==y[v])&(base!=y[v])).sum()),lost=int(((p!=y[v])&(base==y[v])).sum()),confusion=np.bincount(y[v]*10+p,minlength=100).reshape(10,10).tolist())
if __name__=='__main__':
 high=0;front=[]
 for size in sorted(set(r[0] for r in records())):
  item=max(r for r in records() if r[0]==size)
  if item[1]>high:front.append(item);high=item[1]
 with mp.Pool(4) as pool:
  Path('replay.json').write_text(json.dumps(pool.map(run,front),indent=2))
