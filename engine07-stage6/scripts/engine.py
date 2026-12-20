import bpy as b,sys,os,math,random
from math import sin,cos,pi,tau
from mathutils import Vector as V,Matrix as M
from collections import defaultdict
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['clay']
mode=arg[0];pilot=mode=='pilot';color=mode=='paint'
is_study = mode.startswith('study')
is_probe = mode in ('test', 'probe')
scene_dir = os.path.join(root, 'work', 'scenes') if is_probe else os.path.join(root, 'scenes')
if not is_study:
 os.makedirs(scene_dir, exist_ok=True)
render_dir = os.path.join(root, 'work', 'studies') if is_study or is_probe else os.path.join(root, 'renders')

D=tau/7
study=mode.startswith('study')
degrees=float(mode[5:]) if study else 20
pitch=math.radians(degrees)
def fall(r):
 return .77-max(0,r-13.1)*math.tan(pitch)
def surface(x,y):return fall(math.hypot(x,y))
gate=fall(16.9)
def mounted(a,x,y):
 # rigid tangent plane at the centre of a subsystem
 global R,T
 yaw=math.atan2(y,x)
 R=M.Rotation(a+yaw,3,'Z')@M.Rotation(pitch,3,'Y')@M.Rotation(-yaw,3,'Z')
 T=M.Rotation(a,3,'Z')@V((x,y,10.48+surface(x,y)))-R@V((x,y,10.48))
def fit_point(q):
 x,y,z=q;r=math.hypot(x,y)
 if C.startswith(('40 ','41 ','50 ','51 ')):return V((x*.856,y*.856,16.17+(z-17.82)*.84))
 if C.startswith('10 '):
  m=min(1,max(0,(z-13.6)/4.22))
  return V((x*(1-.144*m),y*(1-.144*m),z-1.65*m))
 if not C.startswith('20 '):return q
 key=section.split()[0]
 if key in ('04','05'):
  # Reduce door clear width while keeping the frame upright.
  return V((x,y,z+gate))
 elif key in ('06C','07','10','11','11B'):dz=.77*max(0,min(1,(13.53-z)/2.67))
 elif key=='14':
  # Follow shoulder and meet the upper chord at the tangent point.
  u=min(1,max(0,(r-18.38)/4.2))
  dz=(1-u)*fall(r)+u*(7.6+(fall(18.38)+1.15)*.64-10.48)
 elif key in ('01','02','03','06','06B','08C','12'):
  dz=fall(r) if z>=9.35 else gate*min(1,max(0,(r-10)/5.6))
 else:dz=0
 return V((x,y,z+dz))
groups={}; parts={}
def zone(name,a=0,slope=0,x=0,y=0,z=0):
 global R,T,C
 C=name
 R=M.Rotation(a,3,'Z')@M.Rotation(slope,3,'Y')
 T=M.Rotation(a,3,'Z')@V((x,y,z))
def part(name):
 global P,section
 section=name
 P=parts.setdefault((C,name),([],[],[]))
def geo(v,f,m):
 vs,fs,ms=P;k=len(vs)
 vs.extend(fit_point(T+R@V(p)) for p in v)
 fs.extend(tuple(i+k for i in q) for q in f);ms.extend([m]*len(f))
def bridge(a,b,m):
 n=len(a)
 geo(a+b,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
def box(x,y,z,l,w,h,m=1,c=0,t=1):
 u=w/2;v=h/2
 q=[(-u+c,-v),(u-c,-v),(u,-v+c),(u,v-c),(u-c,v),(-u+c,v),(-u,v-c),(-u,-v+c)] if c else [(-u,-v),(u,-v),(u,v),(-u,v)]
 bridge(*[[(x+s*l/2,y+j*(t if s>0 else 1),z+k) for j,k in q] for s in (-1,1)],m)
def plate(q,z,h,m=1):
 bridge(*[[(x,y,k) for x,y in q] for k in (z,z+h)],m)
def beam(a,b,w,h=None,m=0,n=12):
 a,b=V(a),V(b);d=(b-a).normalized();u=d.cross(V((0,0,1)) if abs(d.z)<.98 else V((0,1,0))).normalized();v=d.cross(u)
 q=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)] if h else [(w*cos(tau*i/n),w*sin(tau*i/n)) for i in range(n)]
 bridge(*[[p+u*x+v*y for x,y in q] for p in (a,b)],m)
def pin(x,y,z,r,h,m=2,n=16):beam((x,y,z),(x,y,z+h),r,None,m,n)
def pipe(ps,r,m=3):
 for a,b in zip(ps,ps[1:]):
  beam(a,b,r,None,m)
  d=(V(b)-V(a)).normalized()
  for p in (a,b):beam(V(p)-d*r*.35,V(p)+d*r*.35,r*1.3,None,2)
def ram(a,b,r):
 a,b=V(a),V(b);d=b-a
 beam(a,b,r*.56,None,2);beam(a,a+d*.66,r,None,1)
 for f in (.07,.59,.67):beam(a+d*f,a+d*(f+.04),r*1.18,None,0)
 for p in (a,b):
  x,y,z=p;box(x,y,z,r*2,r*2.3,r*2.2,0,r*.4)
  beam((x,y-r*1.5,z),(x,y+r*1.5,z),r*.72,None,2)
def ring(r,u,z,h,m=0,w=tau,a=0,n=96,dr=0):
 v=[];f=[]
 for i in range(n+1):
  t=a+w*(i/n-.5)
  for x,k in [(r,z),(u,z),(u+dr,z+h),(r+dr,z+h)]:v.append((x*cos(t),x*sin(t),k))
  if i:
   for j in range(4):
    k=4*i+j;l=4*i+(j+1)%4;f.append((k-4,k,l,l-4))
 geo(v,f+[(0,1,2,3),(-1+4*n+4,4*n+2,4*n+1,4*n)],m)
# Stage II. Closed section members, local radial frame X outwards.
def hull(sections,m=1):
 n=len(sections[0]);N=len(sections)
 f=[tuple(reversed(range(n))),tuple(range((N-1)*n,N*n))]
 for i in range(0,(N-1)*n,n):
  for j in range(n):
   p=i+j;q=i+(j+1)%n;f.append((p,q,q+n,p+n))
 geo(sum(sections,[]),f,m)
def panel(q,z,h,m=1):
 if sum(x*v-y*u for (x,y),(u,v) in zip(q,q[1:]+q[:1]))<0:q=q[::-1]
 plate(q,z,h,m)
def cheek(q,y,w,m=1):
 if sum(x*v-z*u for (x,z),(u,v) in zip(q,q[1:]+q[:1]))>0:q=q[::-1]
 bridge(*[[(x,k,z) for x,z in q] for k in (y-w/2,y+w/2)],m)
def axle(x,y,z,r,width,m=2):
 beam((x,y-width/2,z),(x,y+width/2,z),r,None,m,16)
def strut(a,b,r):
 a,b=V(a),V(b);d=b-a
 beam(a,b,r*.55,None,2,16)
 beam(a+d*.06,a+d*.68,r,None,1,16)
 for t in (.06,.14,.63,.68):beam(a+t*d,a+(t+.032)*d,1.15*r,None,0,16)
def cham(x,w,bot,top,c=.12,y=0):
 return [(x,y+u,h) for u,h in [(-w+c,bot),(w-c,bot),(w,bot+c),(w,top-c),(w-c,top),(-w+c,top),(-w,top-c),(-w,bot+c)]]
def taper(rows,m=1,c=.09):hull([cham(x,w,b,t,c) for x,w,b,t in rows],m)
def leg(i):
 a=-pi/2+i*D;name='30 Arm %02d'%i
 zone(name,a)
 # a flared saddle, neck, arched underside and toe
 def shoulder(x):return 10.48+fall(x)
 h=shoulder(18.38)
 stations=[(13.75,3.88,shoulder(13.75),7.35),(16.6,3.72,shoulder(16.6),6.92+gate*.68),
  (18.38,3.32,h,h-3.06),(20.1,2.98,h-.73,h-3.91),
  (24.3,2.84,6.82+(h-9.33)*.41,3.76+(h-9.33)*.41),
  (28.1,2.96,4.98,1.94),(30.35,3.16,4.01,1.43),(33.76,3.36,2.86,1.36)]
 def interp(x,j):
  for p,q in zip(stations,stations[1:]):
   if x<=q[0]:return p[j]+(q[j]-p[j])*(x-p[0])/(q[0]-p[0])
  return stations[-1][j]
 W=lambda x:interp(x,1)
 Z=lambda x:interp(x,2)
 B=lambda x:interp(x,3)
 part('01 Spine / torsion box')
 taper([(x,w*.51,b+.09,t-.08) for x,w,t,b in stations],0,.19)
 part('02 Continuous belly')
 taper([(x,w-.27,b,b+.34) for x,w,t,b in stations],2,.08)
 part('03 Mantle / transition')
 taper([(x,w,t-.32,t) for x,w,t,b in stations],1,.071)
 for s in (-1,1):
  def pt(x,inset,f):return (x,s*(W(x)-inset),B(x)+(Z(x)-B(x))*f)
  def rail(xs,inset,f,w,h,m):
   hull([cham(x,w/2,z-h/2,z+h/2,min(w,h)*.19,y) for x,y,z in [pt(k,inset,f) for k in xs]],m)
  xs=[r[0] for r in stations]
  part('04 Side chords '+str(s))
  for f,o,w,h,m in [(.886,.24,.49,.32,2),(.112,.32,.49,.33,0),(.51,.43,.46,.185,2),(.9,.008,.11,.144,4),(.09,.081,.12,.18,1)]:
   rail(xs,o,f,w,h,m)
  part('05 Inner trunk '+str(s))
  for f,o,r in [(.22,.83,.118),(.34,.94,.11),(.66,.94,.18),(.78,.85,.064)]:
   pipe([pt(x,o,f) for x in xs],r,3 if f<.5 else 2)
  for k,x in enumerate([17.23,20.0,26.78,30.2]):
   part('06 Bulkhead %s.%d'%(s,k))
   w=W(x);b=B(x);t=Z(x);d=.45 if k!=1 else .64
   cheek([(x-d,b+.3),(x-d*.64,t+.08),(x+d*.56,t-.02),(x+d,b+.12),(x+.18,b-.09),(x-.22,b-.09)],s*(w-.58),1.15,0)
   for e in (-1,1):beam(pt(x+e*d*.65,-.045,.04),pt(x+e*d*.47,-.045,.963),.147,.17,1)
   beam(pt(x,.022,.03),pt(x,.022,.963),d,.156,2)
   for f in (.168,.82):
    X,Y,H=pt(x,-.065,f);axle(X,Y,H,.178,.32,2);axle(X,Y+.148*s,H,.108,.106,1)
   box(x,s*(w-.5),t,.68,1.11,.18,1,.042)
  part('07 Root / return shelves '+str(s))
  for f in (.27,.49,.71):
   rail([16.38,17.23,18.38,19.94],.66,f,1.14,.115,1)
   for k in range(5):
    x=17.61+.44*k
    beam(pt(x,1.02,f-.17),pt(x,.21,f),.098,.107,2)
  for x in (17.81,19.23):
   axle(*pt(x,.41,.68),.13,.41,2)
   beam(pt(x,.39,.13),pt(x-.18,.31,.86),.19,.16,0)
   axle(*pt(x-.09,.24,.49),.173,.44,1)
  # window bands with bevelled corners around recessed trunk
  part('08 Hollow rails '+str(s))
  for l,r in [(20.31,22.09),(22.09,24.98),(24.98,26.49),(27.04,29.97)]:
   for f,g in [(.535,.84),(.146,.478)]:
    path=[(l+.17,f),(r-.2,f),(r,f+.06),(r,g-.06),(r-.21,g),(l+.19,g),(l,g-.06),(l,f+.06),(l+.17,f)]
    for u,v in zip(path,path[1:]):beam(pt(u[0],.54,u[1]),pt(v[0],.54,v[1]),.245,.096,1)
    for x in (l+.13,r-.13):
     beam(pt(x,1.14,f),pt(x,.46,f),.16,.122,2)
   for x in (l+.39,r-.41):
    beam(pt(x,1.1,.46),pt(x,.65,.19),.163,.19,1)
  part('09 Actuator / manifold '+str(s))
  for l,r in [(20.52,23.4),(23.7,26.45),(27.03,29.92)]:
   p=pt(l,.25,.35);q=pt(r,.25,.35);strut(p,q,.186)
   for x in (l,r):
    beam(pt(x,.25,.15),pt(x,.25,.5),.234,.2,0)
    axle(*pt(x,.25,.35),.182,.55,2)
    axle(*pt(x,-.04,.35),.108,.093,1)
   pipe([pt(l,.51,.79),pt(l+.27,.24,.734),pt(r-.3,.24,.734),pt(r,.51,.79)],.073)
  part('09B Distribution valve '+str(s))
  for x in (24.81,25.51):
   beam(pt(x,.16,.5),pt(x,.16,.85),.28,.29,2)
   axle(*pt(x,.21,.7),.246,.719,0)
   axle(*pt(x,-.167,.7),.177,.164,1)
   axle(*pt(x,-.261,.7),.092,.094,2)
  for f in (.56,.81):
   pipe([pt(24.48,.47,f),pt(24.65,.04,f),pt(25.8,.04,f),pt(26.12,.47,f)],.068)
  for x in (23.864,28.07):
   part('10 Bell crank '+str(s))
   p=pt(x,-.09,.52)
   if x>27:
    y=s*(W(x)-.02)
    cheek([(x-.62,Z(x-.62)-.44),(x+.62,Z(x+.62)-.44),(x+.24,p[2]-.19),(x-.26,p[2]-.19)],y,.25,1)
    for e in (-.45,.45):
     beam(pt(x+e,-.12,.85),p,.12,.132,0)
    strut(pt(x,-.08,.52),pt(x+1.267,.018,.18),.159)
    axle(*pt(x+1.267,.018,.18),.173,.435,1)
   for e,f in ([(-.66,.83),(.49,.17)] if x<27 else [(-.61,.18)]):
    q=pt(x+e,.02,f)
    beam(p,q,.17,.15,2);axle(*q,.14,.44,1)
   axle(*p,.207,.66,0);axle(*pt(x,-.436,.52),.127,.104,2)
   if x<27:beam(pt(x,-.06,.52),pt(x+.36,.14,.87),.19,.115,1)
  part('10B Lower sockets '+str(s))
  for idx,x in enumerate((20.96,22.68,24.02,25.63,27.68,29.03)):
   for k in range(3 if idx%2 else 2):
    p=x+k*.226
    beam(pt(p,.66,.177),pt(p,.61,.312),.156,.21,1)
   for f in (.179,.812):
    beam(pt(x-.13,.72,f),pt(x-.13,.07,f),.126,.156,2)
  part('10C Pipe saddles '+str(s))
  for x in (18.31,20.44,22.97,24.48,26.39,27.18,29.54):
   beam(pt(x,.79,.117),pt(x,.79,.887),.127,.203,0)
   for f,o,r in [(.22,.83,.151),(.66,.94,.224)]:
    beam(pt(x-.093,o,f),pt(x+.093,o,f),r,None,1)
   for f in (.45,.82):
    beam(pt(x,.21,f),pt(x,1.25,f),.109,.154,2)
  part('10D Crosshead '+str(s))
  for x in (26.28,29.67):
   for h in (.18,.81):axle(*pt(x,.065,h),.107,.553,2)
   for e in (-1,1):
    beam(pt(x+e*.064,-.097,.182),pt(x+.171+e*.064,-.097,.824),.093,.103,2)
   beam(pt(x,-.09,.516),pt(x+.29,-.09,.819),.199,.153,0)
  # Secondary cylinders sit outboard of the return lines, below the lip.
  part('10E Diagonal servos '+str(s))
  for x,dx in ((22.81,-.26),(26.05,-.126),(28.93,.184)):
   for h,dh in ((.81,-.266),(.182,.278)):
    p=pt(x,-.41,h);q=pt(x+dx,-.41,h+dh)
    part('10H Servo rods '+str(s))
    strut(p,q,.107)
    part('10E Diagonal servos '+str(s))
    for X,F in ((x,h),(x+dx,h+dh)):
     axle(*pt(X,-.209,F),.117,.657,0)
     axle(*pt(X,-.549,F),.083,.084,2)
     beam(pt(X,.285,F),pt(X,.034,F),.23,.237,1)
  part('10F Service hatch '+str(s))
  for x in (22.71,24.79,25.83,28.87):
   u=x-.223;v=x+.223
   for h in (.527,.829):
    beam(pt(u,.31,h),pt(v,.31,h),.223,.107,0)
   for k in (u,v):
    beam(pt(k,.341,.533),pt(k,.341,.816),.122,.134,1)
   beam(pt(x,.429,.54),pt(x,.429,.81),.321,.213,2)
   for h in (.621,.683,.745):
    beam(pt(u+.065,.293,h),pt(v-.065,.293,h),.096,.055,1)
   pin(*pt(u,.213,.569),.064,.324,2)
  part('10G Return header '+str(s))
  for x0,x1 in [(20.37,22.63),(22.7,26.31),(27.18,29.82)]:
   pipe([pt(x0,.64,.143),pt(x0+.21,.507,.08),pt(x1-.2,.507,.08),pt(x1,.62,.176)],.064,3)
   for x in (x0+.32,x1-.31):
    beam(pt(x-.056,.507,.08),pt(x+.056,.507,.08),.098,None,2)
    beam(pt(x,.32,.122),pt(x,.524,.122),.131,.167,0)
  part('11 Toe trunnion '+str(s))
  beam(pt(30.32,.4,.14),pt(31.87,.4,.8),.51,.41,0)
  beam(pt(30.32,.4,.83),pt(31.87,.4,.26),.28,.29,1)
  axle(*pt(31.21,.31,.47),.41,.93,2);axle(*pt(31.21,-.19,.47),.26,.18,1)
  for x in (32.21,33.04):beam(pt(x,.46,.12),pt(x,.46,.91),.45,.64,1)
 # Each tray follows the local chord; dimensions are measured along the deck.
 for j,(p,q) in enumerate(zip(stations,stations[1:])):
  x,w,z,_=p;X,W2,H,_=q;l=math.hypot(X-x,H-z)
  zone(name,a,math.atan2(z-H,X-x),x,0,z)
  part('12 Skin / %d'%j)
  def path(points,width,thick,mat):
   for u,v in zip(points,points[1:]):beam(u,v,width,thick,mat)
  for s in (-1,1):
   def tile(poly,h,d,m):panel([(u,v*s) for u,v in poly],h,d,m)
   def trace(points,h,width,thick,m=1):path([(u,s*v,h) for u,v in points],width,thick,m)
   def lock(u,v,h,r):
    pin(u,v*s,h-.04,r,.089,0,12);pin(u,v*s,h+.043,.67*r,.063,2,6)
   # notched rails with an exposed grating between cheek and edge
   tile([(.023,.051),(.023,w-.12),(.48*l,(w+W2)*.5-.12),(.63*l,W2-.47),(l-.026,W2-.47),(l-.026,.051)],-.023,.147,1)
   trace([(.04,w-.147),(.48*l,(w+W2)*.5-.147),(.64*l,W2-.49),(l-.04,W2-.49)],.161,.131,.134,2)
   trace([(.63*l,W2-.085),(l-.04,W2-.085)],.094,.132,.185,1)
   for k in range(8):box(l*(.646+.044*k),s*(W2-.278),.09,l*.022,.398,.194,0)
   if j<3:
    tile([(.05,1.1),(.05,w-.41),(.44*l,W2-.35),(.75*l,1.89),(.99*l,1.79),(.99*l,1.21),(.39*l,1.21)],.116,.123,2)
    trace([(.08,w-.46),(.46*l,1.68),(.9*l,1.68)],.287,.21,.14)
    for k in range(3):box(.19*l+k*.17,1.44*s,.282,.097,.42,.142,0)
    lock(.21,w-.72,.234,.125)
   if j==3:
    part('13 Forked carrier '+str(s))
    tile([(.012,.91),(.012,2.32),(.75,2.24),(1.5,1.74),(l-.71,1.74),(l-.21,1.19),(l-.21,.91)],.112,.207,2)
    trace([(.15,2.19),(1.38,1.54),(l-.93,1.54),(l-.33,1.04)],.361,.204,.139)
    for k in range(2):
     trace([(.96,2.6-k*.19),(1.73,2.13-k*.19),(2.82,2.13-k*.19),(3.43,1.78-k*.19)],.164,.094,.128,2)
    for u in (.57,1.66,2.49,3.62):
     box(u,s*1.143,.365,.388,.52,.176,1,.048)
     box(u,s*1.22,.482,.219,.32,.084,0)
    for k in range(5):box(.28+k*.124,1.86*s,.393,.064,.56,.168,1)
    part('14 Dorsal rails')
    box(l/2,.825*s,.336,l-.21,.17,.46,0,.058)
    pipe([(.086,.809*s,.22),(.35,.809*s,.651),(l-.35,.809*s,.651),(l-.086,.809*s,.22)],.096)
    for u in (.41,1.43,2.57,l-.41):
     box(u,s*.82,.577,.141,.392,.243,2,.067)
     lock(u,1.02,.446,.082)
   if j in (4,5):
    part('16 Diamond frame '+str(s))
    if j==4:
     pts=[(1.487,1.29),(1.53,1.49),(2.5,2.33),(l,1.31)]
     tile([(1.403,.64),(1.39,.92),(2.59,2.16),(l-.04,1.19),(l-.04,.36),(1.66,.36)],.121,.155,2)
     trace([(1.51,.71),(2.63,1.61),(l,.85)],.3,.165,.149)
     for k in range(3):
      box(1.79+k*.207,s*2.291,.18,.171,.321,.177,2,.031)
     trace([(1.42,2.55),(1.42,1.93),(1.78,1.44)],.171,.106,.128)
    else:
     pts=[(.0,1.31),(.94,.56),(1.21,.56)]
     tile([(.02,1.18),(.99,.44),(l-.07,.44),(l-.07,1.46),(1.53,1.46),(.53,1.97),(.02,1.97)],.116,.147,1)
     trace([(.0,.85),(.69,.34)],.293,.166,.151)
     trace([(.19,2.16),(.96,1.76),(l-.13,1.76)],.238,.148,.249,2)
    trace(pts,.353,.311,.304,1)
    for u,v in pts[1:-1]:
     pin(u,v*s,.128,.219,.406,2,10);lock(u,v,.515,.134)
    for u,v in zip(pts,pts[1:]):
     n=max(1,round(math.dist(u,v)/.32))
     for k in range(n):
      f=(k+.5)/n;lock(u[0]+(v[0]-u[0])*f,u[1]+(v[1]-u[1])*f,.498,.077)
   if j==6:
    part('18 Toe runner '+str(s))
    tile([(.021,.53),(.021,1.33),(.56,1.33),(.95,1.7),(l-.12,1.7),(l-.12,.66)],.11,.141,2)
    tile([(.12,2.07),(.71,1.86),(l-.44,1.86),(l-.44,2.66),(1.48,2.66)],.115,.12,1)
    trace([(.12,.77),(.66,1.02),(l-.14,1.02)],.278,.219,.149)
    trace([(.12,1.23),(.61,1.23),(1.1,1.55),(l-.19,1.55)],.284,.133,.091)
    for k in range(2):box(1.67+k*.94,s*2.25,.26,.73,.36,.091,2,.037)
  if j==0:
   part('12A Turret saddle')
   taper([(0,.78,.113,.75),(.93,.97,.11,.91),(1.89,1.05,.11,.46),(l,.82,.11,.39)],1)
   for s in (-1,1):
    cheek([(.11,.26),(.27,.87),(.73,1.02),(2.36,.37),(2.36,.21)],s*.61,.143,2)
   for k in range(8):box(l-.86+k*.11,0,.46,.063,1.34,.182,0)
  if j in (1,2):
   part('12B Coupling '+str(j))
   box(l/2,0,.232,l-.04,1.86,.239,0,.073)
   for s in (-1,1):
    box(l/2,s*.731,.42,l-.1,.315,.332,1,.075)
    for k in range(4):box(.25+k*.37,.731*s,.579,.131,.4,.134,2)
   for k in range(6):box(.15+k*(l-.3)/5,0,.434,.119,1.2,.214,2)
   box(l/2,0,.563,l,.262,.182,1,.039)
  if j==3:
   part('14B Recessed spine')
   box(l/2,0,.173,l,1.47,.133,0,.032)
   for s in (-1,1):
    beam((.11,s*.32,.277),(l-.11,s*.32,.277),.104,None,2)
   for k in range(7):
    u=.33+k*(l-.66)/6
    box(u,0,.365,.247,1.26,.227,1,.046)
    for s in (-1,1):pin(u,.451*s,.46,.079,.106,2,6)
   box(l/2,0,.49,l-.29,.21,.154,2,.042)
  if j==4:
   part('15 Transverse coolers')
   for y in (-1.73,-.64,.64,1.73):box(.644,y,.156,1.074,.321,.213,0,.039)
   box(.642,0,.327,1.242,4.46,.224,0,.072)
   for s in (-1,1):
    for k in range(7):box(.651,s*(.66+.208*k),.547,1.21,.108,.298,1,.033)
    box(.67,2.147*s,.496,.73,.61,.243,2,.048)
    for k in (-1,1):pin(.67+k*.211,2.147*s,.59,.081,.114,1,8)
   box(.65,0,.46,1.286,.96,.319,2,.086)
   for k in range(5):box(.16+k*.244,0,.648,.101,.71,.167,1)
   part('17 Recessed instrument')
   box(2.42,0,.173,2.19,.818,.119,0)
   for s in (-1,1):box(2.44,.414*s,.356,2.19,.139,.488,1,.046)
   for k in range(4):
    box(1.67+k*.431,0,.334,.29,.51,.254,2,.063)
    pin(1.67+k*.431,0,.458,.096,.097,0,10)
   box(3.46,0,.391,.413,1.215,.414,2,.079)
   box(3.46,0,.627,.158,1.15,.097,4)
  if j==5:
   part('17B Lock bridge')
   for s in (-1,1):
    box(1.39,.513*s,.389,1.29,.38,.56,2,.067)
    axle(1.11,.613*s,.584,.154,.452,1)
   box(1.12,0,.724,.615,1.39,.178,1,.059)
   pin(1.11,0,.798,.148,.103,6,10)
   box(1.81,0,.394,.297,.811,.271,0,.063)
   for s in (-1,1):pin(1.81,.249*s,.524,.105,.063,5)
  if j==6:
   taper([(.01,.423,.12,.487),(1.43,.311,.12,.309),(l,.276,.12,.28)],1,.045)

 zone(name,a);part('19 Foot / locks')
 taper([(31.93,2.73,1.52,2.79),(33.43,3.43,1.55,3.06),(35.43,3.47,1.97,2.79)],1,.21)
 for s in (-1,1):
  box(34.48,1.97*s,2.91,1.77,2.81,.43,1,.104)
  for k in range(6):box(33.86+k*.233,1.98*s,3.17,.126,2.21,.153,2)
  beam((32.5,.72*s,3.62),(34.88,.35*s,3.11),.214,.21,2)
 pin(34.84,0,2.66,.45,.56,2);pin(34.84,0,3.21,.29,.11,1,8)

def deck(i):
 a=-pi/2+i*D;name='20 Gallery %02d'%i
 zone(name,a+D/2);part('01 Undercroft')
 ring(8,15.95,6.94,.44,0,D-.004,0,18)
 ring(14.55,16.17,7.33,.29,2,D-.006,0,18)
 ring(8,13.1,9.94,.54,1,D-.004,0,18)
 ring(13.1,13.53,9.94,.54,1,D-.004,0,18)
 ring(15.89,16.68,9.91,.57,1,D-.004,0,18)
 ring(13.51,15.92,9.94,.53,2,.211,0,6)
 for s in (-1,1):
  part('02 Cantilever '+str(s))
  ring(13.49,15.93,9.94,.53,1,.21,.341*s,7)
  for y in (1.57,3.65):
   cheek([(10.52,7.21),(15.94,7.21),(16.66,9.96),(10.52,10.1)],s*y,.26,0)
   beam((12,y*s,7.42),(16.37,y*s,9.98),.41,.43,2)
  for k in range(3):pipe([(11,2.18*s,7.92+k*.68),(14.13,2.18*s,7.92+k*.68),(14.62,3.41*s,7.92+k*.68),(14.62,3.75*s,7.92+k*.68)],.138)
  for k in range(6):box(15.32,2*s,7.61+.391*k,.31,.83,.105,2)
  for u in (1.63,2.39):pin(15.32,s*u,7.37,.071,2.72,1)
  part('03 Grate and fascia '+str(s))
  for y in (1.52,3.48):
   box(14.57,s*y,10.44,2.66,.16,.24,1)
  for k in range(4):box(13.51+.224*k,2.51*s,10.36,.091,1.88,.22,2)
  panel([(15.51,s*1.67),(17.21,s*1.67),(17.02,s*2.61),(16.42,s*3.63),(15.51,s*3.63)],10.18,.43,1)
  cheek([(15.82,7.17),(16.48,7.48),(17.05,10.32),(15.73,10.32)],2.85*s,.66,0)
  beam((16.44,2.93*s,7.23),(17.14,2.93*s,10.56),.58,.25,1)
  for y in (2.24,3.46):beam((16.16,y*s,7.55),(16.65,y*s,9.96),.129,.199,2)
 zone(name,a+D/2,x=-.137)
 part('04 Recessed gate')
 box(15.79,0,8.68,1.813,2.52,2.83,0,.243)
 for s in (-1,1):
  part('05 Door '+str(s))
  box(16.733,s*.562,8.62,.176,1.069,2.46,2,.073)
  for y in (.076,1.092):box(16.88,y*s,8.61,.227,.11,2.51,1)
  for h in (7.51,8.23,9.74):box(16.883,s*.571,h,.22,.988,.135,1)
  beam((16.92,.096*s,9.68),(16.92,1.041*s,8.31),.16,.2,1)
  for k in range(5):
   y=.18+.167*k
   beam((16.834,y*s,8.29),(16.834,(y-.1)*s,9.566-y*1.23),.091,.069,0)
  for h in (7.81,9.19):pin(16.98,1.093*s,h,.105,.41)
  beam((16.91,s*.21,8.01),(17.084,s*.21,8.01),.107,None,0,8)
  cheek([(16.21,7.28),(16.8,7.56),(16.82,9.53),(16.42,10.03),(15.96,9.95),(15.96,7.31)],s*1.384,.39,2)
  for k in range(8):box(16.836,1.393*s,7.897+.18*k,.157,.296,.076,1)
 zone(name,a+D/2)
 part('06 Ribbed canopy')
 for k in range(-4,5):
  cheek([(16.37,9.87),(17.32,9.87),(16.98,10.43),(16.37,10.43)],k*.312,.283,1)
 for y in (-.92,.92):pin(16.33,y,10.44,.272,.13,2,12)
 for k in range(2+i%3):
  y=(k-(1+i%3)*.5)*.32
  pipe([(11.03,y,10.2),(11.68,y,10.83),(15.41,y,10.83),(15.85,y,10.27)],.104)
 for x in (12.51,14.76):box(x,0,10.74,.19,1.51,.46,2,.063)
 part('06 Crown access')
 for s in (-1,1):
  box(12.765,.813*s,10.635,.635,.129,.422,2,.048)
  box(14.647,.813*s,10.635,3.145,.129,.422,2,.048)
  for k in range(7):
   x=12.7+k*.456
   beam((x,s*.828,10.739),(x+.273,s*.828,10.886),.141,.116,1)
 for x in (13.39,15.44):
  box(x,0,10.873,.344,1.645,.198,1,.06)
  for y in (-.61,.61):pin(x,y,10.941,.106,.131,0,6)
 for k in range(6):box(15.76+k*.167,0,10.594,.09,1.338,.226,2)
 part('06B Underslung walkway')
 ring(12.19,15.81,6.71,.24,2,D-.02,0,16)
 for s in (-1,1):
  for y in (1.65,3.46,5.1):
   cheek([(11.25,6.94),(12.73,6.34),(15.31,6.6),(16.03,7.1)],s*y,.24,0)
  for y in (.71,1.16):
   pipe([(11.23,y*s,7.13),(12.61,y*s,6.51),(15.12,y*s,6.51),(15.66,y*s,7.21)],.129)
 part('06C Upper baffle')
 ring(9.3,11.58,12.26,.97,1,D-.009,0,16,dr=-.98)
 ring(10.55,11.38,12.48,.105,2,D-.009,0,16,dr=-.096)
 for k in range(-8,9):
  zone(name,a+D/2+k*.032)
  beam((10.58,0,10.59),(10.97,0,12.35),.103,.23,2)
  if k%4==0:beam((11.59,0,12.29),(10.58,0,13.235),.098,.135,2)
 zone(name,a+D/2)
 part('07 Service recess')
 for s in (-1,1):
  beam((10.62,1.66*s,10.34),(10.16,1.38*s,12.98),.224,.32,2)
  for k in range(4):
   y=(1.9+.45*k)*s
   beam((11.06,y,10.39),(10.17,y,12.81),.17,.33,0)
 for s in (-1,1):box(10.19,s*1.536,11.539,.375,.179,2.13,0,.039)
 for k in range(6):box(10.05,0,10.66+.33*k,.42,3.17,.119,2)
 for s in (-1,1):
  part('08 Apron cylinder '+str(s))
  p=(13.98,s*4.02,11.63);q=(16.89,1.973*s,11.678)
  def anchor(t):return (t[0],t[1],t[2]+surface(*t[:2]))
  part('08A Rod '+str(s))
  strut(anchor(q),anchor(p),.253)
  part('08 Apron cylinder '+str(s))
  for x,y,z in (p,q):
   # anchor pivots stay horizontal
   zone(name,a+D/2,z=surface(x,y))
   foot=.43*math.tan(pitch)
   cheek([(x-.44,10.38+foot),(x+.44,10.38-foot),(x+.44,10.79),(x-.44,10.79)],y,.85,2)
   box(x,y,10.612,.89,.84,.32,2,.069)
   for off in (-.293,.293):
    cheek([(x-.41,10.49),(x+.45,10.49),(x+.21,z+.22),(x-.15,z+.22)],y+off,.126,1)
   axle(x,y,z,.169,.98,0);axle(x,y+.48*s,z,.114,.138,1)
  mounted(a+D/2,14.53,4*s)
  for k in range(3):
   y=s*(3.71+k*.29)
   box(14.53,y,10.51,1.46,.157,.184,2)
  part('08B Lock and end plate '+str(s))
  for x,y in [(13.98,4.02),(16.89,1.973)]:
   zone(name,a+D/2,z=surface(x,y))
   for o in (-.31,.31):pin(x+o,y*s,10.723,.086,.148,2,6)
  zone(name,a+D/2)
  part('08C Flared shoulder '+str(s))
  def wing(q,z,h,m=1):panel([(x,s*y) for x,y in q],z,h,m)
  wing([(15.68,2.53),(17.17,2.31),(18.47,3.64),(18.28,5.69),(17.29,6.11),(15.03,5.37)],10.03,.53,1)
  wing([(16.28,2.73),(17.04,2.52),(18.27,3.72),(18.1,5.47),(16.38,5.26)],10.55,.147,2)
  beam((17.13,s*2.38,10.68),(18.39,s*3.68,10.68),.151,.167,1)
  beam((18.39,s*3.68,10.68),(18.17,s*5.5,10.68),.146,.154,1)
  for k in range(9):
   y=3.65+.226*k
   cheek([(18.36-k*.025,10.41),(18.36-k*.025,9.93),(17.38-k*.025,9.38),(17.17,10.41)],s*y,.107,2)
  beam((16.33,s*2.84,7.41),(17.94,s*3.59,10.22),.53,.52,1)
  for k in range(4):
   y=(4.49+k*.31)*s
   beam((14.02,y,10.54),(17.87,y,10.735),.068,.091,1)
  for k in range(6):
   x=14.29+k*.53
   beam((x,s*4.42,10.58+k*.028),(x,s*5.55,10.58+k*.028),.069,.117,1)
   beam((x,s*4.45,10.58+k*.028),(x+.49,s*5.52,10.58+k*.028),.061,.071,2)
  mounted(a+D/2,14.66,s*1.95)
  zone(name,a+D/2)
  part('08C Lattice '+str(s))
  # diagonal ribs on the triangular armour outside the cylinder
  wing([(14.18,3.89),(17.21,3.89),(17.21,5.41),(14.18,5.41)],10.42,.283,2)
  for row in range(4):
   u=14.28+row*.71
   for y in (3.98,4.68):
    beam((u,y*s,10.73),(u+.65,(y+.66)*s,10.73),.067,.099,2)
    beam((u,(y+.66)*s,10.73),(u+.65,y*s,10.73),.067,.099,2)
    beam((u,y*s,10.73),(u+.71,y*s,10.73),.079,.098,1)
  part('08D Pit frame '+str(s))
  # open well beside drive, recessed pipe manifold
  for y in (1.07,2.83):
   box(14.66,y*s,10.655,2.93,.146,.43,1,.032)
  for x in (13.29,16.04):box(x,s*1.95,10.65,.163,1.88,.441,2)
  for k in range(6):box(13.49+k*.132,s*1.95,10.76,.058,1.65,.133,0)
  for k in range(2):
   y=(1.51+k*.83)*s
   box(15.04,y,10.43,1.46,.68,.44,0,.101)
   for x in (14.54,15.45):
    pin(x,y,10.62,.239,.166,2,12);pin(x,y,10.78,.156,.156,1,8)
    pin(x,y,10.927,.083,.097,0,6)
   pipe([(14.53,y,10.88),(14.73,y,11.1),(15.2,y,11.1),(15.45,y,10.88)],.062)
  box(16.218,1.784*s,10.463,.349,1.158,.258,2,.049)
  for k in range(3+i%2):
   box(16.6, s*(1.48+.222*k),10.521,.681,.119,.233,2)
  pin(16.51,1.064*s,10.15,.211,.413,2,12)
  pin(16.51,1.064*s,10.49,.246,.142,0,16)
  pin(16.51,1.064*s,10.62,.14,.062,1,10)
  zone(name,a+D/2)
  part('08E Inspection pockets '+str(s))
  mounted(a+D/2,14.57,3.34*s)
  for k in range(2):
   x=14.56+k*.813;y=3.38*s
   box(x,y,10.566,.62,.601,.327,0,.047)
   box(x,y,10.777,.724,.688,.154,2,.058)
   for off in (-.282,.282):
    box(x+off,y,10.916,.133,.668,.168,1,.031)
    box(x,y+off,10.916,.52,.111,.168,1,.032)
   box(x,y,10.866,.383,.371,.085,0,.021)
  part('09 Open cable race '+str(s))
  mounted(a+D/2,12.82,s*.93)
  pipe([(10.45,s*.93,11.38),(11.57,s*.93,10.81),(12.71,s*.93,10.81),(12.94,s*.93,10.46)],.088)
  mounted(a+D/2,15.37,1.22*s)
  for k in range(2):
   y=(1.12+k*.33)*s
   beam((14.74,y,10.47),(16.11,y,10.48),.131,.19,1)
  zone(name,a+D/2)
  part('14 Curved bay / '+str(s))
  # circular return ends inside the arm shoulder
  rows=[]
  for k in range(25):
   u=1.156*k/24
   x=25.13-8.05*cos(u);y=s*8.05*sin(u)
   rows.append((x,y))
  for k,((x,y),(X,Y)) in enumerate(zip(rows,rows[1:])):
   def back(xx,yy):
    return (xx-1.44*cos(yy/8.05),yy+s*1.44*abs(yy)/8.05)
   panel([back(x,y),(x,y),(X,Y),back(X,Y)],9.97,.52,1)
   if k>=4:
    # Web under the curved flange; leave the centre clear for the doors.
    panel([(x-.24,y),(x-.059,y),(X-.059,Y),(X-.24,Y)],9.27,.76,2)
    if k%2==0:
     beam((x,y,9.31),(X,Y,9.94),.093,.079,1)
   if k>7:
    panel([back(x,y),back(X,Y),(X-2.32,Y+s*.39),(x-2.32,y+s*.39)],10.01,.401,2)
   if k>3 and k%3==1:
    beam((x-.24,y,9.42),(x-1.52,y+s*.81,10.07),.221,.206,2)
   beam((x,y,10.5),(X,Y,10.5),.138,.146,4)
   if k>=4:beam((x-.06,y,9.28),(X-.06,Y,9.28),.19,.186,2)
   if k>=4:beam((x-.12,y,9.78),(X-.12,Y,9.78),.197,.123,0)
   if k>=4 and k%2==0:
    beam((x-.25,y,9.21),(x-.25,y,10.15),.155,.46,0)
  zone(name,a+D/2)
 zone(name,a)
 # flared intake and swept wings around each arm
 part('10 Central throat')
 taper([(9.46,1.48,10.47,13.08),(12.08,1.68,10.47,13.08)],0)
 for k in range(13):
  z=10.68+.184*k
  beam((13.53,-1.61,z),(13.53,1.61,z),.419,.083,2)
 for s in (-1,1):
  box(12.91,1.616*s,11.783,2.04,.182,2.71,0,.036)
  for z in (10.64,11.84,13.05):
   beam((13.49,s*1.62,z),(14.052,s*1.73,z),.175,.152,2)
  beam((14.04,1.57*s,13.01),(14.04,-1.57*s,10.68),.169,.174,4)
  beam((13.99,1.65*s,10.49),(13.99,1.82*s,13.15),.22,.23,1)
  part('11 Swept intake '+str(s))
  # rectangular root narrows toward a slanted outer jamb
  def Vt(y,z,x=0):return (13.92-.43*(y-1.76)+x,s*y,z)
  def wall(y1,y2,y3,y4,b,t,depth,m):
   face=[Vt(y1,b),Vt(y2,b),Vt(y3,t),Vt(y4,t)][::s]
   bridge([(x-depth,y,z) for x,y,z in face],face,m)
  wall(1.62,1.94,2.09,1.78,10.4,13.21,3.91,1)
  wall(1.77,4.59,4.59,1.77,10.46,10.68,3.09,1)
  wall(4.31,4.61,3.23,2.88,10.66,13.08,2.69,1)
  wall(1.76,3.31,3.18,1.77,13.02,13.21,3.44,1)
  for k in range(12):
   z=10.737+.192*k;end=4.42-k*.117
   beam(Vt(1.86,z,-.36),Vt(end,z,-.36),.443,.086,2)
  for y in (2.29,2.78):beam(Vt(y,10.52,-.52),Vt(y,13.1,-.52),.14,.121,0)
  beam(Vt(4.48,10.63,.025),Vt(3.06,13.12,.025),.181,.17,1)
  part('11B Intake edge '+str(s))
  for k in range(2):
   beam(Vt(4.36,10.65,-.36-k*.81),Vt(3,13.1,-.36-k*.81),.138,.147,2)
  for k in range(2):
   u=k*.78
   beam(Vt(3.32+u*.55,12.88-u,.038),Vt(3.64+u*.55,12.47-u,.038),.104,.103,2)
  for y in (2.18,2.58):
   beam(Vt(y,13.24),Vt(y,13.24,-2.17),.093,.118,2)
  part('12 Saddle gusset '+str(s))
  panel([(13.78,1.84*s),(14.51,1.84*s),(16.31,3.11*s),(16.16,3.48*s),(14.67,3.44*s),(13.18,2.52*s)],10.465,.208,1)
  for k in range(3):
   y=s*(2.03+k*.4)
   cheek([(13.7,10.6),(15.11+k*.38,10.6),(14.34+k*.39,10.982)],y,.149,2)
  for x in (14.88,15.57):pin(x,s*3.15,10.632,.106,.133,0,6)
  part('10 Central throat')
 box(12.04,0,13.287,4.32,3.96,.36,1,.101,1.11)
 box(13.67,0,10.533,.94,3.51,.171,2)
 beam((14.01,0,11.846),(14.256,0,11.846),.201,None,2,12)

 rocker(i,a)
def rocker(i,a):
 # Two cheeks around a continuous transverse trunnion. World heights.
 name='25 Rocker %02d'%i
 zone(name,a)
 part('01 Bed / keyed slide')
 taper([(9.92,1.46,13.33,13.62),(10.56,1.73,13.32,13.89),(13.64,1.73,13.33,13.87),(14.22,1.24,13.34,13.68)],2)
 for s in (-1,1):
  y=1.32*s
  box(12.06,y,13.87,3.25,.38,.289,1,.07)
  for x in (10.73,11.25,13.45):pin(x,1.557*s,13.79,.112,.187,0,6)
  cheek([(10.29,13.71),(11.82,13.81),(12.33,14.45),(12.91,14.85),(13.49,14.33),(13.51,13.8)],.53*s,.538,0)
 part('02 Yoke / lower fork')
 for s in (-1,1):
  y=.772*s
  cheek([(11.38,13.94),(12.24,13.78),(13.49,13.78),(14.63,15.48),(14.24,16.45),(13.45,16.29),(12.68,15.34)],y,.49,2)
  cheek([(11.58,13.91),(13.42,13.93),(14.32,15.44),(13.61,16.28),(12.58,15.33)],1.045*s,.125,1)
  beam((11.64,1.114*s,13.984),(13.32,1.114*s,14.02),.139,.128,2)
  beam((13.32,1.114*s,14.02),(14.21,1.114*s,15.51),.158,.158,2)
  cheek([(12.98,15.49),(13.66,16.19),(14.34,15.68),(13.77,14.81)],1.153*s,.193,0)
  for u,v in [((13.06,15.52),(13.74,14.87)),((13.74,14.87),(14.25,15.68)),((14.25,15.68),(13.06,15.52))]:
   beam((u[0],1.275*s,u[1]),(v[0],1.275*s,v[1]),.123,.128,1)
 part('03 Sling / angled shield')
 # Inverted trapezoidal lower bonnet, recessed vanes
 taper([(13.24,.99,14.19,15.56),(13.96,1.397,14.15,15.71),(14.47,1.39,14.43,15.86)],0,.141)
 for s in (-1,1):
  cheek([(13.98,14.22),(14.26,14.12),(14.99,15.83),(14.47,15.88)],1.254*s,.259,1)
  beam((14.44,1.12*s,14.42),(14.96,1.12*s,15.81),.142,.198,2)
  beam((14.55,.51*s,14.36),(14.95,.51*s,15.52),.221,.211,1)
 for k in range(7):
  box(14.49+k*.044,0,14.61+k*.155,.23,2.32,.074,2)
 beam((14.37,-.98,14.29),(14.87,-.98,15.54),.211,.16,1)
 beam((14.37,.98,14.29),(14.87,.98,15.54),.211,.16,1)
 box(14.66,0,15.791,.69,2.75,.181,1,.06)
 part('04 Collar anchors')
 for s in (-1,1):
  y=.802*s
  cheek([(8.04,15.73),(8.52,16.73),(9.67,16.97),(9.97,16.33),(9.37,15.68)],y,.46,2)
  box(8.696,y,15.842,.92,.716,.734,0,.135)
  cheek([(8.27,15.68),(8.77,16.34),(9.43,16.41),(9.68,15.99),(9.21,15.51)],1.254*s,.237,1)
 part('05 Box arm / tapered web')
 for s in (-1,1):
  y=.779*s
  outline=[(9.23,16.23),(9.58,16.89),(12.83,17.88),(14.35,17.99),(14.43,16.92),(13.71,16.42),(11.41,16.36),(10.03,16.03)]
  cheek(outline,y,.576,2)
  cheek([(9.64,16.37),(9.87,16.79),(12.92,17.69),(14.13,17.75),(14.11,17.03),(13.55,16.67),(11.29,16.56)],s*1.12,.192,1)
  for u,v in [((9.66,16.86),(12.93,17.87)),((12.93,17.87),(14.34,17.95)),((9.94,16.09),(11.53,16.41)),((11.53,16.41),(13.78,16.47))]:
   beam((u[0],1.187*s,u[1]),(v[0],1.187*s,v[1]),.154,.108,2)
  for t in (0,.24):
   beam((10.52,1.254*s,16.87-t),(11.5,1.254*s,17.138-t),.119,.071,0)
  cheek([(11.14,16.46),(11.69,16.49),(12.24,17.57),(11.82,17.48)],s*1.245,.13,2)
  for x,z in [(11.42,16.679),(11.987,17.4),(13.713,17.547)]:
   axle(x,1.309*s,z,.093,.113,0)
  beam((12.39,1.234*s,17.43),(13.78,1.234*s,17.589),.113,.092,3)
 for x,z in [(10.21,16.59),(12.74,17.34),(13.89,17.63)]:
  box(x,0,z,.383,1.54,.56,0,.083)
 for t in (-1,1):
  pipe([(9.78,.286*t,16.62),(10.49,.286*t,16.95),(12.82,.286*t,17.62),(13.83,.286*t,17.68)],.087)
 part('06 Pins / bosses')
 for x,z,r,w in [(9.51,16.433,.41,1.34),(12.59,14.29,.356,1.203),(13.77,16.409,.469,1.404)]:
  axle(x,0,z,r*.704,2*w,0)
  for s in (-1,1):
   axle(x,(w-.199)*s,z,r,.474,2);axle(x,(w+.065)*s,z,r*.787,.164,1)
   axle(x,(w+.166)*s,z,r*.488,.126,0)
   axle(x,(w+.241)*s,z,r*.323,.071,2)
   for k in range(6):
    axle(x+cos(tau*k/6)*r*.64,(w+.154)*s,z+sin(tau*k/6)*r*.64,.034,.068,0)
 for s in (-1,1):
  part('07 Clevis '+str(s))
  p=(9.21,s*1.531,15.94);q=(12.49,s*1.531,14.918)
  for x,y,z in (p,q):
   axle(x,y*.89,z,.217,1.087,0)
   for u in (1.182,1.884):
    axle(x,s*u,z,.302,.15,1)
    axle(x,s*(u+.106),z,.157,.125,2)
  cheek([(12.21,14.02),(12.13,14.97),(12.61,15.189),(12.942,14.39),(12.79,14.024)],1.094*s,.257,2)
  part('08 Lift cylinder '+str(s))
  strut(q,p,.228)
  part('09 Return circuit '+str(s))
  pipe([(10.47,1.485*s,13.96),(11.23,1.49*s,14.04),(11.817,1.373*s,14.207),(12.477,1.256*s,14.263)],.081)
  for x in (10.723,11.071):box(x,s*1.474,14.007,.114,.284,.274,2,.045)
 part('09B Bellows and access')
 for s in (-1,1):
  y=s*1.241
  cheek([(11.798,16.634),(12.243,17.465),(13.133,17.579),(13.277,16.739)],y,.077,2)
  cheek([(11.938,16.726),(12.309,17.357),(12.981,17.423),(13.118,16.818)],s*1.295,.068,1)
  for k in range(4):
   beam((12.212+.047*k,s*1.359,16.873+.116*k),(12.997-.021*k,s*1.359,16.933+.116*k),.085,.059,2)
  for x,z in [(12.042,16.786),(13.071,16.826),(12.351,17.379)]:
   axle(x,s*1.352,z,.053,.147,0)
  for k in range(3):
   beam((13.329,s*1.312,15.551-.093*k),(13.939,s*1.312,15.628-.093*k),.127,.052,1)
 part('10 Head grille')
 box(14.27,0,17.381,.595,2.258,1.303,0,.141)
 for s in (-1,1):
  box(14.826,1.083*s,17.38,.736,.138,1.296,1,.039)
  box(14.77,.892*s,16.773,.624,.27,.21,2,.038)
 for z in (16.79,17.974):box(14.81,0,z,.761,2.252,.129,1,.031)
 for s in (-1,1):
  y=1.196*s
  cheek([(13.616,17.764),(14.159,17.972),(14.952,17.981),(14.952,16.934),(14.713,16.791),(14.134,16.89)],y,.103,2)
  for z in (17.112,17.713):axle(14.556,y,z,.093,.171,1)
  beam((13.846,1.267*s,17.717),(14.426,1.267*s,17.113),.074,.096,1)
 for y in (-.51,0,.51):box(14.809,y,17.38,.52,.072,1.152,2)
 for k in range(4):box(14.92,0,17.006+k*.25,.46,2.09,.057,2)
 for k in range(-2,2):
  for t in (-1,1):
   y=k*.518
   beam((15.183,y,17.38-t*.509),(15.183,y+.518,17.38+t*.509),.057,.052,1)

def core():
 zone('10 Drum');part('Foundation')
 pin(0,0,.5,8.5,10,0,98)
 for z,r,h in [(2,10,.65),(3.2,9,.36),(6.55,9.8,.59),(7.2,10.67,.47),(9.6,10,.63),(10.2,11,.38),(12.55,10,.69),(13.25,10.45,.32),(15.65,9.62,.53),(16.34,10.12,.45),(17.82,10.19,.244)]:
  ring(r-2,r,z,h,1)
 ring(7,9.25,10.4,7.68)
 ring(8.69,11,12.96,1.4,1,dr=-1.55)
 for j in range(42):
  zone('10 Drum',j*tau/42);part('Buttresses')
  beam((9.62,0,2.43),(8.6,0,6.86),.49,.57,2)
  box(9.25,0,14.89,.45,.18,1.65,2)
 for j in range(8):ring(8.45,8.86,3.67+j*.34,.14,2)
def build():
 for (c,name),(v,f,ms) in parts.items():
  if not v:continue
  if c not in groups:
   groups[c]=b.data.collections.new(c);S.collection.children.link(groups[c])
  mesh=b.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
  ob=b.data.objects.new(c+' | '+name,mesh);groups[c].objects.link(ob)
  mid=sum((V(q) for q in ob.bound_box),V())/8
  mesh.transform(M.Translation(-mid));ob.location=mid
  for m in mats:mesh.materials.append(m)
  if color:
   if c.startswith('30 Arm') and name.startswith(('0','1')):
    ms=[2 if m==1 and ('Mantle' in name or 'Dorsal' in name or 'Keel' in name) else m for m in ms]
   if (c.startswith('41') and name in ('Intake cassette','Comb')) or (c.startswith('20') and name.startswith(('Intake','Gimbal','Shoulder'))) or c=='10 Drum':
    ms=[2 if m==1 else m for m in ms]
  mesh.polygons.foreach_set('material_index',ms if color else [0]*len(ms))
  if 'Ice' not in c:
   mod=ob.modifiers.new('Edge break','BEVEL');mod.width=.022;mod.segments=1;mod.limit_method='ANGLE';mod.angle_limit=.68;mod.harden_normals=True
def setup():
 global mats
 mats=[]
 for i,(name,rgb,metal,rough) in enumerate([('Iron',(.084,.095,.11),.76,.51),('Ivory',(.53,.426,.285),.44,.48),('Steel',(.164,.166,.159),.77,.39),('Copper',(.65,.203,.045),.72,.4),('Ochre',(.85,.474,.085),.45,.45),('Blue',(.015,.38,.8),.37,.27),('Amber',(1,.18,.022),.36,.3),('Snow',(.81,.86,.93),.02,.8)] if color else [('Clay',(.52,.52,.52),0,.75)]):
  m=b.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*rgb,1);p=m.node_tree.nodes.get('Principled BSDF').inputs
  for k,val in [('Base Color',(*rgb,1)),('Metallic',metal),('Roughness',rough)]:p[k].default_value=val
  if i in (5,6):p['Emission Color'].default_value=(*rgb,1);p['Emission Strength'].default_value=3.2 if i==5 else 1.7
  mats.append(m)
 build()
 S.world=b.data.worlds.new('Studio');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.125,.13,.14,1)
 S.render.engine='CYCLES';S.cycles.samples=4 if pilot else 10;S.cycles.max_bounces=2;S.cycles.use_denoising=True
 S.view_settings.exposure=-.33
 S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
 for j,(pos,pow,size) in enumerate([((-28,-35,53),33500,23),((42,-18,28),14200,21),((4,39,47),38500,24)]):
  d=b.data.lights.new('Softbox','AREA');d.energy=pow;d.shape='DISK';d.size=size
  o=b.data.objects.new('Softbox',d);S.collection.objects.link(o);o.location=pos;o.rotation_euler=(V((0,0,9))-V(pos)).to_track_quat('-Z','Y').to_euler()
def shoot(views):
 cams={}
 for name,pos,target,w,ratio in views:
  d=b.data.cameras.new(name);d.type='ORTHO';d.ortho_scale=w
  if name.startswith('ref'):
   d.type='PERSP';d.lens=w
  o=b.data.objects.new(name,d);S.collection.objects.link(o);o.location=pos;o.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler();cams[name]=o
  if name in ('amber','blue'):
   W,H,cx,cy,rr,bh,k,az={'amber':(1100,687,574,302,432,207,.245,26.8),'blue':(835,541,416,255,386,187,.125,25.1)}[name]
   g=math.sqrt(1-k*k);st=bh/rr*g;ct=math.sqrt(1-st*st);dist=36.55*ct/k
   ang=math.radians(az);center=V((0,0,2.46))
   o.location=center+V((sin(ang)*ct,-cos(ang)*ct,st))*dist
   o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
   d.type='PERSP';d.lens=rr*g*dist/36.55*36/W
   d.shift_x=(W/2-cx)/W;d.shift_y=(cy-bh*k-H/2)/W
  if name=='refYoke':d.shift_x=-.04
  if name=='plan':o.rotation_euler=(0,0,pi-.069)
 S.camera=cams[views[0][0]]
 S.render.use_file_extension=True
 S.render.resolution_percentage=100;S.render.resolution_x=1440;S.render.resolution_y=round(1440/views[0][-1])
 for area in b.context.screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False;sp.region_3d.view_distance=78;sp.region_3d.view_location=(0,0,8);sp.shading.color_type='MATERIAL'
 S['platform_pitch_deg']=degrees
 S['stage']=6
 S['configuration']='Seven-petal upright assembly'
 if study:S.cycles.samples=4
 if not study and 'in_memory' not in arg:b.ops.wm.save_as_mainfile(filepath=os.path.join(scene_dir,mode+'.blend'),compress=True)
 for name,pos,target,w,ratio in views:
  if study and len(arg)==1 and name not in ('amber','blue'):continue
  if len(arg)>1 and name not in arg:continue
  S.camera=cams[name];S.render.resolution_x=980 if pilot else (930 if study else 1440);S.render.resolution_y=int(S.render.resolution_x/ratio)
  os.makedirs(render_dir, exist_ok=True)
  S.render.filepath=os.path.join(render_dir,mode+'_'+name+'.png');b.ops.render.render(write_still=True)
if pilot:
 core();leg(0);deck(0);setup();shoot([('fit',(42,-49,30),(3,-18,9),37,1.45),('drive',(21,-38,22),(6,-13,11),18,1.6),('side',(-40,-30,12),(0,-23,7),21,1.7)])
def crown():
 zone('40 Compression');part('01 Plenum shell')
 # Floor left below the well lips so that the central throat has depth.
 ring(1.01,9.41,17.98,1.52,0,n=126)
 ring(8.62,9.39,19.46,.57,2,n=126)
 ring(6.82,8.164,19.42,3.54,0,n=126,dr=-.415)
 ring(6.37,7.681,22.92,.441,2,n=126)
 part('02 Rolled flanges')
 for z,r,h in [(18.45,10.021,.145),(19.69,10.12,.256),(19.936,9.913,.129),(22.65,8.41,.194)]:
  ring(r-1.94,r,z,h,1,n=168)
 for j in range(14):
  a=j*D/2-pi/2;name='41 Crown %02d'%j
  zone(name,a)
  part('01 Compression key')
  taper([(8.86,.49,17.89,19.83),(9.82,.498,17.95,19.91),(10.31,.401,18.57,19.98)],1,.111)
  if j%2:
   box(10.307,0,19.139,.203,.553,1.178,2,.078)
   for z in (18.784,19.43):beam((10.36,0,z),(10.464,0,z),.121,None,0,8)
  zone(name,a+D/4)
  part('02 Two tier screen')
  ring(9.318,9.733,17.899,.733,1,D*.422,n=10)
  ring(9.309,9.928,19.335,.4,1,D*.43,n=10)
  ring(9.365,9.518,18.56,.839,0,D*.431,n=10)
  for y in (-1.205,1.205):
   box(9.67,y,18.281,.247,.712,.449,2,.044)
   box(9.789,y,18.278,.101,.586,.321,1,.029)
  for z in (18.63,19.032,19.358):
   ring(9.446,9.864,z,.063,2,D*.409,n=12)
  for k in range(-11,12):
   y=k*.139;dx=math.sqrt(9.684**2-y*y)
   box(dx,y,18.997,.34,.06,.736,2)
  for z in (19.433,19.588):
   ring(9.844,10.023,z,.078,2,D*.327,n=10)
  for s in (-1,1):
   beam((9.629,.794*s,18.183),(9.82,.794*s,18.183),.068,None,0,8)
  box(9.782,0,18.267,.174,1.19,.287,2,.061)
  for k in (-1,1):box(9.898,0,18.239+k*.062,.099,1.066,.042,0)
  part('03 Recess and keel')
  taper([(7.38,1.42,19.94,22.98),(8.316,1.53,19.956,22.829),(8.692,1.392,20.27,22.52)],0,.162)
  for s in (-1,1):
   cheek([(8.133,19.995),(9.497,19.995),(8.839,22.47),(8.031,22.67)],s*1.293,.184,2)
   beam((9.273,s*1.281,20.18),(8.678,s*1.281,22.404),.115,.263,1)
  if j%2==0:
   part('04 Main heat exchanger')
   for k in range(-4,5):
    y=k*.249
    cheek([(8.54,20.392),(9.367,20.594),(9.22,21.407),(8.612,21.335)],y,.087,1)
   for k in range(4):
    box(8.832,0,20.419+k*.195,.425,2.57,.064,2)
   box(8.951,0,20.288,.768,2.647,.139,2,.04)
   for s in (-1,1):
    pipe([(8.68,s*1.16,20.29),(9.196,s*1.139,20.202),(9.196,s*.29,20.202),(9.38,s*.26,19.951)],.067)
  else:
   part('05 Twin service pods')
   for s in (-1,1):
    y=.623*s
    box(8.91,y,20.808,.802,1.094,1.261,2,.159)
    box(9.292,y,20.931,.311,.888,.818,1,.101)
    for z in (20.67,20.881,21.092):
     box(9.498,y,z,.221,.812,.078,0,.026)
    for u in (-.406,.406):
     pin(9.389,y+u,20.378,.085,.418,2,10)
    beam((9.166,y,20.345),(9.382,y,20.345),.115,None,0)
   pin(9.146,0,19.946,.112,1.572,3,12)
  part('06 Bow truss')
  # Stand-off fan frame. Two chords meet in a lower clevis.
  for s in (-1,1):
   P0=(9.622,0,21.336);P1=(9.29,1.46*s,21.756)
   P2=(9.234,1.486*s,22.146);P3=(9.521,0,22.096)
   for u,v in ((P0,P1),(P1,P2),(P2,P3)):beam(u,v,.153,.129,1)
   beam(P0,(9.422,s*.663,22.11),.113,.113,2)
   beam((9.422,s*.663,22.11),(9.398,s*.99,21.628),.112,.107,1)
   beam((9.394,s*.99,21.628),P2,.107,.11,1)
   beam(P1,(8.557,1.31*s,21.572),.182,.196,2)
   beam(P2,(8.492,1.27*s,22.124),.162,.192,1)
   pipe([(8.14,s*1.04,22.674),(8.809,s*1.04,22.394),(9.117,s*.914,22.324),(9.14,s*.222,22.324),(9.14,s*.148,22.055)],.068)
  beam((9.497,0,22.098),(9.623,0,21.31),.118,.148,2)
  beam((9.453,0,21.405),(9.749,0,21.405),.134,None,2,12)
  part('07 Ceramic comb')
  box(8.22,0,22.56,1.042,2.837,.704,1,.128)
  for k in range(-4,5):
   y=k*.292;z=23.865-.043*abs(k)
   cheek([(8.154,22.371),(8.823,22.415),(8.693,22.928),(8.037,z),(7.682,z-.037)],y,.154,1)
  zone(name,a)
  part('08 A frame')
  for s in (-1,1):
   y=.352*s
   cheek([(8.94,19.96),(9.795,19.966),(9.728,20.619),(8.54,23.5),(7.629,23.55),(7.629,22.991)],y,.201,2)
   beam((9.82,y,20.035),(9.816,y,20.67),.141,.157,1)
   beam((9.816,y,20.67),(8.576,y,23.505),.151,.187,1)
   beam((8.576,y,23.505),(7.388,y,23.505),.177,.164,1)
   beam((9.36,.534*s,20.074),(8.6,.534*s,22.051),.159,.231,2)
  if j%2==0:
   part('09 Instrument hood')
   box(9.54,0,20.543,.923,.666,1.106,2,.077)
   for h in (20.214,20.44,20.666):box(10.018,0,h,.148,.628,.09,1)
   cheek([(8.248,22.774),(9.509,20.916),(9.902,21.19),(8.719,23.151)],0,.589,1)
   for s in (-1,1):
    v=(10.173,s*.596,20.254);w=(9.101,s*.409,22.588)
    beam(v,w,.086,.105,1)
    for k in range(4):
     pt=V(v).lerp(V(w),k/3)
     beam(pt,(pt.x-.707,pt.y,pt.z),.086,.094,2)
     if s==1:beam(pt,(pt.x,-pt.y,pt.z),.089,.093,1)
     if k<3:
      end=V(v).lerp(V(w),(k+1)/3)
      beam(pt,(end.x-.713,end.y,end.z),.072,.073,1)
   box(8.557,0,23.409,.557,.616,.357,1,.067)
  else:
   part('10 Access ladder')
   for k in range(9):
    z=20.285+k*.362
    box(9.804-max(0,z-20.62)*.437,0,z,.201,.857,.105,1)
   box(8.452,0,23.314,.741,.706,.43,1,.083)
   for s in (-1,1):
    pipe([(9.684,s*.585,19.988),(9.64,s*.585,20.536),(8.579,s*.49,23.037),(8.164,s*.49,23.218)],.064)
  part('11 Liner segments')
  ring(6.167,6.648,20.16,3.276,2,D*.49,n=12,dr=-.108)
  for k in range(-4,5):
   y=k*.234
   cheek([(6.258,20.662),(6.316,23.798),(5.947,23.737),(5.837,22.589),(6.021,22.304),(6.091,20.662)],y,.114,1)
  for s in (-1,1):
   y=1.219*s
   beam((6.024,y,20.285),(5.937,y,23.478),.116,.17,1)
   for z in (21.923,22.136):
    beam((6.231,y,z),(5.921,y,z),.059,None,2,8)
  ring(6.008,6.671,23.309,.158,1,D*.481,n=12)
  part('12 Rim / bridge')
  ring(6.417,7.539,23.334,.13,1,D*.464,n=12)
  for s in (-1,1):
   box(6.905,.828*s,23.487,.758,.317,.118,2,.042)
   pin(6.891,.828*s,23.523,.093,.09,0,8)
  for z in (20.617,20.879):
   ring(5.974,6.234,z,.114,2,D*.486,n=12)
 injector()

def injector():
 zone('50 Injector')
 part('01 Deep well')
 ring(.78,6.996,19.266,.423,0,n=126)
 ring(5.667,6.985,19.657,.665,2,n=126)
 for r,h in [(5.698,.226),(5.891,.166),(6.03,.228)]:
  ring(r-.106,r,20.289,h,1,n=126)
 ring(.573,1.404,18.36,1.59,2,n=84)
 ring(1.13,1.828,19.606,.205,2,n=84)
 pin(0,0,18.31,.76,.373,0,42)
 pin(0,0,18.67,.471,.247,2,42)
 part('01B Igniter spindle')
 pin(0,0,18.88,.265,.691,0,28)
 for r,z in ((.429,18.95),(.381,19.116),(.329,19.273)):
  ring(.18,r,z,.114,3,n=28)
 pin(0,0,19.492,.213,.149,5,28)
 ring(.265,.577,19.496,.071,2,n=28)
 ring(.233,.408,19.561,.102,5,n=28)
 for i in range(7):
  u=i*D
  beam((.193*cos(u),.193*sin(u),19.629),(.601*cos(u),.601*sin(u),19.837),.061,.079,1)
 part('01C Well lips')
 for r,z,h in ((.661,18.994,.135),(.698,19.42,.172),(.82,19.872,.222),(1.571,19.841,.249),(1.771,19.773,.116)):
  ring(r-.121,r,z,h,1,n=84)
 part('02 Ignition collar')
 ring(.704,1.524,19.993,.386,0,n=84)
 ring(.672,.856,20.286,.205,1,n=84)
 ring(1.22,1.582,20.338,.131,2,n=84)
 for k in range(28):
  a=k*tau/28
  zone('50 Injector',a)
  beam((.561,0,18.683),(.701,0,20.44),.064,.129,2)
  if k%2==0:
   ring(.834,1.306,20.341,.201,1,tau/15,n=5)
   pin(1.078,0,20.518,.124,.085,0,12)
   pin(1.078,0,20.593,.079,.071,5,12)
 for j in range(7):
  a=-pi/2+j*D
  name='51 Petal %02d'%j
  zone(name,a);part('01 Main splitter')
  taper([(1.234,.264,19.62,20.569),(2.176,.349,19.623,20.87),(5.462,.478,19.63,21.216),(6.24,.532,19.74,21.642)],0,.078)
  for s in (-1,1):
   beam((1.523,s*.29,20.447),(5.75,s*.507,21.041),.131,.334,1)
   beam((1.716,s*.282,20.758),(5.841,s*.477,21.306),.082,.127,2)
   cheek([(5.487,20.371),(6.38,20.433),(6.211,21.978),(5.871,22.021),(5.468,21.432)],.35*s,.238,1)
  part('02 Splitter vanes')
  for k in range(17):
   x=2.038+.197*k;z=20.827+.111*(x-2.038)
   box(x,0,z,.088,.63+.014*k,.191,2,.025)
  beam((1.48,0,20.582),(5.643,0,21.23),.171,.118,5)
  box(5.804,0,21.568,.502,.779,.232,2,.042)
  for s in (-1,1):
   pin(5.804,s*.223,21.647,.078,.118,1,8)
  part('03 Secondary blades')
  for s in (-1,1):
   hull([cham(x,w,z,h,.033,y*s) for x,y,w,z,h in [(1.764,.409,.083,19.644,20.361),(2.72,.587,.085,19.633,20.422),(4.86,.74,.112,19.632,20.721),(5.627,.77,.174,19.62,20.826)]],2)
   pipe([(1.486,.461*s,20.216),(2.171,.609*s,20.417),(4.881,.764*s,20.793),(5.521,.818*s,20.817),(5.643,.814*s,20.326)],.076,3)
  zone(name,a+D/2)
  part('04 Segmented emitter bed')
  for r,u,w,z in [(1.648,2.836,.451,19.846),(2.89,4.17,.534,19.969),(4.226,5.587,.558,20.117)]:
   ring(r,u,19.651,z-19.651,2,w,n=12)
   ring(u-.084,u,z-.021,.111,1,w,n=12)
  # Individually bored emitter sockets with recessed inserts.
  part('05 Annular emitters')
  for row,(r,z,count,sep) in enumerate([(2.432,19.846,2,.58),(3.499,19.969,4,.515),(4.911,20.117,6,.444)]):
   for k in range(count):
    t=(k-(count-1)*.5)*sep/r
    x,y=r*cos(t),r*sin(t)
    zone(name,a+D/2,x=x,y=y)
    pin(0,0,z-.029,.216,.143,0,12)
    ring(.123,.204,z+.089,.15,3,n=12)
    ring(.115,.166,z+.221,.07,1,n=12)
    pin(0,0,z+.088,.122,.086,5,12)
  zone(name,a+D/2);part('06 Bifurcated collector')
  for s in (-1,1):
   pipe([(1.504,s*.144,20.216),(2.065,s*.156,20.36),(2.53,s*.156,20.392),(3.05,s*.492,20.422),(3.89,s*.636,20.537),(4.623,s*1.18,20.628),(5.219,s*1.313,20.587),(5.46,s*1.304,20.216)],.086,1)
   for x,y,z in [(2.033,.156,20.36),(3.891,.636,20.531),(5.139,1.297,20.574)]:
    pin(x,s*y,19.672,.085,z-19.64,0,10)
    box(x,y*s,z,.131,.236,.218,2,.04)
   beam((4.46,.019*s,20.61),(4.944,.425*s,20.63),.112,.116,1)
  beam((1.52,0,20.287),(5.466,0,20.737),.147,.135,3)
  beam((5.479,-1.136,20.596),(5.479,1.136,20.596),.132,.153,1)
  for y in (-.966,0,.966):
   pin(5.47,y,20.025,.116,.72,2,12)
   pin(5.47,y,20.701,.079,.072,1,8)
  part('06B Bus supports')
  for s in (-1,1):
   beam((3.128,.496*s,20.422),(3.72,.86*s,20.18),.107,.124,2)
   beam((3.72,.86*s,20.18),(4.278,1.008*s,20.287),.146,.107,1)
   pin(4.216,.984*s,19.836,.108,.54,0,10)
   for x,y,h in [(2.986,.524,20.414),(4.64,1.185,20.607)]:
    box(x,s*y,h,.145,.278,.234,2,.055)
    pin(x,s*y,h+.093,.059,.087,1,6)
  part('07 Inner distribution')
  for s in (-1,1):
   beam((1.36,.301*s,20.341),(1.936,.261*s,20.562),.187,.188,1)
   beam((1.936,.261*s,20.562),(2.352,.399*s,20.436),.169,.143,2)
   pin(1.818,.239*s,19.659,.149,.979,2,12)
   pin(1.818,.239*s,20.623,.106,.079,1,8)

def base():
 zone('01 Basin');part('Plinth')
 pin(0,0,0,37.62,1.01,0,224)
 ring(34.82,37.76,.93,1.23,2,dr=-1.23,n=224)
 ring(34.99,36.55,2.15,.31,1,n=224)
 ring(8.14,34.99,1,.56,7,n=224)
 for j in range(112):
  a=tau*j/112;zone('01 Basin',a);part('Skirt %d'%(j//16))
  ring(36.64,37.92,.17,1.91,1,tau/114,a=0,n=4,dr=-1.34)
  for y in (-.64,0,.64):beam((37.98,y,.19),(36.67,y,2.12),.21,.21,2)
  if j%4==0:
   box(35.89,0,2.45,1.2,1.44,.22,2,.08)
   for s in (-1,1):pin(35.88,s*.52,2.54,.16,.13,0,6)
def ice():
 import numpy as np
 for j in range(7):
  rng=random.Random(130+j);U=rng.uniform
  zone('02 Ice',-pi/2+(j+.5)*D);part('Drift %02d'%j)
  n=166
  x,t=np.meshgrid(np.linspace(10,34.96,n),np.linspace(-D*.47,D*.47,n))
  y=x*np.sin(t);x=x*np.cos(t)
  h=np.zeros_like(x)
  def ridge(a,b,r):
   dx,dy=b[0]-a[0],b[1]-a[1]
   f=np.clip(((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy),0,1)
   dist=np.hypot(x-a[0]-f*dx,y-a[1]-f*dy)
   np.maximum(h,(r*(1-.81*f)-dist*(1.21+.17*np.sin(2*x+y)+.14*np.sin(3*y-x))),out=h)
  for k in range(4):
   a=(U(14,19),U(-3,3));b1=(U(25,33),U(-7,7))
   ridge(a,b1,U(2.12,3.16))
   for l in range(14):
    f=U(.05,.92);p=tuple(u+f*(v-u) for u,v in zip(a,b1))
    q=(p[0]+U(1,4),p[1]+U(1,4)*(-1 if l%2 else 1))
    ridge(p,q,U(1.3,2.06)*(1-f*.48))
  noise=np.random.default_rng(21+j).normal(0,.032,x.shape)
  z=1.64+(h+noise+.08*np.sin(x+y)*np.cos(1.72*y)+.26)*np.clip((D*.47-abs(t))*16,0,1)*np.clip((35-np.hypot(x,y))*.43,0,1)
  v=list(zip(x.flat,y.flat,z.flat));f=[(i,i+1,i+n+1,i+n) for i in range(n*n-n) if i%n!=n-1]
  edge=list(range(n))+list(range(2*n-1,n*n,n))+list(range(n*n-2,n*n-n-1,-1))+list(range(n*n-2*n,0,-n))
  u=len(v);v.extend([(v[p][0],v[p][1],1.42) for p in edge])
  for k,p in enumerate(edge):
   q=edge[k-1];f.append((p,q,u+(k-1)%len(edge),u+k))
  f.append(tuple(reversed(range(u,len(v)))))
  geo(v,f,7)
if not pilot:
 core();base();ice()
 for j in range(7):leg(j);deck(j)
 crown();setup()
 shoot([('overview',(39,-76,66),(0,0,6),82,1.32),
 ('amber',(0,-90,30),(0,0,8),80,1100/687),
 ('blue',(0,-90,30),(0,0,8),80,835/541),
 ('front',(0,-130,13),(0,0,11.1),80,950/438),
 ('tower',(13,-42,27),(0,0,15.65),34,1.66),
 ('crown',(13,-33,22),(2.43,-6.25,19.054),15.5,1.73),
 ('rocker',(29,-24,21),(0,-11.73,15.8),11.39,1.6),
 ('grille',(6,-37,20),(0,-12.58,16.24),8.98,1.32),
 ('mouth',(10,-17,46),(0,0,19.3),19.65,1.08),
 ('injector',(0,-4,47),(0,0,18.28),11.62,1.0),
 ('petal',(2,-13,30),(0,-2.42,18.34),6.7,1.29),
 ('refCup',(11,-22,46),(0,-1.02,19.06),56,16/9),
 ('refYoke',(25,-27,6),(.12,-11.75,16.03),66,16/9),
 ('armor',(0,-40,40),(0,-24.4,6.82),21.84,.71),
 ('coupler',(8,-34,24),(0,-21.7,8.2),12.6,1.52),
 ('port',(-28,-29,7.1),(0,-24.51,6.39),13.7,1.98),
 ('refLow',(-7,-49,12.48),(-10.45,-13,9.5),32,1.6),
 ('refHigh',(13,-45,31),(-2.2,-8,14.47),36,1.6),
 ('refVideo',(0,-57,25),(0,0,21.11),29,16/9),
 ('refArm',(-27,-29,8.4),(0,-24.45,5.88),43,16/9),
 ('hydraulic',(10,-26,31),(6.39,-13.23,10.6),13.6,1.45),
 ('valve',(-29,-26,8.7),(0,-24.18,6.22),12.5,1.65),
 ('gallery',(21,-38,22),(6,-13,11),18,1.6),
 ('saddle',(14,-39,33),(0,-17,10.36),15,1.46),
 ('arm',(-40,-30,12),(0,-23,7),21,1.7),
 ('toe',(23,-44,19),(0,-30,4),15,1.6),
 ('reverse',(-22,-37,5.8),(-7,-16,9.1),20,1.62),
 ('plan',(0,0,98),(0,0,0),80,1)])
