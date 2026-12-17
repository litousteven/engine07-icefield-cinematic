from grade import *
def src(t):return f'negative/f{t:04}.exr'
def encode(start,end,name):
 cmd=['./ff','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x804','-framerate','24','-i','-','-c:v','libx264','-crf','13','-preset','slow','-profile:v','high','-pix_fmt','yuv420p','-movflags','+faststart','-an',name]
 with sp.Popen(cmd,stdin=sp.PIPE) as ff:
  for t in range(start,end+1):
   a=process(t,src(t))
   assert a.shape==(804,1920,3)
   ff.stdin.write(a.tobytes())
   if t%24==0:print('frame',t,flush=True)
  ff.stdin.close();assert ff.wait()==0
if __name__=='__main__':
 import sys
 encode(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
