from final import *
for t in [80,216,260,336,415]:
 im=process(t,src(t))
 sp.run(['./ff','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x804','-i','-',f'output/{t}.png'],input=im.tobytes(),check=True)
 sp.run(['./ff','-loglevel','error','-y','-i',f'output/{t}.png','-vf','scale=800:335',f'review/view{t}.png'],check=True)
