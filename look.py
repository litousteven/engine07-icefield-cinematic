s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.24,.39,.61,1)
sun.data.energy=2.2;sun.rotation_euler=(1.34,-.87,-1.23);sun.data.angle=.045
s.view_settings.exposure=-1.05
r.film_transparent=True
s.cycles.samples=4
s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=False
r.use_persistent_data=True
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
ring(9.8,0,85,white,0,80)
for k in range(130):
 a=k*tau/130
 box(0,U(9.84,10.07),39,U(.03,.52),.08,80,C([white,blue,blue]))
jet=flush('08 | Plasma')
jet.location.z=20
for t,h in [(1,.0001),(285,.0001),(294,1),(432,1)]:key(jet,'scale',t,(1,1,h))
for x,y in [(-222,208),(-280,455),(-115,380),(42,322)]:
 for obj in list(s.objects):
  if obj.name[:2] in ['01','02','08']:
   cp=obj.copy();cp.animation_data_clear();cp.location=(x,y,0);cp.scale=(.63,.63,2 if obj==jet else .7);s.collection.objects.link(cp)
a=0
from mathutils.noise import fractal
for i in range(180):
 t=tau*i/180
 for j in range(18):
  def peak(u,k):
   X,Y=(115+k*12)*cos(u),(115+k*12)*sin(u)
   return (X,Y,-3+min(k/5,1)*(14+21*fractal(Vector((X*.035,Y*.035,1)),.9,2,5)))
  add([peak(t,j),peak(t,j+1),peak(t+tau/180,j+1),peak(t+tau/180,j)],[(0,1,2),(0,2,3)],ice)
flush('09 | Permafrost')
