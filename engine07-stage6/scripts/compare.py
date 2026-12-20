from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageStat
root=Path(__file__).resolve().parents[1]
refs=root.parents[1]/'new_ref'
out=root/'comparisons'
out.mkdir(exist_ok=True)
preview=root/'preview'
preview.mkdir(exist_ok=True)
names=['approach','under_arm','ridge','road','depot']
def row(items,h,path):
    images=[]
    for source,label in items:
        im=Image.open(source).convert('RGB')
        images.append((im.resize((round(im.width*h/im.height),h),Image.Resampling.LANCZOS),label))
    canvas=Image.new('RGB',(sum(im.width+12 for im,_ in images)+12,h+66),(16,23,30))
    x=12
    draw=ImageDraw.Draw(canvas)
    for im,label in images:
        canvas.paste(im,(x,54))
        draw.text((x+6,16),label,fill=(197,217,233),font=ImageFont.truetype('arial.ttf',21))
        x+=im.width+12
    canvas.save(path,quality=94,subsampling=0)
for i,name in enumerate(names):
    files=[root/'renders'/f'{prefix}{name}.png' for prefix in ('clay_','')]
    dims=[]
    for path in files:
        im=Image.open(path).convert('RGB')
        dims.append(im.size)
        contrast=ImageStat.Stat(im.convert('L')).stddev[0]
        assert contrast>8
        print(path.name,im.size,round(contrast,2))
        im.save(preview/(path.stem+'.jpg'),quality=94,subsampling=0)
    assert dims[0]==dims[1]
    row(list(zip(files,['01   /   CLAY','02   /   ICEFIELD'])),600,out/(name+'.jpg'))
for ref,shot in [('20261218173209.jpg','under_arm'),('ca88ef4864be08f6d9e08100662e84f336c26f57.jpg','approach'),('75c28e6af91ae5ffe2e79a02715077fb.jpeg','ridge')]:
    row([(refs/ref,'REFERENCE'),(root/'renders'/('clay_'+shot+'.png'),'CLAY'),(root/'renders'/(shot+'.png'),'LIGHTING STUDY')],740,out/('ref_'+shot+'.jpg'))
