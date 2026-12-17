import numpy as np,struct
def read(file):
 data=open(file,'rb').read()
 def u(i):return struct.unpack_from('<I',data,i)[0]
 i=8;parts=[]
 while data[i]:
  while data[i]:
   n=data[i:data.index(b'\0',i)];i=data.index(b'\0',data.index(b'\0',i)+1)+1
   size=u(i);i+=4
   if n==b'dataWindow':w,h=u(i+8)+1,u(i+12)+1
   if n==b'chunkCount':count=u(i)
   i+=size
  i+=1;parts.append(count)
 idx=np.frombuffer(data,'<u8',sum(parts),i+1)
 def plane(off,n):
  start=int(idx[off]);row=12+4*n*w
  if int(idx[off+1])-start==row:return np.ndarray((h,n,w),'f',buffer=data,offset=start+12,strides=(row,w*4,4))
  return np.stack([np.frombuffer(data,'f',n*w,int(x)+12).reshape(n,w) for x in idx[off:off+h]])
 return plane(0,4)[:,3:0:-1].transpose(0,2,1),plane(h,1)[:,0]
if __name__=='__main__':
 import sys
 im,d=read(sys.argv[1]);print(im.shape,im.min(),im.max(),np.percentile(d,[0,20,50,80,100]))
