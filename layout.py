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
ring(64,-3,3,ice,50);ring(800,-4,4,ice,63,160);ring(50,-6,6,grey,49);ring(49,-7,1,dark)
ring(16,-6,19,steel);ring(17,12,1,grey);ring(15,13,5,dark,10);ring(16,16,1,grey,10);ring(16.2,17.4,.6,steel,10);ring(13,18,5,steel,10)
for i in range(8):
 a=(i+.5)*pi/4
 box(0,31,2,9,35,9,grey,-.32,1.65)
 box(0,31,6.6,4,35,.3,dark,-.32,1.5)
 for j in [-1,1]:
  for k in range(11):
   y=16+k*3
   box(j*(3.25+k*.23),y,7.2-(y-31)*.32,2.1,2.93,1.4,C([grey,steel,grey]),-.32)
 a=i*pi/4
 for j in range(16):
  t=(j+.5)*pi/16
  rod((6*cos(t-.101),18,2+8*sin(t-.101)),(6*cos(t+.101),18,2+8*sin(t+.101)),2,steel,6)
flush('01 | Foundation')
for i in range(16):
 a=i*tau/16
 box(0,12,21,4.4,2.3,5.5,grey)
 box(0,17,14.6,2.6,6,1.6,steel)
 for j in [-1,1]:
  rod((j,15,12),(j,19.5,14.6),.42,grey)
  rod((j*2,13,18),(j,13.8,22),.23,steel)
flush('02 | Locking arms')
a=0
box(0,95,1,3.8,160,.45,steel)
for j in [-1,1]:box(j*1.82,95,1.35,.15,160,.38,grey)
flush('03 | Viaduct')
box(0,0,1.57,.82,1.8,.57,rust)
for j in [-1,1]:box(j*.3,.91,1.49,.14,.02,.055,red)
truck=flush('04 | Crawler')
key(truck,'location',1,(0,-91,0));key(truck,'location',120,(0,-58,0))
b.ops.object.light_add(type='SUN',rotation=(.95,-.6,-.3));sun=b.context.object;sun.data.energy=4;sun.data.color=(1,.68,.44)
for start,end,lens,A,B in [(1,120,24,((-.65,-95,2),(0,-79,3.8)),((.45,-62,2.35),(0,-46,5.2))),(121,240,35,((-12,-33,14),(0,-14,16)),((8,-29,20),(0,-13,21))),(241,432,65,((-54,-160,44),(-12,0,15)),((-76,-203,55),(-18,0,16)))]:
 b.ops.object.camera_add();cam=b.context.object;cam.data.lens=lens;cam.data.clip_end=1600
 for t,(pos,target) in [(start,A),(end,B)]:
  key(cam,'location',t,pos);key(cam,'rotation_euler',t,(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler())
 s.timeline_markers.new(str(start),frame=start).camera=cam
 if start==1:s.camera=cam
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('layout.blend'))
