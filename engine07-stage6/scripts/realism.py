"""Stage 6 | Stratosphere. Blender 5.3, one scene unit = 394.17 metres."""
import bpy as b, sys, math, random
import numpy as np
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,tau
root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='draft' in args
b.ops.wm.open_mainfile(filepath=str(root/'scenes/cinematic.blend'))
s=b.context.scene
D=b.data
rng=random.Random(340)
U=rng.uniform
for c in list(D.collections):
    if int(c.name[:2])>=60:
        for o in list(c.objects):D.objects.remove(o,do_unlink=True)
        D.collections.remove(c)
def group(name):
    c=D.collections.new(name);s.collection.children.link(c);return c
def obj(c,name,data=None):
    o=D.objects.new(name,data);c.objects.link(o);return o
land=group('60 Glacial coast')
city=group('61 Districts and rail')
air=group('62 Troposphere')
cams=group('63 Survey cameras')
unit=30000/(2*38.05452)
s.unit_settings.system='METRIC';s.unit_settings.scale_length=unit
rise=11000/unit/21.24556
master=obj(s.collection,'Engine | 30 km x 11 km')
master.scale.z=rise
for o in s.objects:
    if o.type=='MESH':o.parent=master
s['height_m']=11000;s['diameter_m']=30000
# Shader graph helpers
def use(m):
    global nt
    nt=m.node_tree
def node(kind,**kw):
    n=nt.nodes.new('ShaderNode'+kind)
    for k,v in kw.items():setattr(n,k,v)
    return n
def feed(n,k,v):
    if isinstance(v,b.types.NodeSocket):nt.links.new(v,n.inputs[k])
    else:n.inputs[k].default_value=v
def op(mode,a,c):
    n=node('Math',operation=mode);feed(n,0,a);feed(n,1,c);return n.outputs[0]
def ramp(f,a,z,l=0,h=1):
    n=node('MapRange')
    for i,v in enumerate([f,a,z,l,h]):feed(n,i,v)
    return n.outputs[0]
def mix(f,a,z):
    n=node('MixRGB')
    for i,v in enumerate([f,a,z]):feed(n,i,v)
    return n.outputs[0]
def tex(coord,scale,detail=5,rough=.62):
    n=node('TexNoise');feed(n,0,coord);feed(n,'Scale',scale);feed(n,'Detail',detail);feed(n,'Roughness',rough)
    return n.outputs[0]
def vec(a,z,mode='MULTIPLY'):
    n=node('VectorMath',operation=mode);feed(n,0,a);feed(n,1,z);return n.outputs[0]
def shader(name,rgb,metal,rough,emit=0):
    m=D.materials.get(name) or D.materials.new(name);m.use_nodes=True;use(m)
    nt.nodes.clear();p=node('BsdfPrincipled');out=node('OutputMaterial')
    feed(out,'Surface',p.outputs[0]);feed(p,'Base Color',(*rgb,1));feed(p,'Metallic',metal);feed(p,'Roughness',rough)
    if emit:feed(p,'Emission Color',(*rgb,1));feed(p,'Emission Strength',emit)
    m.diffuse_color=(*rgb,1)
    return m,p
def bump(p,f,d,strength):
    n=node('Bump');feed(n,'Height',f);feed(n,'Distance',d);feed(n,'Strength',strength);feed(p,'Normal',n.outputs[0])
for name,col,metal,rough in [('Iron',(.043,.059,.078),.73,.47),('Ivory',(.36,.345,.30),.49,.44),('Steel',(.16,.193,.215),.81,.39),('Copper',(.27,.109,.052),.74,.44),('Ochre',(.41,.245,.085),.56,.48),('Snow',(.54,.68,.80),.03,.73)]:
    mat,p=shader(name,col,metal,rough)
    geo=node('NewGeometry');pos=geo.outputs['Position']
    split=node('SeparateXYZ');feed(split,0,geo.outputs['Normal'])
    patches=tex(pos,1.6,6);grit=tex(vec(pos,(1,1,.23)),51,4)
    dirt=op('ADD',op('MULTIPLY',grit,.38),patches)
    tint=mix(ramp(dirt,.46,.9),(*(x*.36 for x in col),1),(*(x*1.33 for x in col),1))
    snow=ramp(op('ADD',split.outputs[2],dirt),1.27,1.84,0,.82)
    if name!='Snow':
        ao=node('AmbientOcclusion',samples=3);feed(ao,'Distance',.19)
        tint=mix(ao.outputs['AO'],(.021,.03,.042,1),tint)
        feed(p,'Metallic',op('MULTIPLY',metal,op('SUBTRACT',1,snow)))
    feed(p,'Base Color',mix(snow,tint,(.63,.76,.88,1)))
    feed(p,'Roughness',ramp(dirt,.36,.98,rough-.16,rough+.22))
    bump(p,grit,.0014,.32)
shader('Blue',(.059,.37,.69),.4,.31,1.7);shader('Amber',(.82,.19,.04),.24,.3,1.6)
# Allocate a legible node layout for each tree.
def arrange(tree):
    depth={}
    def visit(n,d):
        if n in depth and depth[n]>=d:return
        depth[n]=d
        for sk in n.inputs:
            for lk in sk.links:visit(lk.from_node,d+1)
    for n in tree.nodes:
        if n.type.startswith('OUTPUT'):visit(n,0)
    rows={}
    for n,d in depth.items():
        n.location=(-d*315,rows.get(d,0));rows[d]=n.location.y- (800 if n.type in {'BSDF_PRINCIPLED','PRINCIPLED_VOLUME'} else 475)
def mesh(c,name,verts,faces,mats,ids=None):
    me=D.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    for m in mats:me.materials.append(m)
    if ids is not None:me.polygons.foreach_set('material_index',np.array(ids,dtype=np.int32))
    return obj(c,name,me)
# Coastal ice shelf and ridges, with a sheltered dark inlet to the west.
ground,p=shader('Ice / wind scour',(.57,.68,.82),.05,.65)
pos=node('NewGeometry').outputs['Position']
broad=tex(pos,.21,7);scrape=tex(vec(pos,(.25,1,1)),5,6,.68)
micro=tex(pos,72,3)
cold=mix(ramp(scrape,.32,.71),(.06,.11,.17,1),(.6,.74,.86,1))
feed(p,'Base Color',mix(ramp(broad,.35,.63),cold,(.82,.88,.94,1)))
bump(p,op('ADD',scrape,op('MULTIPLY',micro,.26)),.019,.56)
water,p=shader('Ice / lead',(.012,.047,.087),.32,.31)
pos=node('NewGeometry').outputs['Position']
waves=tex(vec(pos,(.32,1,1)),4.7,6)
bump(p,waves,.035,.57)
feed(p,'Base Color',mix(ramp(waves,.42,.7),(.006,.024,.047,1),(.044,.095,.135,1)))
N=601
y,x=np.mgrid[-115:115:complex(N),-115:115:complex(N)]
rg=np.random.default_rng(907)
def field(k):
    a=rg.standard_normal((k+1,k+1))
    t=np.linspace(0,k-.001,N);i=t.astype(int);f=t-i;f=f*f*(3-2*f)
    q=a[:,i]*(1-f)+a[:,i+1]*f
    return q[i]*(1-f[:,None])+q[i+1]*f[:,None]
rr=np.hypot(x,y)
def sat(t):return np.clip(t,0,1)
fb=sum(field(10*2**i)*.54**i for i in range(6))
rim=np.maximum(0,1-abs(fb*.74))
coast=x+32-.42*y+fb*2.2+np.sin(.49*y)*1.4
z=.11+sat((rr-39)/5)*(.09*fb+.13*rim**3)+sat((rr-61)/32)*(.28+rim**2)*np.abs(field(11))*2.5
z*=1-sat((4-abs(x-4))/2)*sat((-y-38)/4)*sat((85+y)/5)
z=np.where((rr>38)&(coast<0),-.22,z)
z=np.where(rr<37.8,.015,z)
v=np.stack([x,y,z],-1).reshape(-1,3)
idx=np.arange(N*N).reshape(N,N)[:-1,:-1].flatten()
faces=np.stack([idx,idx+1,idx+N+1,idx+N],1)
terrain=mesh(land,'Shelf / folded firn',v.tolist(),faces.tolist(),[ground])
terrain.data.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
mesh(land,'Inlet',[(-180,-180,-.03),(180,-180,-.03),(180,180,-.03),(-180,180,-.03)],[(0,1,2,3)],[water])
def h(x,y):
    i,j=[(v+115)*(N-1)/230 for v in (x,y)]
    a,c=int(i),int(j);u,v=i-a,j-c
    return float((z[c,a]*(1-u)+z[c,a+1]*u)*(1-v)+(z[c+1,a]*(1-u)+z[c+1,a+1]*u)*v)

# Close range detail is switched on for the ice canyon plate.
def canyon_detail():
    o=D.objects['02 Ice | Drift 00']
    for p in o.data.polygons:p.use_smooth=True
    m=o.modifiers.new('Ice crest smoothing','SUBSURF')
    m.subdivision_type='SIMPLE';m.levels=1;m.render_levels=2
    m=o.modifiers.new('Snow rounding','SMOOTH');m.factor=.82;m.iterations=6
    t=D.textures.new('Frost / fractured firn',type='CLOUDS');t.noise_scale=.23;t.noise_depth=3
    m=o.modifiers.new('Fractured firn','DISPLACE');m.texture=t;m.strength=.093;m.direction='Z'
    icy,p=shader('Bay / wind crust',(.49,.65,.78),.04,.6)
    geo=node('NewGeometry');pos=geo.outputs['Position']
    up=node('SeparateXYZ');feed(up,0,geo.outputs['Normal'])
    veining=tex(vec(pos,(1,1,2.5)),2.3,7,.73)
    f=ramp(op('ADD',up.outputs[2],veining),.48,1.32)
    feed(p,'Base Color',mix(f,(.052,.196,.273,1),(.81,.87,.92,1)))
    bump(p,op('ADD',tex(pos,16,5),veining),.025,.68)
    o.data.materials[7]=icy
    arrange(icy.node_tree)
# Grouped industrial districts. Widths in scene units, e.g. .05 = 19.7 m.
clad=shader('Depot / cladding',(.137,.16,.18),.39,.54)[0]
lit=shader('Depot / amber',(.98,.42,.09),.1,.4,5)[0]
signal=shader('Depot / signal',(.94,.048,.021),.1,.38,9)[0]
materials=[clad,D.materials['Snow'],D.materials['Iron'],lit,signal,D.materials['Steel']]
vs=[];fs=[];ids=[]
def box(x,y,z,w,d,t,m,ang=0):
    i=len(vs);a=cos(ang);q=sin(ang)
    vs.extend([(x+a*u-q*v,y+q*u+a*v,Z) for Z in (z,z+t) for u,v in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]])
    fs.extend([tuple(i+k for k in f) for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])
    ids.extend([m]*6)
def flush(name):
    mesh(city,name,vs,fs,materials,ids)
    vs.clear();fs.clear();ids.clear()
for j,(cx,cy,rows,cols) in enumerate([(-12,-53,9,17),(-7,-48,6,19),(9,-44,7,16),(14,-49,10,13),(-21,-39,6,16),(1,-42,5,12),(-30,-30,6,19),(34,-26,8,14),(41,-8,12,18),(27,32,7,24),(-17,-40,6,15),(0,-59,6,15),(-30,-62,10,16),(-22,-60,9,20),(-19,-64,7,13),(-17,-57,6,11),(7,-55,9,15),(12,-56,8,17),(-25,-47,7,18)]):
    for row in range(rows):
        for k in range(cols):
            if rng.random()<.28 or k%7==0:continue
            X=cx+(k-cols*.5)*.31;Y=cy+(row-rows*.5)*.22
            Z=h(X,Y)
            if Z<0:continue
            H=U(.029,.081);W=U(.12,.27);L=U(.074,.155)
            if rng.random()<.12:H*=2.7;W=.085
            box(X,Y,Z-.085,W,L,H+.085,rng.choice((0,2,5)))
            box(X,Y,Z+H,W+.005,L+.005,.006,1)
            box(X+W*.24,Y,Z+H+.006,.033,L*.61,.013,0)
            if rng.random()<.45:box(X,Y-L*.5,Z+H*.71,W*.7,.004,.005,3)
            if rng.random()<.049:
                box(X,Y,Z+H,.016,.016,.23,2);box(X,Y,Z+H+.23,.017,.017,.009,4)
    flush('Sector %02d / utility district'%j)
for k in range(228):
    Y=-38.01-.21*k;X=4
    box(X,Y,.233,.122,.211,.031,2)
    for side in [-1,1]:
        box(X+side*.047,Y,.264,.009,.211,.008,1)
        if k%2==0:
            box(X+side*.032,Y,-.26,.021,.042,.5,0)
            box(X+side*.053,Y,.264,.005,.005,.032,2)
            box(X+side*.053,Y,.296,.008,.008,.005,3)
flush('Freight / twin track viaduct')
for k in range(896):
    a=tau*k/896
    for rad,Z in [(37.93,.28),(36.62,2.11)]:
        X,Y=rad*cos(a),rad*sin(a)
        box(X,Y,Z*rise,.14,.251,.065,2,a)
        if k%5:box(X+.071*cos(a),Y+.071*sin(a),Z*rise+.032,.008,.154,.012,3 if k%11 else 4,a)
flush('Perimeter / service galleries')
# Caisson docks and gantry galleries on the seaward edge
for j in range(4):
    a=pi+.12*j
    for k in range(19-3*j):
        r=38.09+k*.34
        box(r*cos(a),r*sin(a),-.25,.345,.77,.5,0,a)
        for sign in (-1,1):
            x0=r*cos(a)-sign*sin(a)*.29;y0=r*sin(a)+sign*cos(a)*.29
            box(x0,y0,.25,.34,.07,.038,2,a)
            if k%3==0:
                box(x0,y0,.288,.059,.059,.24,2,a)
                box(x0,y0,.528,.076,.46,.042,5,a)
                box(x0,y0,.57,.025,.025,.012,4)
flush('Harbour / piers')
# Directional sky, lit horizon and altitude-dependent clouds
world=D.worlds.new('Polar front');world.use_nodes=True;s.world=world
use(world);nt.nodes.clear()
bg=node('Background');out=node('OutputWorld');feed(out,0,bg.outputs[0])
ray=node('TexCoord').outputs['Normal']
split=node('SeparateXYZ');feed(split,0,ray)
elev=op('MULTIPLY',split.outputs[2],-1)
t=tex(vec(ray,(1,1,2.6)),4.1,8,.64)
fac=op('SUBTRACT',t,op('MULTIPLY',elev,.28))
sky=mix(ramp(fac,.2,.48),(.038,.096,.21,1),(.52,.84,1.18,1))
sky=mix(ramp(fac,.44,.64),sky,(2.95,3.29,3.75,1))
sky=mix(ramp(elev,-.095,.085),(4.7,4.84,5.1,1),sky)
feed(bg,0,sky);feed(bg,1,mix(node('LightPath').outputs['Is Camera Ray'],(.088,.16,.27,1),(.93,.93,.93,1)))
def sun(name,loc,color,power,size):
    data=D.lights.new(name,'SUN');data.energy=power;data.color=color;data.angle=size
    o=obj(air,name,data);o.location=loc;o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
sun('Sunbreak',(-40,7,26),(1,.967,.918),7.8,.047)
sun('Sky bounce',(22,-38,32),(.26,.54,1),1.04,.4)
def cloud(name,center,ext,density,sc=None):
    m=D.materials.new(name);m.use_nodes=True;use(m);nt.nodes.clear()
    vol=node('VolumeScatter');feed(vol,'Color',(.56,.76,1,1));feed(vol,'Anisotropy',.25 if sc else .18)
    feed(node('OutputMaterial'),'Volume',vol.outputs[0])
    if sc:
        xyz=node('TexCoord').outputs['Generated']
        r=node('VectorMath',operation='LENGTH');feed(r,0,vec(xyz,(.5,.5,.5),'SUBTRACT'))
        shape=ramp(r.outputs['Value'],.17,.5,.5,.72)
        n=tex(vec(xyz,sc),1,5,.6)
        feed(vol,'Density',ramp(op('SUBTRACT',n,shape),-.035,.112,0,density))
    else:feed(vol,'Density',density)
    V=[(x,y,z) for z in (-1,1) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    o=mesh(air,name,V,F,[m]);o.location=center;o.scale=tuple(e/2 for e in ext);o.display_type='WIRE'
cloud('Aerial perspective',(0,0,15),(230,226,38),.0035)
cloud('Ground inversion',(0,-27,2.8),(116,58,5.2),.38,(14,8,2))
cloud('Orographic band',(-4,-18,14.4),(67,21,6.9),.95,(8,4,2.9))
cloud('Eastern bank',(23,3,8.9),(39,39,6),.47,(8,7,2))
cloud('Upper cirrus',(-33,32,26),(94,69,10),.36,(14,8,2))
cloud('Drift',(-14,-44,.93),(30,13,1.45),.44,(8,5,2))
def cam(name,loc,target,lens,w,h,roll=0):
    data=D.cameras.new(name);data.lens=lens;data.clip_end=520;data.clip_start=.009
    o=obj(cams,name,data);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.rotation_euler.rotate_axis('Z',roll)
    return o,w,h
shots={'summit':cam('01 | Crosswind',(16,-65,4.5),(-5,0,11.15),48,1152,1584,-.28),
       'slope':cam('02 | Western approach',(-26,-91,3.5),(-25,0,11.3),60,1600,1000),
       'orbit':cam('03 | Zenith',(0,0,157),(0,0,0),50,1800,1440,-.44),
       'bay':cam('04 | Ice canyon',(13,-29,4.4),(-2,-6,13),23,1080,1440,-.24)}
shots['orbit'][0].data.shift_x=-.123
for m in list(D.materials)+[world]:
    if m.node_tree and m.users:arrange(m.node_tree)
s.render.engine='CYCLES';s.cycles.samples=5 if draft else 28
s.cycles.use_denoising=True;s.cycles.volume_bounces=1;s.cycles.volume_step_rate=1.2
s.view_settings.look='AgX - High Contrast';s.view_settings.exposure=-.18
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.region_3d.view_camera_zoom=0
s.render.resolution_percentage=29 if draft else 100
folder=root/('work' if draft else 'renders/realism');folder.mkdir(exist_ok=True,parents=True)
b.context.preferences.filepaths.save_version=0
for i,(name,(camera,w,hg)) in enumerate(shots.items()):
    s.camera=camera;s.render.resolution_x=w;s.render.resolution_y=hg
    s.render.filepath='//../renders/realism/'+name+'.png'
    if name=='bay':canyon_detail()
    if not draft and name=='bay':
        s.camera,s.render.resolution_x,s.render.resolution_y=shots['summit']
        s.render.filepath='//../renders/realism/summit.png'
        b.ops.wm.save_as_mainfile(filepath=str(root/'scenes/realism.blend'),relative_remap=False,compress=True)
    s.camera=camera;s.render.resolution_x=w;s.render.resolution_y=hg
    if 'save' in args or (set(args)&shots.keys() and name not in args):continue
    s.render.filepath=str(folder/(name+'.png'));b.ops.render.render(write_still=True)
