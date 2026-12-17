# External hydraulic packs and panel fasteners.
for i in range(8):
 a=(i+.5)*pi/4
 k=1.15 if i%2==0 else .96
 for zz in [18.8,19.1,20.73,21.05,22.62,23.11]:
  y=18.14-(zz-18.8)*.165
  box(0,y,zz,2.45*k,.27,.087,steel,-.1)
  for j in [-1,1]:rod((j*k,y,zz),(j*k,y+.17,zz),.088,dark,6)
 for j in [-1,1]:
  for x in [.98,1.18]:
   rod((j*x*k,18.3,18.78),(j*x*k,17.52,23.46),.102,steel,8)
  rod((j*.65,18.36,18.7),(j*.65,17.65,23.14),.088,dark,8)
  for zz in [19.4,21.36,21.64,22.06]:
   y=18.37-(zz-18.8)*.166
   box(j*.7,y,zz,.52,.27,.174,steel)
  rod((j*.97,18.4,18.37),(j*.97,20.28,14.96),.19,steel)
  rod((j*.97,18.45,18.37),(j*.97,19.42,16.45),.23,dark)
  box(j*.98,17.6,23.62,.14,.15,.079,red)
 for l in range(14):
  zz=19.3+l*.209
  box(0,18.26-(zz-18.8)*.166,zz,.65,.158,.144,dark)
  box(0,18.36-(zz-18.8)*.166,zz,.63,.071,.028,grey)
 box(0,17.77,22.59,.53,.175,.082,amber)
for i in range(128):
 a=i*tau/128
 for z1 in [17.59,18.28]:
  box(0,16.96,z1,.79,.24,.316,C([steel,grey,steel,steel]))
  for x in [-.28,.28]:
   rod((x,17.06,z1),(x,17.13,z1),.044,dark,6)
 for k in range(5):
  box(0,16.34,16.41+k*.134,.79,.145,.041,steel)
 if i%4==0:
  box(0,16.52,16.66,.29,.26,.074,amber)
 for j in [-1,1]:
  box(j*.17,15,22.71,.27,.26,.33,steel)
  box(j*.17,15,22.91,.2,.18,.06,grey)
for i in range(32):
 a=i*tau/32
 for j in (-1,1):
  for z in [19.2,20.1,21.5,22.06]:
   box(j*.95,16.05,z,.19,.33,.132,steel)
   rod((j*.95,16.21,z),(j*.95,16.31,z),.069,grey,6)
  for l in range(13):
   box(j*1.29,15.36,19.14+l*.246,.133,.52,.063,dark)
for i in range(16):
 a=i*tau/16
 for j in (-1,1):
  for k in range(5):
   rod((j*1.2,20.32,14.1+k*.275),(j*1.2,20.47,14.1+k*.275),.047,grey,6)
  rod((j*.82,17,15.86),(j*.82,20.4,15.86),.046,steel)
  for y in [17,18.7,20.37]:rod((j*.82,y,15.15),(j*.82,y,15.86),.042,steel)
flush('13 | Lift cylinders • tension bands • bolted joints')
