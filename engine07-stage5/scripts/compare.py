"""Build comparison sheets from local references and unmodified renders. Needs Pillow."""
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
comparison_dir=root/'comparisons'
comparison_dir.mkdir(exist_ok=True)
refs=Path(sys.argv[1]) if len(sys.argv)>1 else next((folder/'new_ref' for folder in root.parents if (folder/'new_ref').is_dir()), root/'new_ref')
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25)
for name,src in [('refCup','85828*'),('refYoke','52280*'),('amber','042ba7*'),('blue','436271*_3.jpg'),('front','436271*_1.jpg'),('plan','20261218173023.jpg'),('refLow','4f58938*'),('refHigh','765da13*')]:
 b=Image.open(root/'renders'/f'clay_{name}.png').convert('RGB')
 a=Image.open(next(refs.glob(src))).convert('RGB')
 w,h=b.size
 f=min(w/a.width,h/a.height);a=a.resize((round(a.width*f),round(a.height*f)),Image.Resampling.LANCZOS)
 out=Image.new('RGB',(w*2+10,h+58),'#23272b');out.paste(a,((w-a.width)//2,58+(h-a.height)//2));out.paste(b,(w+10,58))
 d=ImageDraw.Draw(out);d.text((20,14),'REFERENCE   /   '+name.upper()+('   /   8 DIVISIONS' if name=='refCup' else ''),font=font);d.text((w+30,14),'STAGE 05   /   CLAY'+('   /   7 DIVISIONS' if name=='refCup' else ''),font=font)
 out.save(comparison_dir/f'compare_{name}.jpg',quality=96)
 if name in ('front','blue','refLow','refHigh'):
  frame={'front':(.266,.168,.734,.599),'blue':(.242,.032,.758,.469),'refLow':(.389,0,.994,.499),'refHigh':(.185,.035,.995,.682)}[name]
  rect=tuple(round(z*d) for z,d in zip(frame,[w,h,w,h]))
  cw=rect[2]-rect[0];ch=rect[3]-rect[1]
  cut=Image.new('RGB',(2*cw+10,ch+58),'#23272b')
  for j,x0 in enumerate((0,w+10)):
   cut.paste(out.crop((rect[0]+x0,rect[1]+58,rect[2]+x0,rect[3]+58)),(j*(cw+10),58))
  d=ImageDraw.Draw(cut);d.text((18,13),'REFERENCE   /   '+name.upper(),font=font);d.text((cw+30,13),'STAGE 05   /   CLAY',font=font)
  cut.save(comparison_dir/f'compare_crown_{name}.jpg',quality=96)
