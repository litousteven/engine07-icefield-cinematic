"""Build comparison sheets from local references and unmodified renders. Needs Pillow."""
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
comparison_dir=root/'comparisons'
comparison_dir.mkdir(exist_ok=True)
refs=Path(sys.argv[1]) if len(sys.argv)>1 else next((folder/'new_ref' for folder in root.parents if (folder/'new_ref').is_dir()), root/'new_ref')
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25)
for name,src in [('amber','042ba7*'),('blue','436271*_3.jpg'),('front','436271*_1.jpg'),('plan','20261218173023.jpg'),('refLow','4f58938*'),('refHigh','765da13*')]:
 b=Image.open(root/'renders'/f'clay_{name}.png').convert('RGB')
 a=Image.open(next(refs.glob(src))).convert('RGB')
 w,h=b.size
 f=min(w/a.width,h/a.height);a=a.resize((round(a.width*f),round(a.height*f)),Image.Resampling.LANCZOS)
 out=Image.new('RGB',(w*2+10,h+58),'#23272b');out.paste(a,((w-a.width)//2,58+(h-a.height)//2));out.paste(b,(w+10,58))
 d=ImageDraw.Draw(out);d.text((20,14),'REFERENCE   /   '+name.upper(),font=font);d.text((w+30,14),'STAGE 04   /   CLAY',font=font)
 out.save(comparison_dir/f'compare_{name}.jpg',quality=96)
 if name=='amber':
  frame=(int(w*.208),int(h*.26),int(w*.703),int(h*.743))
  c=Image.new('RGB',((frame[2]-frame[0])*2+8,frame[3]-frame[1]),'#23272b')
  c.paste(a.crop(frame));c.paste(b.crop(frame),(frame[2]-frame[0]+8,0));c.save(comparison_dir/'compare_detail.jpg',quality=96)
