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
points = np.array([v.co[:] for v in result.vertices])
faces = np.array([f.vertices[:] for f in result.polygons])
# Relax only the few triangles that may fold at buried root tips during collapse.
from mathutils.bvhtree import BVHTree
for iteration in range(12):
    tree = BVHTree.FromPolygons(points.tolist(),faces.tolist(),all_triangles=True)
    folded = {i for i,j in tree.overlap(tree) if not set(faces[i]).intersection(faces[j])}
    if not folded:
        break
    old = points.copy()
    for v in np.unique(faces[list(folded)]):
        adjacent = np.unique(faces[np.any(faces==v,axis=1)])
        points[v] = .55*old[v] + .45*old[adjacent].mean(axis=0)
else:
    raise ValueError('Unresolved intersection in trunk')
np.savez(path,points=points,faces=faces)
