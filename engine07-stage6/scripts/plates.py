from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageStat
root=Path(__file__).resolve().parents[1]
refs=root.parents[1]/'new_ref'
out=root/'comparisons'
out.mkdir(exist_ok=True)
preview=root/'preview/realism'
preview.mkdir(parents=True,exist_ok=True)
folder=root/'renders/realism'

shots=[('summit','01  CROSSWIND','summit'),('slope','02  WESTERN APPROACH','slope'),
       ('orbit','03  ZENITH','orbit'),('bay','04  ICE CANYON','bay')]

def contact(filename,prefix,title,subtitle,items):
    width,margin,gap,header,image_h,label_h=1800,30,20,118,600,68
    cell_w=(width-2*margin-gap)//2
    cell_h=image_h+label_h
    height=margin+header+2*cell_h+gap+margin
    canvas=Image.new('RGB',(width,height),(14,21,28))
    draw=ImageDraw.Draw(canvas)
    bold=lambda size:ImageFont.truetype('arialbd.ttf',size)
    regular=lambda size:ImageFont.truetype('arial.ttf',size)
    accent=(112,196,232)
    draw.rectangle((margin,margin+10,margin+5,margin+76),fill=accent)
    draw.text((margin+24,margin+4),title,font=bold(43),fill=(235,243,249))
    draw.text((margin+25,margin+61),subtitle,font=regular(20),fill=(148,172,191))
    draw.text((width-margin,margin+66),'STAGE 06  /  FINAL',font=bold(19),fill=accent,anchor='ra')
    top=margin+header
    for i,(key,label,param) in enumerate(items):
        x=margin+(i%2)*(cell_w+gap)
        y=top+(i//2)*(cell_h+gap)
        draw.rounded_rectangle((x,y,x+cell_w-1,y+cell_h-1),radius=12,fill=(20,29,38),outline=(37,52,65),width=1)
        im=Image.open(folder/(prefix+key+'.png')).convert('RGB')
        scale=min((cell_w-20)/im.width,(image_h-10)/im.height)
        resized=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS)
        canvas.paste(resized,(x+(cell_w-resized.width)//2,y+6+(image_h-10-resized.height)//2))
        draw.text((x+22,y+image_h+9),label,font=bold(24),fill=(235,243,249))
        caption='%s  ·  %d × %d'%(param,im.width,im.height)
        draw.text((x+cell_w-22,y+image_h+13),caption,font=regular(19),fill=(148,172,191),anchor='ra')
    canvas.save(preview/(filename+'.jpg'),quality=93,subsampling=0)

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

contact('contact','','STAGE 06  ·  FINAL VIEWS','11 KM ICEFIELD ENGINE  /  BLENDER 5.3.1  /  CYCLES  /  AgX',[(n,label,n) for n,label,n in shots])
contact('clay_contact','clay_','STAGE 06  ·  CLAY PROOF','SAME CAMERAS  /  NEUTRAL LIGHT  /  MATERIAL OVERRIDE',[(n,label,n) for n,label,n in shots])
