from exr import *
import subprocess as sp,sys,os
def clip(x):return np.clip(x,0,1)
def color(*c):return np.array(c,'f')
def mix(a,b,x):return a+(b-a)*x[:,:,None]
def blur(a,r):
 for ax in [1,0]:
  b=np.swapaxes(a,0,ax)
  c=np.cumsum(np.pad(b,((r+1,r),(0,0),(0,0)),mode='edge'),axis=0,dtype='f')
  a=np.swapaxes((c[2*r+1:]-c[:-2*r-1])/(2*r+1),ax,0)
 return a
def resize(a,h,w):
 for ax,l in [(1,w),(0,h)]:
  b=np.swapaxes(a,0,ax)
  u=np.linspace(0,len(b)-1,l,dtype='f');i=u.astype(int);t=(u-i).astype('f')[:,None,None]
  a=np.swapaxes(b[i]*(1-t)+b[np.minimum(i+1,len(b)-1)]*t,ax,0)
 return a
def clouds(h,w,t):
 rng=np.random.default_rng(99)
 out=np.zeros((h,w,1),'f')
 for i in range(7):
  n=4*2**i
  raw=rng.normal(size=(n,n,1)).astype('f')
  noise=resize(raw,h,w*2)
  shift=t*(.00032+.000011*i)*w
  k=int(shift);f=shift-k
  out+=(.63**i)*((1-f)*noise[:,w-k:2*w-k]+f*noise[:,w-k-1:2*w-k-1])
 return out[:,:,0]
def process(t,file):
 im,z=read(file);h,w=z.shape
 y,x=np.mgrid[0:h,0:w].astype('f');x/=w;y/=h
 first=t<=120;last=t>240
 mist=clouds(h//3,w//3,t)
 m=resize(mist[:,:,None],h,w)[:,:,0]
 hot=np.exp(-((t-291)/7)**2);fire=clip((t-285)/3)
 heat=clip((t-154)/74)*(1-fire)
 # depth falloff and low drifting fog
 if last:
  u=clip((t-241)/191);u=u*u*(3-2*u)
  dist=206+56*u
  depth=clip((z-dist-33)/97)
  haze=clip(.034+depth*.90+.024*m)
  center=.507+.05*u;top=.235+.06*u
  # A low cloud bank drifts behind the far rim and breaks around the jet.
  cloud=clip((.42+.159*m-y)*3.4)*clip((z-dist+6)/59)
  bank=clip((y-.36+.189*m)*2.2)*clip((dist-18-z)/45)*clip((abs(x-.51)-.28)*5)
  haze=clip(haze+bank*.84+cloud*.66)
 elif first:
  haze=clip((1-np.exp(-z*.016))*(.70+.17*m))
  center=.5;top=.1
 else:
  haze=clip((z-16)/107+.04*m+.028)
  center=.53;top=.17
 sky=color(.51,.647,.82)+clip(.94-y+.32*m)[:,:,None]*color(.63,.68,.71)
 sky+=clip(1-x*1.6+.18*m)[:,:,None]*color(.44,.36,.26)
 if last:
  sky+=bank[:,:,None]*color(.24,.24,.23)
 fog=sky*(.62+.109*m[:,:,None])
 far=z>350 if last else z>170
 glow=clip((im[:,:,2]-1)*.34)
 im=mix(im,fog,haze)
 im=mix(im,sky,(z>5000).astype('f'))
 im+=((far*glow*clip((.25-y)*9) if last else far*glow)[:,:,None]*color(.09,.48,.75))
 if last:
  # Advect detail along the hot column. The mask comes from the ray-traced plate.
  arc=clip((im[:,:,2]-2)*.26)*clip((.39-y)*16)*fire
  flux=.5+.21*np.sin(870*x+2.7*m+18*y+t*.26)+.19*np.sin(361*x+1.6*m+31*y+t*.61)
  im*=1-(arc*flux)[:,:,None]*color(.67,.27,.09)
  # Side-lit vapour banks at the outer edge, allowing a clear central silhouette.
  wind=resize(clouds(h//4,w//4,450+t*1.5)[:,:,None],h,w)[:,:,0]
  plume=clip((abs(x-center)-.175)*5)*clip((.86-y+.19*wind)*2.41)*clip((.8*m+.63*wind+.31))*.62
  im=mix(im,color(1.18,1.29,1.48)*(1+.16*wind[:,:,None]),plume)
  d=(x-center)**2+(.42*(y-top))**2
  zblend=clip((z-105)/96)
  beam=np.exp(-((x-center)/.081)**2)*clip((top+.042-y)*15)*zblend
  im+=(fire*beam*(1+.22*m))[:,:,None]*color(.03,.54,1.1)
  im+=(fire*np.exp(-d/.009)*(1.2+.22*m)*zblend)[:,:,None]*color(.012,.18,.39)
  coreflash=clip((z-31)/143)
  im+=coreflash[:,:,None]*color(.24,.4,.62)*hot*.31
 if not first:
  thermal=heat*np.exp(-((x-center)/(.086 if last else .29))**2-((y-top)/.106)**2)
  im+=thermal[:,:,None]*color(.91,.213,.025)
 # optical diffusion
 sm=im[:h//3*3,:w//3*3].reshape(h//3,3,w//3,3,3).mean((1,3))
 bright=np.maximum(sm-1.75,0)
 bloom=blur(blur(bright,2),2)*.49+blur(blur(bright,11),15)*.29+blur(blur(bright,32),28)*.14
 im+=resize(bloom,h,w)
 im=np.maximum(im-.017,0);im=im/(im+.56)
 im=clip(im)**.535
 im*=color(.969,1,1.028)
 im=clip((im-.48)*1.08+.48)
 im*=clip(1.09-.76*(x-.5)**2-.48*(y-.5)**2)[:,:,None]
 if first or not last:
  rng=np.random.default_rng(741)
  for n,speed,opacity in [(3200,.003,.21),(520,.009,.31),(100,.024,.33)]:
   X=((rng.random(n)+t*speed*(.7+rng.random(n)*.6))%1*w).astype(int);Y=((rng.random(n)+t*speed*.27)%1*h).astype(int)
   for j in range(int(speed*w*.34)):
    im[(Y+j//7)%h,(X+j)%w]+=opacity*(1 if first else .46)
 im+=np.random.default_rng(t).normal(0,.006,(h,w,1)).astype('f')
 im*=min(1,t/12,(433-t)/17)
 return (clip(im)*255+.5).astype('uint8')
if __name__=='__main__':
 for arg in sys.argv[1:]:
  t=int(arg);file='v3'+f'/f{t:04}.exr'
  a=process(t,file);h,w=a.shape[:2]
  sp.run(['./ff','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-i','-','-vf','scale=960:402',f'g{t}.png'],input=a.tobytes(),check=True)
