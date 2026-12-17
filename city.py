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
for ob in list(s.objects):
 if ob.name.startswith('08') and ob!=jet:
  ob.location.z=13
  ob.scale=(.39,.39,3)
for X,Y in [(-390,411),(-290,360),(-206,268)]:
 cp=jet.copy();cp.animation_data_clear();cp.location=(X,Y,4);cp.scale=(.28,.28,3);s.collection.objects.link(cp)
