import bpy as b, math
s=b.context.scene
assert not b.data.libraries
assert not any(i.filepath for i in b.data.images if i.source=='FILE')
for title in ('20 Gallery','30 Arm','25 Rocker','51 Petal'):
 cols=[c for c in b.data.collections if c.name.startswith(title)]
 assert len(cols)==7
 print(title,[len(c.objects) for c in cols])
assert not [m for m in b.data.meshes if m.validate()]
def meshpoints(o):
 return (o.matrix_world@v.co for v in o.data.vertices)
for i in range(7):
 obj=b.data.objects['20 Gallery %02d | 01 Undercroft'%i]
 top=lambda r:max(p.z for p in meshpoints(obj) if abs(math.hypot(p.x,p.y)-r)<.001)
 slope=math.degrees(math.atan((top(13.1)-top(16.68))/3.58))
 assert abs(slope-20)<.01
 print('Sector',i,'Z',round(top(13.1),3),round(top(16.68),3),'pitch',round(slope,3))
print('meshes, polygons, cameras:',len(b.data.meshes),sum(len(m.polygons) for m in b.data.meshes),len(b.data.cameras))
print('Max Z',max(p.z for o in s.objects if o.type=='MESH' for p in meshpoints(o)))

assert len([c for c in b.data.collections if c.name.startswith('41 Crown')])==14
assert len([o for o in b.data.objects if '08 Lift cylinder' in o.name])==14
assert len([o for o in b.data.objects if '05 Annular emitters' in o.name])==7
print('COLLECTIONS',len(b.data.collections))
