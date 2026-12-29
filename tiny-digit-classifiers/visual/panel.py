from verify import *
from PIL import ImageDraw
z=max(r for r in records() if r[0]==227)[2]
b=W(z.split('b"')[1].split('"')[0])
u=b[:,:72].copy()
u[:,:55]+=b[:,72:]
img=Image.new('RGB',(800,410),'#101824')
d=ImageDraw.Draw(img)
for i,(c,label) in enumerate([(7,'7'),(9,'9'),(8,'8')]):
 x=X[t[y[t]==c][0]]*1.
 a=spec(x[None])[0,:8,:8]
 for j,(w,n,title) in enumerate([(3,57,'57 strip'),(3,128,'128 strip'),(3,72,'4 x 3 tile')]):
  val=np.linalg.norm(a,axis=2)
  mask=np.zeros_like(val)
  for m in range(n):mask[m//(6*w),m//6%w]+=1
  rgb=np.stack([val/val.max()*255,mask*36,mask*18],2)
  pos=(28+128*j,47+119*i)
  img.paste(Image.fromarray(rgb.astype('uint8')).resize((104,104),0),pos)
  d.text((8,pos[1]+42),label)
  if i==0:d.text((pos[0],23),title)
for i,(w,title) in enumerate([(W(power),'Baseline / 128'),(b,'Encoded / 127'),(u,'Effective / 72')]):
 w=w-w.mean(0)
 val=w/abs(w).max()
 rgb=np.stack([np.maximum(val,0)*240+12,abs(val)*120+20,np.maximum(-val,0)*220+30],2)
 img.paste(Image.fromarray(rgb.astype('uint8')).resize((3*w.shape[1],94),0),(405,47+i*119))
 d.text((405,23+i*119),title)
img.save('tile.png')
