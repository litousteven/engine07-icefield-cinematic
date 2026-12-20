"""Add an editable icefield set to the seven-arm engine. Run inside Blender."""
from pathlib import Path
from math import sin, cos, pi
import sys, random
import bpy
from mathutils import Vector, noise

HERE = Path(__file__).resolve().parent
STAGE = HERE.parent
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft = 'draft' in args
rng = random.Random(75)
import runpy
original=sys.argv
try:
    sys.argv=['blender','--','paint','in_memory']
    runpy.run_path(str(HERE/'engine.py'))
finally:
    sys.argv=original
scene = bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=5 if draft else 18
scene.cycles.use_denoising=True
scene.cycles.volume_step_rate=1.8
scene.cycles.volume_bounces=1

def collection(name):
    result=bpy.data.collections.new(name)
    scene.collection.children.link(result)
    return result

terrain=collection('60 Icefield')
buildings=collection('61 Surface facilities')
weather=collection('62 Weather and light')
cameras=collection('63 Cinematic cameras')

def move(obj, group):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    group.objects.link(obj)
    return obj

def material(name, color, roughness=.65, metal=0, emission=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF').inputs
    for n,val in [('Base Color',(*color,1)),('Roughness',roughness),('Metallic',metal),('Emission Color',(*color,1)),('Emission Strength',emission)]:
        p[n].default_value=val
    return m

snow=material('Icefield / wind-packed snow',(.65,.76,.85),.78)
ice=material('Icefield / fractured blue ice',(.123,.24,.32),.54,.08)
road=material('Surface / compacted haul road',(.23,.3,.34))
steel=material('Surface / steel',(.095,.143,.177),.53,.53)
cladding=material('Surface / cold concrete',(.24,.29,.32),.8)
lit=material('Surface / windows',(.98,.67,.31),.31,0,1.5)
beacon=material('Surface / beacon',(.86,.184,.048),.38,0,1.7)

def cube(name, pos, size, m, group=buildings, yaw=0, bevel=0):
    mesh=bpy.data.meshes.new(name)
    x,y,z=[v*.5 for v in size]
    mesh.from_pydata([(a,b,c) for c in (-z,z) for a,b in [(-x,-y),(x,-y),(x,y),(-x,y)]],[],
                     [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    obj=bpy.data.objects.new(name,mesh);group.objects.link(obj);obj.location=pos
    obj.rotation_euler.z=yaw
    obj.data.materials.append(m)
    if bevel:
        mod=obj.modifiers.new('Edge bevel','BEVEL')
        mod.width=bevel
        mod.segments=1
    return obj

def beam(name,a,b,width,height,m,group=buildings):
    a,b=Vector(a),Vector(b)
    d=b-a
    obj=cube(name,(a+b)*.5,(width,height,d.length),m,group)
    obj.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return obj

def height(x,y):
    r=(x*x+y*y)**.5
    if r<37.8: return .035
    w=min(1,(r-37.8)/11)
    slope=max(0,min(1,(r-79)/22))
    p=Vector((x*.066,y*.066,2.61))
    return .035+w*min(1,max(0,(abs(x-1.8-(y+75)*.099)-2.7)/3))*(noise.fractal(p,.9,2.09,4)*(.6+slope*2.8)+slope*.45*sin(.098*x+.16*y))

n=369
vertices=[]
for j in range(n):
    y=-110+245*j/(n-1)
    for i in range(n):
        x=-128+258*i/(n-1)
        vertices.append((x,y,height(x,y)))
faces=[(p,p+1,p+n+1,p+n) for p in range(n*(n-1)) if p%n<n-1]
mesh=bpy.data.meshes.new('Icefield displacement')
mesh.from_pydata(vertices,[],faces)
mesh.materials.append(snow)
obj=bpy.data.objects.new('Snow terrain',mesh)
terrain.objects.link(obj)
for p in mesh.polygons: p.use_smooth=True
nt=snow.node_tree
tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=3.6
coord=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(coord.outputs['Object'],tex.inputs['Vector'])
bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.23;bump.inputs['Distance'].default_value=.19
nt.links.new(tex.outputs['Fac'],bump.inputs['Height'])
nt.links.new(bump.outputs['Normal'],nt.nodes.get('Principled BSDF').inputs['Normal'])

for j in range(47):
    x=rng.uniform(-64,59);y=rng.uniform(-84,64)
    r=(x*x+y*y)**.5
    if r<40 or (-5<x<7 and y<-30):continue
    z=height(x,y)
    if -59<y<-39 or abs(x)>39 and -30<y<-12: continue
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,location=(x,y,z-.12))
    obj=move(bpy.context.object,terrain)
    obj.name='Pressure ridge %02d'%j
    obj.data.materials.append(ice);obj.data.materials.append(snow)
    for v in obj.data.vertices:
        v.co*=rng.uniform(.74,1.21)
        v.co.z=min(.66,v.co.z)+v.co.x*.21
    obj.scale=(rng.uniform(1,4),.84,rng.uniform(.68,1.45))
    obj.data.update()
    for f in obj.data.polygons: f.material_index=int(f.normal.z>.36)

def station(index,x,y,length,wide,high,yaw):
    z=height(x,y)
    def pt(u,v,w):
        return (x+u*cos(yaw)-v*sin(yaw),y+u*sin(yaw)+v*cos(yaw),z+w)
    def put(name,u,v,w,dims,mat,b=.045):
        return cube(f'{index:02d} {name}',pt(u,v,w),dims,mat,buildings,yaw,b)
    put('Footing',0,0,-.32,(length+.26,wide+.25,1.06),steel)
    put('Maintenance hall',0,0,high*.47,(length,wide,high),cladding)
    put('Snow roof',0,0,high*.97,(length+.18,wide+.18,.16),snow)
    put('Equipment bank',length*.19,0,high*.97+.265,(length*.31,wide*.56,.43),steel)
    for i in range(max(2,int(length))):
        u=-length*.4+i*length*.8/max(1,int(length)-1)
        put('Facade rib',u,-wide*.52,high*.45,(.09,.12,high*.92),steel,.01)
        put('Recessed window',u-.22,-wide*.53,high*.68,(.29,.075,.115),lit,.01)
    put('Loading door',-.22,-wide*.555,high*.3,(.72,.085,high*.66),steel,.03)
    put('Door canopy',-.22,-wide*.55-.12,high*.65,(.93,.37,.065),snow,.015)
    for k in range(5):
        put('Rolling shutter',-.22,-wide*.555-.044,.14+k*high*.095,(.65,.022,.036),cladding,.005)
    for sign in [-1,1]:
        for k in range(4):
            put('Intake louvre',sign*length*.5,0,high*(.39+.08*k),(.13,wide*.57,.06),steel,.012)
    for k in range(3):
        put('Roof condenser',length*.19,wide*(k-1)*.16,high*.97+.48,(length*.25,.13,.065),cladding,.015)

for i,(x,y,l,w,h,a) in enumerate([(-14,-47,5.2,2.55,1.47,.17),(-20,-49,3.6,2.12,1.18,.17),
 (-16,-54,4.7,2.83,1.71,.18),(13,-46,4.2,2.42,1.37,-.38),
 (17,-43,2.6,1.71,1.16,-.38),(19,-48,3.6,2.76,1.28,-.38),
 (42,-20,4.7,2.4,1.45,-.35),(46,-25,4.2,2.61,1.35,-.35),
 (-41,-18,5.8,2.54,1.67,.4),(-48,-17,4.3,2.1,1.28,.4),(24,40,6,3,1.8,-.2)]):
    station(i,x,y,l*.81,w*.81,h*.76,a)

for idx,(x,y,h) in enumerate([(-12,-51,3.9),(17,-46,2.95),(42,-24,3.3),(-43,-19,2.6)]):
    z=height(x,y)
    for sign in (-1,1):
        cube('Mast footing',(x+.49*sign,y,z-.12),(.43,.48,.58),cladding,bevel=.036)
        beam('Mast upright',(x+.49*sign,y,z),(x+.17*sign,y,z+h),.11,.14,steel)
        for f in (.2,.45,.7):
            beam('Mast brace',(x+(.49-.32*f)*sign,y,z+h*f),(x-(.49-.32*(f+.22))*sign,y,z+h*(f+.22)),.065,.077,steel)
    cube('Mast head',(x,y,z+h),(.61,.48,.18),steel,bevel=.036)
    cube('Marker lamp',(x,y,z+h+.118),(.25,.21,.098),beacon,bevel=.02)

for i in range(23):
    y=-85.45+i*2.04
    x=1.8+(y+75)*.099
    cube('Haul road slab',(x,y,height(x,y)+.016),(4.26,2.048,.119),road,terrain,-.09868,.019)
    for s in [-1,1]:
        cube('Snow berm',(x+2.09*s,y,height(x,y)+.078),(.23,2.08,.16),snow,terrain,-.09868,.06)
        cube('Lane reflector',(x+.15*s,y,height(x,y)+.079),(.047,1.19,.012),cladding,terrain,-.09868)
    if i%3==0:
        for s in (-1,1):
            u=x+2.37*s
            z=height(u,y)
            cube('Road marker',(u,y,z+.152),(.12,.13,.34),steel)
            cube('Road lamp',(u,y,z+.33),(.15,.14,.066),lit)

# Freight terminal outside the continuous ring. Two recessed shutter bays.
def dock(label,x,y,z,w,d,h,m):
    cube('Dock / '+label,(5.3+x,-39.3+y,z),(w,d,h),m,buildings,0,min(.045,h*.21))
dock('foundation',0,0,-.08,6.2,2.26,.39,steel)
dock('back wall',0,.65,.96,6.1,.78,1.94,cladding)
dock('lintel',0,-.21,1.79,6.24,2.02,.41,steel)
dock('snow cap',0,-.21,2,6.36,2.14,.11,snow)
for s in (-1,1):
    dock('wing',s*2.55,-.25,.87,1.08,1.68,1.61,cladding)
    dock('control room',s*2.55,-1.1,1.24,.81,.08,.16,lit)
    dock('shutter',s*1.03,-.06,.85,1.92,.69,1.55,steel)
    for i in range(10):dock('door slat',s*1.03,-.43,.22+.136*i,1.76,.09,.095,cladding)
    dock('floodlight',s*1.03,-1.24,1.73,1.43,.08,.075,lit)
    for i in range(4):
        dock('roof vent',s*2.5,-.63+i*.29,2.1,.74,.17,.14,steel)
for x in (-1.96,0,1.96):dock('pier',x,-.48,.85,.18,1.49,1.61,steel)

def frost(m,amount):
    nt=m.node_tree; node=nt.nodes.new; link=nt.links.new
    geom=node('ShaderNodeNewGeometry')
    up=node('ShaderNodeSeparateXYZ');link(geom.outputs['Normal'],up.inputs[0])
    texture=node('ShaderNodeTexNoise');texture.inputs['Scale'].default_value=2.2
    texture.inputs['Detail'].default_value=5;link(geom.outputs['Position'],texture.inputs[0])
    mask=node('ShaderNodeMath');mask.operation='ADD'
    link(up.outputs['Z'],mask.inputs[0]);link(texture.outputs[0],mask.inputs[1])
    level=node('ShaderNodeMapRange');level.inputs[1].default_value=1.28;level.inputs[2].default_value=1.69
    level.inputs[4].default_value=amount;link(mask.outputs[0],level.inputs[0])
    p=nt.nodes.get('Principled BSDF')
    mix=node('ShaderNodeMixRGB');mix.inputs[1].default_value=p.inputs['Base Color'].default_value
    mix.inputs[2].default_value=(.65,.78,.91,1)
    link(level.outputs[0],mix.inputs[0]);link(mix.outputs[0],p.inputs['Base Color'])
    rough=node('ShaderNodeMapRange');rough.inputs[3].default_value=p.inputs['Roughness'].default_value-.09
    rough.inputs[4].default_value=.85;link(texture.outputs[0],rough.inputs[0]);link(rough.outputs[0],p.inputs['Roughness'])
for key in ['Iron','Ivory','Steel','Copper','Ochre']:frost(bpy.data.materials[key],.46)
frost(road,.36)
world=bpy.data.worlds.new('Cold overcast')
world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.28,.44,.69,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.35
scene.world=world
# Stretch distant clouds in elevation while keeping the sky continuous across cameras.
def cloudbank():
    nt=world.node_tree
    link=nt.links.new
    coord=nt.nodes.new('ShaderNodeTexCoord')
    stretch=nt.nodes.new('ShaderNodeVectorMath');stretch.operation='MULTIPLY'
    stretch.inputs[1].default_value=(1,1,2.8)
    link(coord.outputs['Normal'],stretch.inputs[0])
    t=nt.nodes.new('ShaderNodeTexNoise')
    for key,value in [('Scale',3.4),('Detail',7),('Roughness',.58),('Distortion',.31)]: t.inputs[key].default_value=value
    link(stretch.outputs[0],t.inputs[0])
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    r=ramp.color_ramp
    r.elements[0].position=.32;r.elements[0].color=(.042,.083,.17,1)
    r.elements[1].position=.68;r.elements[1].color=(3.4,3.25,2.97,1)
    r.elements.new(.47).color=(.22,.39,.65,1)
    r.elements.new(.56).color=(.92,1.32,1.72,1)
    link(t.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],nt.nodes['Background'].inputs[0])
cloudbank()
for obj in scene.objects:
    if obj.type=='LIGHT': obj.hide_render=True

def light(name, typ, position, target, color, energy, size):
    data=bpy.data.lights.new(name,typ)
    data.color=color;data.energy=energy
    if typ=='AREA': data.shape='DISK';data.size=size
    else: data.angle=size
    obj=bpy.data.objects.new(name,data);weather.objects.link(obj)
    obj.location=position
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()

light('Broken cloud / warm backlight','SUN',(-73,58,28),(0,0,2),(1,.81,.638),3.8,.11)
light('Sky lift','AREA',(4,-23,40),(0,0,10),(.63,.81,1),7600,36)
light('Low horizon','AREA',(-38,22,17),(-4,-34,4),(.50,.69,1),54000,25)

for name,col,density,scale in [('Ground drift',(.65,.78,.93),.017,4.4),('Broken cloud',(.74,.83,.95),.029,4.6),('Distance haze',(.66,.79,.95),.0022,3.9)]:
    m=bpy.data.materials.new(name);m.use_nodes=True
    nodes=m.node_tree.nodes;links=m.node_tree.links;nodes.clear()
    out=nodes.new('ShaderNodeOutputMaterial')
    v=nodes.new('ShaderNodeVolumePrincipled')
    v.inputs['Color'].default_value=(*col,1)
    v.inputs['Anisotropy'].default_value=.38
    if name=='Distance haze':
        v.inputs['Density'].default_value=density
    else:
        tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale
        coord=nodes.new('ShaderNodeTexCoord');links.new(coord.outputs['Generated'],tex.inputs['Vector'])
        ramp=nodes.new('ShaderNodeMapRange');ramp.inputs['From Min'].default_value=.42;ramp.inputs['From Max'].default_value=.69
        ramp.inputs['To Max'].default_value=density*2.2
        links.new(tex.outputs['Fac'],ramp.inputs[0]);links.new(ramp.outputs[0],v.inputs['Density'])
    links.new(v.outputs[0],out.inputs['Volume'])
    for loc,size in {'Ground drift':[((0,-9,1.75),(125,102,3.9)),((11,21,4.2),(85,44,4.4)),((-15,-7,11.3),(46,17,3.4))],
        'Broken cloud':[((-21,50,28),(155,59,10)),((20,88,40),(197,59,13))],
        'Distance haze':[((0,11,19),(242,239,41))]}[name]:
        cube(name,loc,size,m,weather).display_type='WIRE'

def camera(name,pos,target,lens):
    d=bpy.data.cameras.new(name);d.lens=lens;d.clip_end=420
    o=bpy.data.objects.new(name,d);cameras.objects.link(o)
    o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    return o

shots={
 'approach': (camera('01 Icefield approach',(19,-69,2.1),(-.3,0,10.7),60),1080,1460),
 'under_arm': (camera('02 Service crossing',(10,-22,5.55),(0,-18,6.6),23),1440,960),
 'ridge': (camera('03 South ridge',(-5,-66,3.2),(-13,-7,10.2),57),1080,1460),
 'road': (camera('04 Haul road',(2,-78,1.32),(2,-3,8.85),35),1600,900),
 'depot': (camera('05 Freight terminal',(-9,-57,5.3),(2,-40,1.75),42),1440,900),
}
for name,angle in [('ridge',-.31),('under_arm',.16)]:
    shots[name][0].rotation_euler.rotate_axis('Z',angle)
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.12
output=STAGE/'work' if draft else STAGE/'renders'
output.mkdir(parents=True,exist_ok=True)
scene.camera,scene.render.resolution_x,scene.render.resolution_y=shots['approach']
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
bpy.context.preferences.filepaths.save_version=0
scene.render.filepath='//../renders/approach.png'
clay='clay' in args
if clay:
    scene.render.filepath='//../renders/clay_approach.png'
    weather.hide_render=True
    scene.world=bpy.data.worlds['Studio']
    for ob in scene.objects:
        if ob.type=='LIGHT' and ob.name.startswith('Softbox'):ob.hide_render=False
    bpy.context.view_layer.material_override=material('Study',(.51,.51,.51))
    scene.cycles.samples=8
if not draft:
    bpy.ops.wm.save_as_mainfile(filepath=str(STAGE/'scenes'/('clay.blend' if clay else 'cinematic.blend')),compress=True,relative_remap=False)
scene.render.resolution_percentage=31 if draft else 100
for name,(cam,width,height_) in shots.items():
    if 'save' in args or set(args).intersection(shots) and name not in args:continue
    scene.camera=cam
    scene.render.resolution_x=width
    scene.render.resolution_y=height_
    scene.render.filepath=str(output/f'{"draft_" if draft else ""}{"clay_" if clay else ""}{name}.png')
    bpy.ops.render.render(write_still=True)
