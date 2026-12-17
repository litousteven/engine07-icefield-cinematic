from grade import *
def source(t):return ('hero' if t>240 else 'frames')+f'/f{t:04}.exr'
def encode(start,end,name):
 cmd=['./ff','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1440x603','-framerate','24','-i','-','-vf','scale=1920:804:flags=lanczos,setsar=1,format=yuv420p','-c:v','libx264','-crf','14','-preset','fast',name]
 with sp.Popen(cmd,stdin=sp.PIPE) as enc:
  for t in range(start,end+1):
   im=process(t,source(t))
   assert im.shape==(603,1440,3)
   enc.stdin.write(im.tobytes())
   if t%12==0:print(t,flush=True)
  enc.stdin.close()
  assert enc.wait()==0
if sys.argv[1]=='stills':
 for t in [80,216,336]:
  im=process(t,f'stills/base{t:04}.exr')
  assert im.shape==(804,1920,3)
  sp.run(['./ff','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x804','-i','-',f'stills/{t}.png'],input=im.tobytes(),check=True)
else:encode(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
