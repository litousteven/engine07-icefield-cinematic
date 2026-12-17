for i in range(32):
 a=i*tau/32
 for j in range(4):
  x=(j-1.5)*.57
  box(x,13.43,20.8,.52,.33,4.7,C([steel,steel,grey,dark]))
  for k in range(8):
   box(x,13.68,18.6+.57*k,.48,.13,.51,C([grey,steel,steel,dark]))
  rod((x,13.7,22),(x,12.7,23.8),.085,grey)
 for z in [18.5,20,22.2]:
  box(0,13.83,z,2.52,.23,.13,grey)
 for j in [-1,1]:
  rod((j*1.14,14.4,18),(j*.87,13.95,21.8),.18,steel)
  rod((0,14.16,20),(j,14.16,21.4),.072,grey)
  box(j*.87,14.15,21.8,.38,.48,.44,grey)
  box(j*1.1,13.8,19,.085,.86,1.9,dark)
 box(0,14.1,21.43,2.1,.4,.18,steel)
 box(0,14.32,21.5,.65,.1,.036,C([amber,dark,blue]))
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
  h=U(.3,3)
  box(0,y,h*.5,1.4,2,h,steel);box(0,y,h,1.45,2.1,.13,ice)
  box(0,y+1.02,h*.7,.9,.03,.09,C([amber,blue,dark]))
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
