import bpy as b,bmesh,collections,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=b.context.scene; O=list(s.objects);g=b.context.evaluated_depsgraph_get()
print('scene',b.data.filepath,len(O),s.camera.name,s.camera.data.type,s.camera.data.lens,s.render.engine,s.cycles.samples,s.cycles.use_denoising,s.view_settings.exposure,s.render.resolution_x,s.render.resolution_y)
print('world',[n.type for n in s.world.node_tree.nodes],[(o.name,o.data.energy,list(o.rotation_euler)) for o in O if o.type=='LIGHT'])
print('external',list(b.data.libraries),[(i.name,i.source) for i in b.data.images],len(b.data.actions),[o.name for o in O if o.animation_data])
print('scale',[(o.name,list(o.scale)) for o in O if any(abs(v-1)>.001 for v in o.scale)],'negative',sum(min(o.scale)<0 for o in O))
print('text',sorted(set(o.data.body for o in O if o.type=='FONT')))
for m in b.data.materials:
 if m.node_tree:
  q=m.node_tree.nodes.get('Principled BSDF')
  if q:print('mat',m.name,m.users,[(k,round(q.inputs[k].default_value,3)) for k in ['Roughness','Metallic','Transmission Weight','Coat Weight']],[n.type for n in m.node_tree.nodes])
T={};B={};bad=collections.Counter()
for o in O:
 p=o.parent.name if o.parent else '-'; c=o.users_collection[0].name
 if o.type=='EMPTY':print('root',c,o.name,len(o.children));continue
 if o.type not in ['MESH','CURVE']:continue
 e=o.evaluated_get(g);m=e.to_mesh();v=[e.matrix_world@u.co for u in m.vertices]
 if not v:continue
 lo,hi=[[f(a) for a in zip(*v)] for f in (min,max)];B[o.name]=lo,hi
 print('bounds',c,p,o.name,o.data.users,len(v),o.active_material.name if o.active_material else '-',*[round(x,5) for x in lo+hi])
 if c[:2] in ['01','02','03','04'] and len(v)<100000:T[o.name]=BVHTree.FromPolygons(v,[f.vertices[:] for f in m.polygons])
 if o.type=='MESH':
  bm=bmesh.new();bm.from_mesh(m)
  boundary=sum(not a.is_manifold for a in bm.edges);flip=sum(a.is_manifold and not a.is_contiguous for a in bm.edges);zero=sum(a.calc_area()<1e-12 for a in bm.faces);vol=bm.calc_volume(signed=True)
  if boundary or flip or zero or vol<0:
   print('suspect',c[:2],o.name,boundary,flip,zero,vol);bad[(c[:2],o.name.split('.')[0],bool(boundary),bool(flip),bool(zero),vol<0)]+=1
  bm.free()
 e.to_mesh_clear()
print('summary',bad)
for a in T:
 if not a.startswith(('Tyre','DC power','Liquid cooled','Coupler','Guard','Sign post','Foot plate','Wheel stop','Cantilever','Frame','Charging port','Holster')):continue
 for d in T:
  if a==d or any(x>y or z>w for x,w,z,y in zip(*B[a],*B[d])):continue
  n=len(T[a].overlap(T[d]))
  if n: print('cross',a,'/',d,n)
