from grade import *
file='output/Icefield.mp4'
def decode(more):
 return sp.check_output(['./ff','-loglevel','error','-xerror','-i',file]+more+['-'])
out=decode(['-an','-vf','scale=320:134','-pix_fmt','rgb24','-f','rawvideo'])
frames=np.frombuffer(out,'uint8').reshape(-1,134,320,3)
assert len(frames)==432
delta=np.abs(np.diff(frames.astype('f'),axis=0)).mean((1,2,3))
print('Full decode',len(frames),'frames. Min adjacent difference',delta.min(),'largest cuts at',np.argsort(delta)[-5:]+2)
assert delta.min()>0
snd=np.frombuffer(decode(['-vn','-f','f32le']),'f').reshape(-1,2)
assert abs(len(snd)-18*48000)<1024
print('Stereo samples',len(snd),'peak',abs(snd).max(),'RMS',np.sqrt(np.mean(snd**2)))
assert abs(snd).max()<1 and np.mean(snd**2)>.0001
for t in [80,216,260,336,415]:
 st=np.frombuffer(sp.check_output(['./ff','-loglevel','error','-i',f'output/{t}.png','-vf','scale=320:134','-pix_fmt','rgb24','-f','rawvideo','-']),'uint8').reshape(134,320,3)
 err=abs(st.astype('f')-frames[t-1]).mean()
 print('Still',t,'vs decoded mean RGB difference',err)
 assert err<4
tiles=frames[np.array([24,80,120,121,175,216,240,241,260,285,286,287,292,336,379,415])-1].reshape(4,4,134,320,3).transpose(0,2,1,3,4)
sp.run(['./ff','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x536','-i','-','output/Contact.png'],input=tiles.tobytes(),check=True)
