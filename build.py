import bpy as b, math, random, os, sys
from math import *
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
r=s.render;r.engine='CYCLES';s.cycles.samples=2;s.cycles.max_bounces=0;s.cycles.use_denoising=False
r.resolution_x=1920;r.resolution_y=804;r.resolution_percentage=50;r.fps=24;s.frame_end=432
s.world=b.data.worlds.new('Polar dusk');s.world.color=(.32,.48,.68)
random.seed(47);U=random.uniform;C=random.choice
materials=[]
def mat(name,color,e=0):
 m=b.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=.65
 if e:
  p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=e;m.cycles.emission_sampling='NONE'
 materials.append(m);return len(materials)-1
dark,steel,ice,grey,rust,amber,red,blue,white=[mat(*a) for a in [('Graphite',(.034,.045,.06)),('Alloy',(.14,.17,.19)),('Frost',(.73,.83,.94)),('Concrete',(.32,.35,.37)),('Oxide',(.49,.16,.036)),('Sodium',(1,.34,.06),6),('Brake',(1,.012,.003),9),('Arc',(.09,.62,1),6),('Core',(.65,.97,1),12)]]
v=[];f=[];ids=[];a=0
def pt(x,y,z):return (x*cos(a)+y*sin(a),x*sin(a)-y*cos(a),z)
def add(V,F,m):
 i=len(v);v.extend(V);f.extend([tuple(i+j for j in face) for face in F]);ids.extend([m]*len(F))
def flush(name):
 mesh=b.data.meshes.new(name);mesh.from_pydata(v,[],f)
 for m in materials:mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',ids);mesh.update()
 o=b.data.objects.new(name,mesh);s.collection.objects.link(o);v.clear();f.clear();ids.clear();return o
def prism(V,m):
 n=len(V)//2;add(V,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
def box(x,y,z,w,d,h,m,slope=0,taper=1):
 prism([pt(x+i*w*.5*(taper if j==1 else 1),y+j*d*.5,z+k*h*.5+slope*j*d*.5) for k in (-1,1) for i,j in [(-1,1),(1,1),(1,-1),(-1,-1)]],m)
def ring(R,z,h,m,inner=0,N=96):
 for i in range(N):
  t=i*tau/N;u=t+tau/N
  prism([(q*sin(j),-q*cos(j),k) for k in (z,z+h) for q,j in [(R,t),(R,u),(inner,u),(inner,t)]],m)
def rod(p,q,r,m,n=8):
 l=Vector(pt(*p));h=Vector(pt(*q));d=(h-l).normalized();x=d.orthogonal().normalized()*r;y=d.cross(x)
 prism([c+x*cos(i*tau/n)+y*sin(i*tau/n) for c in (l,h) for i in range(n)],m)
def key(o,k,t,val):
 setattr(o,k,val);o.keyframe_insert(data_path=k,frame=t)
ring(390,-7,7,ice,50.65,256)
flush('00 | Snowfield')
exec(compile(open('saucer.py').read(),'saucer.py','exec'))
r=s.render
for i in range(16):
 a=i*tau/16
 box(0,14.75,20.8,4.4,.52,3.35,grey)
 box(0,17.5,13.8,2.6,5,1.6,steel)
 for j in [-1,1]:
  rod((j,15,12),(j,19.5,14.6),.42,grey)
  rod((j*2,13,18),(j,13.8,22),.23,steel)
flush('02 | Locking arms')
for i in range(32):
 a=i*tau/32
 for j in range(4):
  x=(j-1.5)*.57
  box(x,15.15,20.8,.52,.33,4.7,C([steel,steel,grey,dark]))
  for k in range(8):
   box(x,15.4,18.6+.57*k,.48,.13,.51,C([grey,steel,steel,dark]))
  rod((x,15.42,22),(x,12.7,23.8),.085,grey)
 for z in [18.5,20,22.2]:
  box(0,15.55,z,2.52,.23,.13,grey)
 for j in [-1,1]:
  rod((j*1.14,16.12,18),(j*.87,15.67,21.8),.18,steel)
  rod((-j,16.04,19.42),(j,15.88,21.4),.072,grey)
  box(j*.87,15.87,21.8,.38,.48,.44,grey)
  box(j*1.1,15.52,19,.085,.86,1.9,dark)
 box(0,15.82,21.43,2.1,.4,.18,steel)
 box(0,16.04,21.5,.65,.1,.036,C([amber,dark,blue]))
 box(0,11.4,23.34,1.95,1.7,.34,steel)
 for k in range(6):
  box((k-2.5)*.35,10.32,22.5,.22,.67,2.4,dark)
for i in range(16):
 a=i*tau/16
 for j in [-1,1]:
  box(j*1.25,17.6,14.8,.31,5.4,1.5,grey)
  rod((j*.9,16,16),(j*.9,20.2,15),.19,dark)
  rod((j*.9,16,16),(j*.9,18.7,15.36),.26,rust)
  for y,z in [(19.65,14.8),(16.4,12.9)]:
   rod((0,y,z),(j*1.56,y,z),.61,steel,16)
   rod((j*1.56,y,z),(j*1.64,y,z),.43,grey,16)
   rod((j*1.64,y,z),(j*1.7,y,z),.24,dark,12)
  for k in range(6):
   y=16+k*.64
   box(j*1.46,y,14.7,.12,.17,1.52,steel)
  box(j,20.34,15.4,.33,.15,.08,red)
 box(0,20.14,14.63,2.41,.4,1.37,dark)
 for k in range(9):box(0,20.37,14.11+k*.13,2.2,.12,.06,steel)
 for k in range(8):box(0,16+k*.47,15.5,1.4,.25,.19,grey)
for i in range(192):
 a=i*tau/192
 box(0,15.96,16.98,.14,.33,.76,dark)
 box(0,16.18,17.25,.48,.12,.09,C([dark,steel,amber,dark]))
 box(0,16.24,17.7,.519,.24,.46,C([grey,grey,steel]))
 box(0,16.06,14.22,.47,.49,2.23,C([steel,dark,steel]))
 for k in range(4):
  box(0,16.36,13.4+k*.55,.4,.16,.29,C([grey,steel,dark]))
 box(0,17,12.33,.5,.5,.51,steel)
ring(16.45,17.35,.1,grey,16);ring(16.55,15.84,.23,steel,15)
flush('05 | Ceramic vanes • piston packs • grilles')
for i in range(8):
 a=(i+.5)*pi/4
 for j in [-1,1]:
  for k in range(48):
   y=15+k*.67;z=7.95-(y-31)*.32
   box(j*(3.25+k*.052),y,z,1.8,.58,.13,C([grey,steel,ice]))
   box(j*(1.55+k*.01),y,z-1.05,.12,.64,.14,C([dark,grey,amber]))
   if k%4==0:box(j*(3+k*.054),y,z+.18,.4,.45,.32,steel)
  rod((j*2,15,12),(j*3.1,47,1.76),.2,rust)
 a=i*pi/4
 for k in range(140):
  y=U(19,46);x=C([-1,1])*U(2.4,y*.18);h=U(5,10)
  box(x,y,-6+h/2,1.1,1.3,h,steel)
  box(x,y,h-6,.62,.56,.67,grey)
  box(x,y+.67,h-6.3,.55,.04,.063,C([amber,blue,dark]))
 for j in [-1,1]:
  for k in range(17):
   y=19+1.6*k
   box(j*2.35,y,2.15,.42,.4,4.7,steel)
   box(j*2.35,y,4.6,.6,.55,.15,amber)
  box(j*2.35,32,4,.34,27,.56,dark)
for i in range(360):
 a=i*tau/360
 box(0,49.6,-1,.76,1,2.7,C([grey,steel]))
 if i%3==0:box(0,49,.36,.19,.3,.2,amber)
 for j in range(3):
  y=U(52,105)
  if min(a,tau-a)<.05:continue
  h=U(.16,1.46)
  box(0,y,h*.5,1.1,1.5,h,steel);box(0,y,h,1.15,1.6,.13,ice)
  box(0,y+.76,h*.7,.9,.03,.09,C([amber,blue,dark]))
flush('06 | Refinery • intake galleries')
a=0
for j in [-1,1]:
 for k in range(240):
  y=20+k*.4
  box(j*1.81,y,1.57,.18,.39,.066,ice)
  if k%6==0:
   box(j*1.79,y,1.71,.075,.09,.43,steel);box(j*1.79,y,1.93,.085,.1,.06,amber)
   box(j*1.52,y,1.23,.035,1.4,.013,ice)
  if k%18==0:
   box(j*1.91,y,2.37,.062,.1,2.9,dark)
   rod((j*1.91,y,3.8),(j*1.25,y,4.05),.04,steel)
   box(j*1.29,y,4,.22,.12,.05,white)
  if k%3==0:box(j*.47,y,1.23,.26,1.21,.009,steel)
 for x in [1.32,1.37]:box(x*j,66,1.231,.021,92,.012,rust)
 for k in range(30):box(j*1.33,19+k*4,-2,.4,.62,6,grey)
for k in range(46):box(0,20+k*2,1.23,2.98,.03,.014,dark)
flush('07 | Runway luminaires')
a=0
box(0,95,1,3.8,160,.45,steel)
for j in [-1,1]:box(j*1.82,95,1.35,.15,160,.38,grey)
flush('03 | Viaduct')
box(0,0,1.57,.82,1.8,.57,rust)
for j in [-1,1]:box(j*.3,.91,1.49,.14,.02,.055,red)
for j in [-1,1]:
 for k in range(6):
  y=-.72+k*.285
  rod((j*.29,y,1.39),(j*.49,y,1.39),.148,dark,16)
  rod((j*.49,y,1.39),(j*.5,y,1.39),.088,grey,16)
  box(j*.42,y,1.69,.13,.24,.18,grey)
  box(j*.49,y,1.69,.02,.1,.022,amber)
 box(j*.32,.94,1.49,.18,.06,.12,dark)
 box(j*.32,.98,1.49,.12,.02,.052,red)
 box(j*.38,.86,1.81,.06,.13,.06,amber)
 rod((j*.39,.73,1.7),(j*.39,.73,2.24),.009,dark)
box(0,0,1.85,.78,1.7,.12,steel)
box(0,-.52,2,.75,.53,.24,rust)
for k in range(10):box(0,.919,1.58+k*.026,.41,.035,.015,dark)
for k in range(8):box(0,.74-k*.13,1.94,.66,.08,.08,grey)
truck=flush('04 | Crawler')
key(truck,'location',1,(0,-91,0));key(truck,'location',120,(0,-58,0))
b.ops.object.light_add(type='SUN',rotation=(.95,-.6,-.3));sun=b.context.object;sun.data.energy=4;sun.data.color=(1,.68,.44)
for start,end,lens,A,B in [(1,120,24,((-.65,-97,2.18),(0,-79,3.3)),((.45,-65,2.55),(0,-46,3.54))),(121,240,23,((-12,-33,14),(0,-14,16)),((6,-35,23),(0,-8,19.3))),(241,432,65,((-45,-171,43),(-16,0,15)),((-65,-234,52),(-24,0,16)))]:
 b.ops.object.camera_add();cam=b.context.object;cam.data.lens=lens;cam.data.clip_end=1600
 for t,(pos,target) in [(start,A),(end,B)]:
  key(cam,'location',t,pos);key(cam,'rotation_euler',t,(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler())
 s.timeline_markers.new(str(start),frame=start).camera=cam
 if start==1:s.camera=cam
s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.63,.72,.82,1)
sun.data.energy=1.24;sun.rotation_euler=(1.34,-.87,-1.23);sun.data.angle=.42;sun.data.color=(.88,.94,1)
s.view_settings.exposure=-.27
r.film_transparent=True
s.cycles.samples=4
s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=False
s.render.use_persistent_data=True
for m in materials[:5]:
 nt=m.node_tree;P=nt.nodes.get('Principled BSDF')
 def node(n):return nt.nodes.new('ShaderNode'+n)
 def link(x,y):nt.links.new(x,y)
 tex=node('TexCoord');noise=node('TexNoise');noise.inputs['Scale'].default_value=3.4;noise.inputs['Detail'].default_value=5
 link(tex.outputs['Object'],noise.inputs[0])
 ramp=node('ValToRGB')
 for el,u,z in zip(ramp.color_ramp.elements,[.31,.68],[.21,1.35]):
  el.position=u;el.color=(*[x*z for x in m.diffuse_color[:3]],1)
 link(noise.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],P.inputs[0])
 bump=node('Bump');bump.inputs['Strength'].default_value=.26;bump.inputs['Distance'].default_value=.025
 link(noise.outputs[0],bump.inputs['Height']);link(bump.outputs[0],P.inputs['Normal'])
 P.inputs['Metallic'].default_value=.36 if m!=materials[ice] else 0
for i in range(3):
 a=i*tau/3
 b.ops.object.light_add(type='POINT',location=pt(0,11,26))
 l=b.context.object.data;l.shadow_soft_size=3
 for t,E,col in [(1,0,(1,.16,.02)),(161,0,(1,.16,.02)),(229,2700,(1,.15,.01)),(283,4700,(1,.23,.02)),(291,62000,(.14,.72,1)),(311,19000,(.1,.66,1)),(432,15000,(.1,.59,1))]:
  key(l,'energy',t,E);key(l,'color',t,col)
a=0
# The plasma starts at the upper face of the matrix. It is tapered,
# with a white inner column and staggered strips inside a broader cyan edge.
lathe([(0,0),(10.7,0),(10.45,3),(9.14,17),(8.4,108),(0,108)],blue,128)
lathe([(0,-.015),(9.18,-.015),(9.06,7),(8.07,26),(7.9,110),(0,110)],white,112)
for k in range(210):
 a=k*tau/210
 z=U(1,29)
 rod((0,10.56,.12),(U(-.12,.12),U(8.62,9.03),U(63,112)),U(.018,.073),C([blue,white,blue]),5)
jet=flush('08 | Plasma')
jet.location.z=22.43
jet.hide_render=True
jet.keyframe_insert(data_path='hide_render',frame=285)
jet.hide_render=False
jet.keyframe_insert(data_path='hide_render',frame=286)
for t,h in [(285,.0001),(294,1),(432,1)]:key(jet,'scale',t,(1,1,h))
hero_parts=[o for o in s.objects if o.name[:2] in ('01','11','12')]
for x,y,z,k in [(-245,188,5,.53),(-196,228,4,.64),(-317,310,3,.45),(-358,428,1,.53),(-123,480,1,.48)]:
 for obj in hero_parts+[jet]:
  cp=obj.copy()
  cp.animation_data_clear()
  cp.hide_render=False
  cp.location=(x,y,z+(jet.location.z*k-.12 if obj==jet else 0))
  cp.scale=(k,k,k*2.4 if obj==jet else k)
  cp['distant']=True
  s.collection.objects.link(cp)
a=0
from mathutils.noise import fractal
for i in range(180):
 t=tau*i/180
 for j in range(18):
  def peak(u,k):
   X,Y=(115+k*12)*cos(u),(115+k*12)*sin(u)
   return (X,Y,-3+min(k/5,1)*(9+14*fractal(Vector((X*.035,Y*.035,1)),.9,2,5)))
  add([peak(t,j),peak(t,j+1),peak(t+tau/180,j+1),peak(t+tau/180,j)],[(0,1,2),(0,2,3)],ice)
flush('09 | Permafrost')

# add industrial rooftops and transfer conduits
random.seed(778)
for i in range(520):
 a=U(.057,tau-.057)
 y=U(51,103);h=U(.6,2.2);w=U(.45,1.3)
 box(0,y,h/2,w,2.4,h,steel)
 box(0,y,h+.01,w+.04,2.45,.07,grey)
 for k in range(3):
  box(U(-.12,.12),y-.7+k*.68,h+.14,.37,.45,.26,C([grey,steel,dark]))
  box(0,y+1.23,h-.14-k*.16,w*.74,.04,.055,C([dark,amber,dark,blue,steel]))
 if i%3==0:
  rod((0,y,h),(0,y,h+1.47),.087,dark,6)
  box(0,y,h+1.5,.075,.075,.075,red)
for i in range(32):
 a=(i+.5)*tau/32
 for j in [-1,1]:
  rod((j*.26,49,2.5),(j*.26,110,2.5),.16,steel)
 for k in range(16):
  y=50+3.9*k
  box(0,y,1.2,.26,.34,2.5,grey)
  box(0,y,2.38,1.24,.39,.45,dark)
  box(.52,y,2.65,.12,.19,.096,amber)
flush('10 | District heating • stacks • roof plant')
s.frame_set(1)
for marker in s.timeline_markers:
 if marker.camera:s.camera=marker.camera;s.frame_set(marker.frame);break
# Give each system a clear editing collection for review and downstream work.
groups={}
for title in ['00 | Snowfield','01 | Armoured saucer rim and crown','11 | Eight tapered load arms • anchor shoes • arched bays','02 | Locking arms','05 | Ceramic vanes • piston packs • grilles','12 | Circular matrix • perimeter armour','06 | Refinery • intake galleries','07 | Runway luminaires','03 | Viaduct','04 | Crawler','08 | Plasma','09 | Permafrost','10 | District heating • stacks • roof plant','CAM |']: 
 groups[title]=b.data.collections.new(title);s.collection.children.link(groups[title])
for ob in list(s.objects):
 name=ob.name
 if name.startswith('CAM') or ob.type=='CAMERA':group=groups['CAM |']
 elif ob.type=='LIGHT':group=groups['10 | District heating • stacks • roof plant']
 elif name.startswith('00'):group=groups['00 | Snowfield']
 elif name.startswith('01'):group=groups['01 | Armoured saucer rim and crown']
 elif name.startswith('11'):group=groups['11 | Eight tapered load arms • anchor shoes • arched bays']
 elif name.startswith('02'):group=groups['02 | Locking arms']
 elif name.startswith('05'):group=groups['05 | Ceramic vanes • piston packs • grilles']
 elif name.startswith('12'):group=groups['12 | Circular matrix • perimeter armour']
 elif name.startswith('06'):group=groups['06 | Refinery • intake galleries']
 elif name.startswith('07'):group=groups['07 | Runway luminaires']
 elif name.startswith('03'):group=groups['03 | Viaduct']
 elif name.startswith('04'):group=groups['04 | Crawler']
 elif name.startswith('08'):group=groups['08 | Plasma']
 elif name.startswith('09'):group=groups['09 | Permafrost']
 else:group=groups['10 | District heating • stacks • roof plant']
 for c in list(ob.users_collection):c.objects.unlink(ob)
 group.objects.link(ob)
if 'review' in sys.argv:
 for ob in s.objects:
  if ob.type=='MESH' and (ob.name[:2] not in ('01','02','05','11','12','00') and not ob.get('distant')):ob.hide_render=True
 for m in materials:
  n=m.node_tree.nodes.get('Principled BSDF')
  if n:
   for sock in [n.inputs['Normal'],n.inputs[0]]:
    for edge in list(sock.links):m.node_tree.links.remove(edge)
   n.inputs[0].default_value=(.45,.45,.45,1)
   n.inputs['Metallic'].default_value=0
   n.inputs['Emission Strength'].default_value=0
 for marker in list(s.timeline_markers):s.timeline_markers.remove(marker)
 if 'top' in sys.argv:pos,target,lens=(0,0,204),(0,0,0),25
 elif 'side' in sys.argv:pos,target,lens=(0,-178,12),(0,0,12),45
 elif 'crown' in sys.argv:pos,target,lens=(27,-51,39),(0,0,17),52
 else:pos,target,lens=(34,-147,91),(0,0,6),32
 b.ops.object.camera_add(location=pos);cam=b.context.object
 cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens;s.camera=cam
 r.film_transparent=False;r.resolution_percentage=65;s.cycles.samples=6
 s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.65,.65,.65,1);sun.data.energy=1.1;sun.data.color=(1,1,1)
 s.view_settings.exposure=0
 r.filepath=os.path.abspath('review/'+sys.argv[-1]+'.png')
 b.ops.render.render(write_still=True)
 sys.exit(0)

r.resolution_percentage=100
s.cycles.samples=8
s.cycles.device='GPU'
b.context.preferences.filepaths.save_version=0
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_perspective='CAMERA'
  area.spaces.active.overlay.show_overlays=False
  area.spaces.active.shading.color_type='MATERIAL'

b.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.environ.get('ENGINE_BLEND','Ignition.blend')))
