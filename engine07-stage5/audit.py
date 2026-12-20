"""Check physical surface contacts for loose mesh islands in the seven repeating bays."""
import bpy as bpy, math,sys,os
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
from itertools import combinations
prefix=('20 Gallery','30 Arm')
# One radial slice plus adjacent edges. Pass -- all for complete assembly.
full='all' in sys.argv
trees={};index={};names={};pts={};parent={};serial=0
def root(i):
 while parent[i]!=i:
  parent[i]=parent[parent[i]];i=parent[i]
 return i
def link(i,j):
 i=root(i);j=root(j)
 if i!=j:parent[max(i,j)]=min(i,j)
graph=bpy.context.evaluated_depsgraph_get()
for o in bpy.context.scene.objects:
 if o.type!='MESH' or o.name.startswith('02 Ice'):continue
 if not full and o.name.startswith(prefix) and o.users_collection[0].name[-2:] not in ('00','06','01'):continue
 if "bevel" in sys.argv:o=o.evaluated_get(graph)
 m=o.data;v=[o.matrix_world@a.co for a in m.vertices];f=[tuple(a.vertices) for a in m.polygons]
 start=serial;serial+=len(v)
 for i in range(start,serial):parent[i]=i
 for e in m.edges:
  a,b=e.vertices;link(start+a,start+b)
 index[o.name]=[root(start+x[0]) for x in f]
 for i,p in enumerate(v):
  key=root(start+i);names[key]=o.name
  if key not in pts:pts[key]=[]
  pts[key].append(p)
 trees[o.name]=BVHTree.FromPolygons(v,f,epsilon=0.00005)
hits=Counter()
for n,t in trees.items():
 a=index[n]
 for i,j in t.overlap(t):
  if i<j and a[i]!=a[j]:link(a[i],a[j])
for n,k in combinations(trees,2):
 pairs=trees[n].overlap(trees[k])
 if not pairs:continue
 for i,j in pairs:link(index[n][i],index[k][j])
 if full or n.startswith(('20 Gallery 00','30 Arm 00')) or k.startswith(('20 Gallery 00','30 Arm 00')):hits[n+' <> '+k]=len(pairs)
groups=defaultdict(list)
for i in names:groups[root(i)].append(i)
main=max(groups,key=lambda i:len(groups[i]))
def test(k):
 return full or names[k].startswith( ('20 Gallery 00','30 Arm 00'))
print('ISLANDS',len(names),'main',len(groups[main]),'unlinked groups in scope:')
for r,L in groups.items():
 if r==main or not any(test(k) for k in L):continue
 p=pts[L[0]];a=sum(p[1:],p[0].copy())/len(p)
 print('GAP',len(L),names[L[0]],*(round(t,3) for t in a))
print('contacts of interest')
for n,count in hits.most_common():
 if any(x in n for x in ('08A Rod','Bell crank','10H Servo','25 Rocker','06 Bifurcated','Diamond frame','Coupling','Door','Crosshead')):print('HIT',count,n)




if full:
 print('Unlinked islands',len(names)-len(groups[main]))
 for family,socket in [('08 Lift cylinder','07 Clevis'),('08A Rod','08 Apron cylinder'),('10H Servo rods','10E Diagonal servos')]:
  contacts=[n for n in hits if family in n]
  bad=[n for n in contacts if socket not in n]
  print(family, 'mount pairs',len(contacts)-len(bad),'unexpected overlaps',len(bad))
  for n in bad:print('CHECK',n)
 print('Leg crank versus curved web',sum('10 Bell crank' in n and '14 Curved bay' in n for n in hits))
 print('Door versus curved web',sum('05 Door' in n and '14 Curved bay' in n for n in hits))

 for group,other in [('08 Lift cylinder','06 Pins'),('10 Head grille','41 Crown'),('03 Sling','10 Drum'),('05 Annular emitters','01 Main splitter'),('01 Main splitter','01B Igniter'),('06 Bifurcated collector','05 Annular emitters')]:
  overlaps=[key for key in hits if group in key and other in key]
  print('PAIR',group,other,len(overlaps))
