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
 hot=np.exp(-((t-291)/7)**2);fire=clip((t-285)/4)
 heat=clip((t-154)/74)*(1-fire)
 # depth falloff and low drifting fog
 if last:
  u=clip((t-241)/191);u=u*u*(3-2*u)
  dist=168+49*u
  depth=clip((z-dist-15)/120)
  haze=clip(.06+depth*.89+.04*m)
  center=.635+.016*u;top=.31+.026*u
  bank=clip((y-.55+.115*m)*2.65)*clip((z-dist+65)/65)*.78
  haze=clip(haze+bank*.64+.23*clip((y-.4)*6)*clip((.48-x)*6))
 elif first:
  haze=clip((1-np.exp(-z*.018))*(.8+.16*m))
  center=.5;top=.1
 else:
  haze=clip((z-12)/67+.06*m+.04)
  center=.53;top=.105
 sky=color(.079,.154,.222)+clip(.64-y+.18*m)[:,:,None]*color(.18,.22,.24)
 sky+=clip(1-x*1.6+.17*m)[:,:,None]*color(.24,.119,.037)
 if last:
  sky*=.55
  sky+=clip(.42-y+.11*m)[:,:,None]*color(.26,.12,.038)
  sky+=bank[:,:,None]*color(.06,.069,.083)
 fog=sky*(.78+.12*m[:,:,None])
 far=z>350 if last else z>170
 glow=clip((im[:,:,2]-1)*.34)
 im=mix(im,fog,haze)
 im=mix(im,sky,(z>5000).astype('f'))
 im+=((far*glow*clip((.25-y)*9) if last else far*glow)[:,:,None]*color(.18,.88,1.34))
 # heat shimmer and plasma radiance
 if last:
  d=(x-center)**2+(.42*(y-top))**2
  beam=np.exp(-((x-center)/.132)**2)*clip((top+.07-y)*12)
  im+=(fire*beam*(1+.22*m))[:,:,None]*color(.015,.33,.62)
  im+=(fire*np.exp(-d/.017)*(1.2+.22*m))[:,:,None]*color(.018,.18,.38)
  im+=color(.37,.65,.85)*hot*.87
 if not first:
  thermal=heat*np.exp(-((x-center)/(.16 if last else .38))**2-((y-top)/.13)**2)
  im+=thermal[:,:,None]*color(.77,.12,.012)
 # optical diffusion
 sm=im[:h//3*3,:w//3*3].reshape(h//3,3,w//3,3,3).mean((1,3))
 bright=np.maximum(sm-.48,0)
 bloom=blur(blur(bright,2),2)*.49+blur(blur(bright,11),15)*.29+blur(blur(bright,32),28)*.14
 im+=resize(bloom,h,w)
 im=im/(im+.66)
 im=clip(im)**.56
 im*=color(.9,1,1.04)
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
  t=int(arg);file=('hero' if t>240 else 'frames')+f'/f{t:04}.exr'
  a=process(t,file);h,w=a.shape[:2]
  sp.run(['./ff','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-i','-','-vf','scale=960:402',f'g{t}.png'],input=a.tobytes(),check=True)
