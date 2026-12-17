# Small, aligned compounds, linked by snow tracks and pipeline trestles
random.seed(1701)
for i in range(8):
 a=(i+.5)*tau/8
 for j in [-1,1]:
  rod((j*.105,50,1.32),(j*.105,155,1.32),.078,steel)
 for k in range(36):
  y=52+2.9*k
  box(0,y,.62,.15,.22,1.31,grey)
  box(0,y,1.23,.61,.17,.18,dark)
  if k%6==0:box(.24,y,1.38,.054,.079,.051,amber)
 for y in [65,91,122]:
  x=C([-1,1])*U(3.7,5.3)
  box(x,y,.024,9,7,.068,grey)
  box(x,y,.06,8.73,6.81,.044,ice)
  box(x,y,.095,.48,7,.021,grey)
  for j in [-1,1]:
   for k in range(5):
    X=x+j*U(1.39,2.31);Y=y-2.25+k*1.14;h=U(.28,.8);w=U(1.42,2.04)
    box(X,Y,h/2,w,.85,h,steel);box(X,Y,h,w+.06,.88,.053,ice)
    box(X,Y+.433,h*.63,w*.78,.019,.036,C([dark,amber,steel]))
    for g in [-1,1]:box(X+g*.36,Y,h+.08,.24,.37,.11,grey)
   for l in range(3):
    rod((x+j*3.43,y-l,.09),(x+j*3.43,y-l,1.23),.36,grey,12)
    rod((x+j*3.43,y-l,1.23),(x+j*3.43,y-l,1.26),.37,ice,12)
  for k in range(3):
   X=x+1.89+k*.44
   rod((X,y+3,.15),(X,y+3,2.51),.125,dark)
   rod((X,y+3,2.51),(X,y+3,2.55),.126,red)
 a=i*tau/8
 if i:
  box(0,95,.027,1.74,90,.056,grey)
  for j in (-1,1):
   box(j*.49,95,.063,.32,90,.028,ice)
   for k in range(32):
    box(j*.89,51+2.79*k,.17,.066,.095,.33,steel)
    if k%5==0:box(j*.89,51+2.79*k,.35,.065,.11,.04,amber)
  box(0,33,.63,2.7,31,.38,steel)
  for j in (-1,1):
   box(j*1.31,33,.95,.08,31,.24,grey)
   for k in range(9):box(j*.95,20+3.26*k,-2.65,.24,.56,6.7,grey)
# Low ridges breaking up the plain beyond the pit.
for k in range(950):
 a=U(.078,tau-.078);Y=U(55,158);X=0
 if abs(sin(8*a))<.17:continue
 w=U(.22,1.1);h=U(.07,.56);d=U(.47,2.84)
 V=[pt(-w,Y-d,-.05),pt(w,Y-d,-.05),pt(w,Y+d,-.05),pt(-w,Y+d,-.05),pt(-w*.28,Y,h),pt(.47*w,Y,h*.85)]
 add(V,[(0,4,5,1),(1,5,2),(2,5,4,3),(3,4,0)],ice)
flush('10 | District heating • stacks • roof plant')
