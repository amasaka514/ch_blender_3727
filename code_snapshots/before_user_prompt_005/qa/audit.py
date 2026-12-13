import bpy as b, os, json, itertools, collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=b.context.scene
root=Path(__file__).resolve().parent
dg=b.context.evaluated_depsgraph_get()
O=list(s.objects)
def count(prefix):return sum(o.name.startswith(prefix) for o in O)
def owner(o):return o.parent.name if o.parent else o.users_collection[0].name
def name(o):return o.name.split('.')[0]
T={}; L=[]; G=set()
for o in O:
 if o.type not in ['MESH','CURVE','FONT'] or o.hide_render:continue
 e=o.evaluated_get(dg)
 v=[e.matrix_world@Vector(p) for p in e.bound_box]
 lo=tuple(map(min,zip(*v)));hi=tuple(map(max,zip(*v)))
 L.append((lo,hi,o))
 if name(o) in ['Crown','Crown instance','Hedges']:G.add(o)
# Mesh coordinates differ per object, convert to world space once on demand.
def world(o):
 if o not in T:
  e=o.evaluated_get(dg);m=e.to_mesh()
  T[o]=BVHTree.FromPolygons([e.matrix_world@p.co for p in m.vertices],[f.vertices[:] for f in m.polygons])
  e.to_mesh_clear()
 return T[o]
L.sort(key=lambda r:r[0][0]);pairs=[];dist={};tests=0
for i,(a,bx,o) in enumerate(L):
 for c,d,p in L[i+1:]:
  if c[0]>bx[0]+.05:break
  dep=[min(bx[k],d[k])-max(a[k],c[k]) for k in range(3)]
  gap=max(0,-min(dep))
  if gap>.05:continue
  for u in [o,p]:dist[u]=min(gap,dist.get(u,1))
  if gap<.0001 and o not in G and p not in G:
   tests+=1
   if world(o).overlap(world(p)):pairs.append((o,p,min(dep)))
out=['group A\tobject A\tgroup B\tobject B\tmin AABB overlap mm']
for o,p,z in pairs:out.append(f'{owner(o)}\t{o.name}\t{owner(p)}\t{p.name}\t{1000*z:.3f}')
(root/'contacts.tsv').write_text('\n'.join(out),encoding='utf8')
D=dict(blender=b.app.version_string,objects=len(O),materials=len(b.data.materials),collections=len(b.data.collections),main_camera=s.camera.name,lens_mm=s.camera.data.lens,exposure=s.view_settings.exposure,resolution=[s.render.resolution_x,s.render.resolution_y],samples=s.cycles.samples,scale_errors=[o.name for o in O if any(abs(x-1)>1e-6 for x in o.scale)],action_count=len(b.data.actions),animated=[o.name for o in O if o.animation_data],linked_libraries=len(b.data.libraries),image_textures=[n.name for m in [*b.data.materials,s.world] if m.node_tree for n in m.node_tree.nodes if n.type in ['TEX_IMAGE','TEX_ENVIRONMENT']],counts={n:count(n) for n in ['DC terminal','Quick guide','EV coating','Lane divider','Module','Truss','Aurora touring','Power distribution','Garden','Office','Broadleaf','Liquid cooled','Connector housing','Inlet tub','Flush painted','Liftback','Wraparound','Streetlight']},bounds_checked=len(L),vegetation_meshes_excluded_from_triangle_test=len(G),candidate_pairs=tests,surface_contacts=len(pairs),isolated_bounds_over_5mm=[o.name for _,_,o in L if dist.get(o,1)>.005],wheel_bottom_mm=[round(a[2]*1000,3) for a,_,o in L if name(o)=='Tyre'],cross_assembly=collections.Counter(' + '.join(sorted([name(o),name(p)])) for o,p,z in pairs if owner(o)!=owner(p) and z>.0003))
(root/'audit.json').write_text(json.dumps(D,indent=2),encoding='utf8')
print(json.dumps(D))

touching={o for pair in pairs for o in pair[:2]}
print('No triangle crossing',collections.Counter(name(o) for _,_,o in L if o not in touching and o.type!='FONT'))
isolated={}
for a,bx,o in L:
 if o in touching or o in G or o.type=='FONT':continue
 e=o.evaluated_get(dg);m=e.to_mesh();V=[e.matrix_world@v.co for v in m.vertices];e.to_mesh_clear()
 near=[p for c,d,p in L if p!=o and p not in G and all(min(bx[k],d[k])-max(a[k],c[k])>-.015 for k in range(3))]
 z=min([(world(p).find_nearest(v)[3],name(p)) for v in V for p in near],default=(1,'none'))
 if z[0]>.00015:isolated[o.name]=(round(z[0]*1000,3),z[1])
print('Separated',isolated)
D['nearest_vertex_gap_over_0.15mm_no_surface_contact']=isolated
D['camera_lenses_mm']={o.name:o.data.lens for o in O if o.type=='CAMERA'}
D['lights']={o.name:o.data.type for o in O if o.type=='LIGHT'}
D['sky_nodes']=[n.type for n in s.world.node_tree.nodes]
D['paving_top_mm']=[round(t[2]*1000,3) for a,t,o in L if name(o)=='EV coating']
D['station_numbers']=[o.name for o in O if name(o).startswith('DC terminal')]
D['vehicle_terminal_contacts']=[(o.name,p.name,round(z*1000,4)) for o,p,z in pairs if {owner(o),owner(p)}=={'DC terminal 02','Aurora touring EV'}]
D['car_and_charger_text']=sorted(set(o.data.body for o in O if o.type=='FONT'))
D['parented_objects']=sum(o.parent!=None for o in O)
D['linked_crown_mesh_count']=len(set(o.data.name for o in G if name(o).startswith('Crown')))
def probe(filepath):
 rows=[r.split('\t') for r in filepath.read_text(encoding='utf8').splitlines()[1:]]
 def tally(a,b):
  return sum(1 for _,x,_,y,_ in rows if (x.split('.')[0] in a and y.split('.')[0] in b) or (x.split('.')[0] in b and y.split('.')[0] in a))
 return {
 'cable_vs_supports':tally(['Liquid cooled DC cable'],['Base shoe','Pier','Anchor','Guard','Bollard base','Laminated column']),
 'tire_vs_shell':tally(['Tyre'],['Sculpted monocoque']),
 'hinge_vs_shell_or_seal':tally(['Swing link'],['Sculpted monocoque','Inlet seal']),
 'lid_vs_shell_or_seal':tally(['Inner weather shield','Flush painted cover'],['Sculpted monocoque','Inlet seal']),
 'lighting_vs_wood':tally(['Streetlight','Luminaire'],['Trunk','Branch']),
 'guard_vs_flex_boot':tally(['Handle guard'],['Flexible boot rib','Strain relief']),
 'indicator_vs_screw':tally(['Indicator housing'],['Socket screw']),
 'column_vs_cantilever':tally(['Laminated column'],['Cantilever','Bottom flange']),
 'curb_vs_adjacent':sum(1 for ga,x,gb,y,_ in rows if ga!=gb and 'Curb' in (x.split('.')[0],y.split('.')[0]) and 'Road base' not in (x,y)),
 }
D['targeted_checks']={f:probe(root/f) for f in ['before.tsv','contacts.tsv']}
def projection(o,axis):
 m=o.evaluated_get(dg);vs=[(m.matrix_world@Vector(v)).dot(axis) for v in m.bound_box]
 return min(vs),max(vs)
D['canopy_joint_normal_overlap_mm']={}
for o,p,z in pairs:
 if {name(o),name(p)} not in [{'Cantilever','Front valance'},{'Cantilever','Purlin'}]:continue
 axis=o.matrix_world.to_3x3()@Vector((0,1,0) if name(o)=='Front valance' or name(p)=='Front valance' else (0,0,1))
 a,c=projection(o,axis);d,e=projection(p,axis)
 D['canopy_joint_normal_overlap_mm'][o.name+' / '+p.name]=round((min(c,e)-max(a,d))*1000,5)
(root/'audit.json').write_text(json.dumps(D,indent=2),encoding='utf8')
print('Targeted checks:',D['targeted_checks'])
print('Maximum canopy contact depth mm:',max(D['canopy_joint_normal_overlap_mm'].values()))


