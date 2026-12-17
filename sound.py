import numpy as np,wave
R=48000;t=np.arange(R*18)/R
rng=np.random.default_rng(42)
def noise(f):
 x=np.interp(t,np.arange(18*f+1)/f,rng.standard_normal(18*f+1))
 return x
def rise(u,d):return np.clip((t-u)/d,0,1)
def tone(x):return np.sin(np.pi*2*x)
q=np.maximum(t-12.14,0)
wind=(noise(380)*.044+noise(3500)*.012)*(.8+.24*noise(2))*(1-.79*rise(10,1.8))
truck=(tone(48*t+.19*t*t)+.45*tone(97*t)+noise(90)*.66)*.087*(1-rise(4.8,.38))
for u in np.arange(.25,5,.54):
 truck+=noise(620)*.105*np.exp(-abs(t-u)*40)
build=rise(3,7)*(1-rise(11.62,.36))
hum=(tone(32*t+.88*t*t)+.54*tone(67*t+1.6*t*t)+.18*tone(193*t+4*t*t))*.135*build
for u in [5,6.7,8.35,9.75]:
 hum+=(noise(880)+tone(72*t))*.115*np.exp(-np.maximum(t-u,0)*5)*rise(u,.015)
boom=rise(12.14,.026)*(.57*np.exp(-q*2)*tone(31*q+2.6*(1-np.exp(-14*q)))+.26*noise(130)*np.exp(-q*.35)+.12*noise(46)+.063*noise(1300)+.023*noise(6700))
dry=wind+truck+hum+boom
def channel(k):
 return np.tanh((dry+.2*np.roll(dry,k)+.03*noise(240)*rise(12,.4))*1.65)*rise(0,.35)*(1-rise(16.85,1.15))
with wave.open('Ignition.wav','w') as w:
 w.setparams((2,2,R,0,'NONE','NONE'));w.writeframes((np.stack([channel(3250),channel(4360)],1)*29300).astype('<i2').tobytes())
