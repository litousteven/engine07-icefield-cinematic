from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageStat
root=Path(__file__).resolve().parents[1]
refs=root.parents[1]/'new_ref'
out=root/'comparisons'
out.mkdir(exist_ok=True)
preview=root/'preview/realism'
preview.mkdir(parents=True,exist_ok=True)
folder=root/'renders/realism'
for n,ref in [('summit','75c28e6af91ae5ffe2e79a02715077fb.jpeg'),('slope','ca88ef4864be08f6d9e08100662e84f336c26f57.jpg'),('orbit','行星发动机俯瞰图_修复高清_4148x3338.jpg'),('bay','75c28e6af91ae5ffe2e79a02715077fb.jpeg')]:
    plates=[]
    for path in (refs/ref,folder/('clay_'+n+'.png'),folder/(n+'.png')):
        im=Image.open(path).convert('RGB')
        if path.suffix=='.png':
            print(path.name,im.size)
            assert ImageStat.Stat(im.convert('L')).stddev[0]>10
            im.save(preview/(path.stem+'.jpg'),quality=95,subsampling=0)
        plates.append(im.resize((round(im.width*680/im.height),680),Image.Resampling.LANCZOS))
    w=sum(p.width for p in plates)+48
    canvas=Image.new('RGB',(w,744),(16,23,30));draw=ImageDraw.Draw(canvas);x=12
    for im,label in zip(plates,['REFERENCE','CLAY','CYCLES']):
        canvas.paste(im,(x,52));draw.text((x+4,14),label,font=ImageFont.truetype('arial.ttf',21),fill=(206,216,225))
        x+=im.width+12
    canvas.save(out/('ref_realism_'+n+'.jpg'),quality=94,subsampling=0)
