from verify import *
for size in [340,227]:
 code=Path('best%d.py'%size).read_text()
 start=time.time()
 p=np.array(list(verify(code)))
 print(size,len(code.encode()),int((p==y[v]).sum()),round(time.time()-start,2),flush=True)
