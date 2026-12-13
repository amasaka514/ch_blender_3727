import bpy as b,ast,pathlib,collections
s=b.context.scene
src=pathlib.Path(b.data.filepath).with_name('solution.py').read_text(encoding='utf-8-sig')
a=ast.parse(src)
print('imports',[ast.unparse(x) for x in ast.walk(a) if isinstance(x,(ast.Import,ast.ImportFrom))])
print('calls',sorted(set(ast.unparse(x.func) for x in ast.walk(a) if isinstance(x,ast.Call))))
print('drivers',[(o.name,len(o.animation_data.drivers)) for prop in b.data.bl_rna.properties if prop.type=='COLLECTION' for o in getattr(b.data,prop.identifier) if getattr(o,'animation_data',None)])
g=b.context.evaluated_depsgraph_get()
for o in s.objects:
 if o.name.startswith(('Optic','Charge indicator','Lid clevis')):
  m=o.evaluated_get(g).data
  print('area',o.name,min(p.area for p in m.polygons),sum(p.area==0 for p in m.polygons))
for root in [o for o in s.objects if o.type=='EMPTY' and o.name.startswith(('DC terminal','Quick guide','Power distribution','Garden','Service instructions','Truss'))]:
 print(root.name,sorted((round(min((o.matrix_world@__import__('mathutils').Vector(v)).z for v in o.bound_box),6),o.name) for o in root.children if o.type!='EMPTY')[:4])
