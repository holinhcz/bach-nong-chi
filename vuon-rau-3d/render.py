import bpy,sys,os,math,numpy as np
from pathlib import Path
from mathutils import Vector
work=Path(os.environ['TMPDIR'])
def render(key):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(work/(key+'.glb')))
    sc=bpy.context.scene
    obs=list(sc.objects)
    sc.world=bpy.data.worlds.new('Sky')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.71,.81,.98,1)
    sc.world.node_tree.nodes['Background'].inputs[1].default_value=.82
    for xyz,energy,size,shade in [((-4,-4,6),4.7,.21,(1,.93,.77)),((1,3,3.6),2.55,.32,(1,1,.82)),((3,-2,1),.71,.5,(.98,1,1))]:
        bpy.ops.object.light_add(type='SUN',location=xyz)
        sun=bpy.context.object
        sun.rotation_euler=(-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
        sun.data.energy=energy
        sun.data.color=shade
        sun.data.angle=size
    sc.render.engine='CYCLES'
    sc.cycles.samples=14 if len(key)>3 else 9
    sc.cycles.max_bounces=2
    sc.cycles.use_denoising=False
    sc.render.film_transparent=True
    sc.render.resolution_percentage=100
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.image_settings.file_format='WEBP'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.image_settings.quality=92
    bpy.ops.object.camera_add()
    cam=sc.camera=bpy.context.object
    cam.data.type='ORTHO'
    def snap(name,focus,eye,res):
        sets=[]
        for o in obs:
            o.hide_render=bool(focus and o.data.name!=focus)
            if o.hide_render:continue
            xyz=np.empty(len(o.data.vertices)*3,np.float32)
            o.data.vertices.foreach_get('co',xyz)
            sets.append(xyz.reshape(-1,3))
        if not sets:return
        pos=np.concatenate(sets)
        rot=(-Vector(eye)).to_track_quat('-Z','Y')
        q=pos@np.array(rot.to_matrix())
        center=rot@Vector((q.min(0)+q.max(0))/2)
        cam.rotation_euler=rot.to_euler()
        cam.location=center+Vector(eye).normalized()*7
        cam.data.ortho_scale=float(max(np.ptp(q,axis=0)[:2]))*1.06
        sc.render.resolution_x=sc.render.resolution_y=res
        sc.render.filepath=str(Path.cwd()/'dist/pics'/(name+'.webp'))
        bpy.ops.render.render(write_still=True)
    print("MESH",key,[(x.name,x.data.name) for x in obs],flush=True)
    if len(key)>3:
        o=obs[0];pts=o.data.vertices
        a,b=pts[0].co.copy(),pts[min(58,len(pts)-1)].co.copy()
        d=(b-a).normalized()
        if key.endswith('Leaf'):eye=(.15,-.31,1)
        if key.endswith('Fruit'):eye=(.25,-1,-.42 if key.startswith('1-2') else .20)
        if key.endswith('Bloom'):eye=(d.x,d.y,.65 if key[0]!='5' else -.55)
        snap(key,None,eye,475)
        return
    snap(key,None,(.51,-1,.8 if key[0]=='4' else .32),850 if key[-1]=='2' else 570)
for key in sys.argv[sys.argv.index('--')+1:]:render(key)
