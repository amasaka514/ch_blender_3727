import bpy, sys, json, os

out = sys.argv[sys.argv.index('--') + 1]
objs = {}
for o in bpy.data.objects:
    objs[o.name] = [o.type, o.parent.name if o.parent else None, tuple(round(v, 4) for v in o.location), tuple(round(v, 4) for v in o.dimensions)]
mats = sorted(m.name for m in bpy.data.materials)
cols = sorted(c.name for c in bpy.data.collections)
meshes = len(bpy.data.meshes)
tris = sum(len(p.vertices) for o in bpy.data.objects if o.type == 'MESH' for p in o.data.polygons)
cams = sorted(c.name + ':' + str(round(c.lens, 2)) for c in bpy.data.cameras)
scene = {'engine': bpy.context.scene.render.engine, 'res': [bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y],
         'samples': getattr(bpy.context.scene.cycles, 'samples', None)}
json.dump({'file': bpy.data.filepath, 'blender': bpy.app.version_string, 'objects': objs, 'materials': mats, 'collections': cols,
           'mesh_datablocks': meshes, 'polygon_count': tris, 'cameras': cams, 'scene': scene}, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print('WROTE', out, len(objs), 'objects', len(mats), 'materials')
