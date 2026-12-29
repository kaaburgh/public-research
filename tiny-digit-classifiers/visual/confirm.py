from allocate import *
seed,w=map(int,sys.argv[1:])
grid=np.arange(4*w*6).reshape(4,w,2,3)
if w==4:
 desc=':4,[0,3,2,1,1,2]'
 seq=grid[:,[0,3,2,1,1,2]]
else:
 desc=':4,:3,:,[0,1,2,2]'
 seq=grid[:,:,:,[0,1,2,2]]
budget={3:227,4:340}[w]
n=budget-len(code(desc,'@'*120))+120
for e in [(0,':4,:'+str(w),np.resize(grid.flatten(),budget-100)),(0,desc,np.resize(seq.flatten(),n))]:
 train(4,w,seed,e,t,v)
