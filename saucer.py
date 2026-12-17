"""Geometry in 100-unit diameter normalisation, modelled against reference 12."""

def lathe(profile, material, n=128):
 for idx in range(n):
  t=idx*tau/n;u=(idx+1)*tau/n
  prism([(rho*sin(g),-rho*cos(g),z) for g in (t,u) for rho,z in profile],material)
def loft(sections,mat):
 rings=[]
 for (y,zt,width,zb,foot) in sections:
  section=[(-foot,zb),(foot,zb),(foot,zt-.85),(width,zt),(width*.73,zt+.26),(-width*.73,zt+.26),(-width,zt),(-foot,zt-.85)]
  rings.append([pt(x,y,z) for x,z in section])
 n=len(rings[0]);end=n*(len(rings)-1)
 faces=[tuple(reversed(range(n))),tuple(range(end,end+n))]
 for k in range(0,end,n):
  faces.extend([(k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i) for i in range(n)])
 add(sum(rings,[]),faces,mat)
def wedge(poly,half,material):
 prism([pt(x,y,z) for x in (-half,half) for y,z in poly],material)
def solid_ring(R,z,h,m,n=96):
 V=[(R*cos(i*tau/n),R*sin(i*tau/n),y) for y in (z,z+h) for i in range(n)]
 prism(V,m)

# Sunken forecourt rim and single stepped crown.
lathe([(46.8,-6),(50.7,-2.7),(50.2,-.28),(49.2,.68),(47.6,.5),(46.25,-1.55),(46.25,-6)],grey)
ring(49,-7,1,dark)
lathe([(13,-6),(17.1,7.2),(19,10.1),(16.9,12.1),(16.2,15.2),(16.95,15.45),(16.95,16.16),(15.65,16.5),(15.72,17.04),(16.6,17.3),(16.55,18.45),(15.76,18.82),(15,21.5),(15.2,22.4),(14.52,23.05),(12,23.05),(11.75,22.57),(12,15.6),(10,-6)],steel)
ring(16.7,17.3,.64,grey,15.5)
ring(16.92,18.05,.47,grey,15.5)
ring(15.22,22.48,.22,grey,12)
ring(11.96,22.35,.38,grey,11.47)
flush('01 | Armoured saucer rim and crown')
for i in range(8):
 a=i*pi/4
 k=.92 if i%2==0 else .44
 stations=[(14,13.4,2.55,-5,4.4),(18,12.2,3.3,-5,4.7),(24,9.8,4.4,-4.8,5.1),
           (32,6.4,5.25,-3.5,5.6),(41,3.65,5.55,-2.3,5.85),(46.8,1.85,5.6,-1.8,6.1),(51.3,.5,4.3,-1.35,5.12)]
 loft([(y,z,w*k,b,p*k) for y,z,w,b,p in stations],steel)
 for (y,z,w,_,_),(y1,z1,w1,_,_) in zip(stations,stations[1:]):
  for d in (-1,1):
   prism([pt(d*x,r,h+dz) for dz in(-.24,.11) for x,r,h in [(w*.39*k,y+.12,z+.3),(w*.94*k,y+.12,z+.15),(w1*.94*k,y1-.12,z1+.15),(w1*.39*k,y1-.12,z1+.3)]],C([grey,grey,steel]))
   rod((d*w*.48*k,y,z+.47),(d*w1*.48*k,y1,z1+.47),.13,dark)
   rod((d*w*.36*k,y,z+.48),(d*w1*.36*k,y1,z1+.48),.078,rust)
 loft([(42,3.9,2.48,.5,3.44),(45,3.3,5.34,.2,5.8),(49.7,2,5.11,-.3,5.55),(52.4,.58,3.12,-.65,3.99)],dark)
 wedge([(15.5,12.2),(15.32,22.85),(16.55,24.35),(17.28,23.75),(18.1,18.8),(19.85,15),(23.75,10.15),(20,10.7)],1.21*k,grey)
 wedge([(16.8,13),(17,20.15),(17.47,21.38),(17.81,18.93),(19.62,15.08),(22.33,11.15),(21.88,10.63)],.65*k,steel)
 box(0,18.52,17.35,.48,.51,.17,amber)
 # Arch roof between arms. The spring line and landing at each arm
 # leave a hollow, through-going service bay below this shell.
 a=i*pi/4
 roof=[(18,3.62,11.65,5.1),(21,4.4,10.85,6.0),(25,5.55,9.6,6.2),
       (29.5,6.72,8.3,6.4),(34.6,8.2,6.7,5.8),(36.1,8.74,6.25,5.55)]
 for (rad,w,z,rise),(r1,w1,z1,rise1) in zip(roof,roof[1:]):
  for j in range(18):
   ts=[pi*j/18,pi*(j+1)/18]
   prism([pt(ww*cos(t),rr,zz-hh*(1-sin(t))+dz)
          for dz in (-.6,0) for rr,ww,zz,hh,t in
          [(rad,w,z,rise,ts[0]),(rad,w,z,rise,ts[1]),(r1,w1,z1,rise1,ts[1]),(r1,w1,z1,rise1,ts[0])]],grey if j%6<2 else steel)
 for j in range(18):
  ts=[pi*j/18,pi*(j+1)/18]
  rad,w,z,h=roof[-1]
  prism([pt(w*cos(t),rr,z-h*(1-sin(t))+dz) for dz in (-.95,.12)
         for rr,t in [(rad-.24,ts[0]),(rad-.24,ts[1]),(rad+.23,ts[1]),(rad+.23,ts[0])]],grey)
flush('11 | Eight tapered load arms • anchor shoes • arched bays')
solid_ring(11.44,21.9,.17,dark)
for j in range(-21,22):
 for i in range(-21,22):
  x,y=i*.52+(j%2)*.26,j*.52
  q=hypot(x,y)
  if q>11.31:continue
  a=0
  box(x,y,22.16+.34*(q/11.44)**2,.40,.40,.17,C([steel,grey,grey,blue,dark]))
  box(x,y,22.24+.34*(q/11.44)**2,.19,.18,.027,C([white,grey,blue,blue]))
for i in range(128):
 a=i*tau/128
 box(0,49.63,.12,2.36,.46,.47,C([grey,grey,steel]))
 if i%4==0:
  box(0,49.56,.48,.34,.41,.15,steel)
  box(0,49.57,.56,.1,.15,.01,red)
flush('12 | Circular matrix • perimeter armour')
