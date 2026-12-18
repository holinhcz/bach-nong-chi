"""blender -b -t 4 --factory-startup --python-exit-code 1 -P thumbnails.py"""
import bpy,os,math
from mathutils import Vector as V
from pathlib import Path
root=Path(__file__).resolve().parent
import json
kind=os.environ['HOUSE']
studio=Path(os.environ['STUDIO'])
catalog=json.loads((studio/'layout.json').read_text())['catalog']
dst=Path(os.getenv('STUDIO',root/'studio'))/'items'
dst.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root.parents[1]/('tep/nha-dat-'+kind+'.blend')))
sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=int(os.getenv('SAMPLES',6))
sc.cycles.use_denoising=False;sc.cycles.max_bounces=2
sc.render.resolution_x=sc.render.resolution_y=342;sc.render.resolution_percentage=100
sc.render.film_transparent=True
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Gallery');sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.93,.93,.93,1);bg.inputs[1].default_value=1.63
for loc,power in [((-2,-4,6),3.71),((5,3,2),1.57)]:
    bpy.ops.object.light_add(type='SUN',location=loc)
    ob=bpy.context.object;ob.rotation_euler=(-V(loc)).to_track_quat('-Z','Y').to_euler()
    ob.data.energy=power;ob.data.angle=.36
bpy.ops.object.camera_add()
cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO'
for idx,(label,keys,angle) in enumerate(sum(catalog,[])):
    if os.getenv("ONLY") and idx+1 not in set(map(int,os.environ["ONLY"].split(","))):continue
    bounds=[]
    for obj in sc.objects:
        if obj.type=='MESH':
            obj.hide_render=obj.name not in keys
            if not obj.hide_render:bounds.extend([obj.matrix_world@V(v) for v in obj.bound_box])
    for key in keys:assert key in sc.objects,key
    center=V([(min(v[i] for v in bounds)+max(v[i] for v in bounds))*.5 for i in range(3)])
    a=math.radians(angle)
    axis=V((math.sin(a),-math.cos(a),.61 if 'Mai_thao_roi' not in keys else .24)).normalized()
    quat=(-axis).to_track_quat('-Z','Y')
    cam.rotation_euler=quat.to_euler();cam.location=center+axis*14
    projected=[quat.inverted()@(v-center) for v in bounds]
    cam.data.ortho_scale=max(max(abs(v.x),abs(v.y)) for v in projected)*2.083
    sc.render.filepath=str(dst/f'item-{idx:02d}.png')
    # Individual meshes use their independent contact shadows. Assemblies
    # keep the full lighting, even when rendered later in the same process.
    mesh=sc.objects[keys[0]].data if len(keys)==1 else None
    solo=mesh.color_attributes.get('_SOLO') if mesh else None
    if solo:
        colors=mesh.color_attributes['Color'].data
        original=[c.color[:] for c in colors]
        for loop,c in zip(mesh.loops,colors):
            c.color=solo.data[loop.vertex_index].color
        mesh.update()
    bpy.ops.render.render(write_still=True)
    if solo:
        for c,rgba in zip(colors,original):c.color=rgba
        mesh.update()
