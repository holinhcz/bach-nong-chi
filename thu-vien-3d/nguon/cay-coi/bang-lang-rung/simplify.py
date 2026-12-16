"""Blender helper. Collapse the closed trunk surface while keeping the forks."""
import sys
import bpy
import numpy as np

path, target = sys.argv[-2:]
with np.load(path) as data:
    mesh = bpy.data.meshes.new('Trunk')
    mesh.from_pydata(data['points'].tolist(), [], data['faces'].tolist())
    mesh.update()
tree = bpy.data.objects.new('Heartwood', mesh)
bpy.context.collection.objects.link(tree)
dec = tree.modifiers.new('Reduce', 'DECIMATE')
dec.ratio = int(target) / len(mesh.polygons)
dec.use_collapse_triangulate = True
result = tree.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
np.savez(path, points=[v.co[:] for v in result.vertices],
         faces=[f.vertices[:] for f in result.polygons])
