# Blender: watertight revolved clay body with rounded lip and underfoot recess.
import bpy, math, sys, pathlib, bmesh
from mathutils import Vector
out=pathlib.Path(sys.argv[sys.argv.index('--')+1]); tex=out/'textures'
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
P={
'chen-ga': (0.056,0.055,[(0,5),(.35,5),(.40,4.5),(.415,.9),(.43,0),(.52,0),(.54,1.2),(.53,6.5),(.64,11),(.77,20),(.89,32),(.97,44),(1,52),(1,53.4),(.988,54.5),(.969,54.6),(.953,53.8),(.945,52),(.915,44),(.84,33),(.73,23),(.61,16),(.44,12),(.23,11),(0,11)]),
'chen-lam':(0.058,0.052,[(0,5),(.38,5),(.41,4.5),(.42,1),(.435,0),(.52,0),(.54,1.15),(.54,5.8),(.68,10),(.84,20),(.93,31),(.98,42),(1,48),(1,50.1),(.985,51.5),(.966,51.5),(.953,50.2),(.945,48),(.927,41),(.876,31),(.79,22),(.66,15),(.48,11.5),(.23,10.5),(0,10.5)]),
'dia-ga':(0.112,0.025,[(0,6),(.47,6),(.49,5),(.50,.7),(.513,0),(.558,0),(.57,.8),(.572,5),(.62,6.2),(.70,8.3),(.77,11.7),(.85,15.8),(.95,19.8),(.995,22),(1,23),(.996,24),(.984,24.7),(.967,24.7),(.94,23.7),(.86,20.7),(.78,17),(.71,13.6),(.63,11.5),(.48,11),(.22,10.8),(0,10.8)]),
'dia-lam':(0.103,0.030,[(0,6),(.44,6),(.46,5),(.47,1),(.482,0),(.54,0),(.552,1),(.553,5.5),(.63,7.2),(.71,10),(.77,15),(.83,21),(.95,25.5),(.994,27),(1,28.4),(.994,29.6),(.98,30),(.965,29.5),(.935,29),(.865,26.2),(.811,23),(.755,17.7),(.69,14),(.60,12),(.45,11.5),(.23,11.5),(0,11.5)]),
'to-ga':(0.102,0.074,[(0,6),(.35,6),(.37,5.6),(.385,1),(.40,0),(.47,0),(.49,1),(.49,7),(.63,12),(.75,22),(.86,36),(.94,50),(.986,64),(1,70.9),(1,72.4),(.99,73.6),(.978,74),(.964,73.4),(.954,71),(.937,64),(.89,50),(.81,37),(.70,25),(.57,17),(.44,13.5),(.24,12.5),(0,12.5)]),
'to-lam':(0.089,0.084,[(0,6),(.39,6),(.41,5.5),(.42,1),(.44,0),(.52,0),(.536,1),(.54,7),(.68,13),(.81,26),(.90,40),(.955,55),(.983,67),(1,80),(1,82),(.984,83.5),(.963,83.5),(.947,82),(.941,80),(.923,68),(.894,55),(.84,41),(.75,29),(.63,20),(.49,15),(.25,13.5),(0,13.5)])
}
def material(key, rgb, rough=.26, image=None):
 m=bpy.data.materials.new(key);m.use_nodes=True
 sh=m.node_tree.nodes.get('Principled BSDF')
 m.diffuse_color=(*rgb,1);sh.inputs['Base Color'].default_value=(*rgb,1);sh.inputs['Roughness'].default_value=rough
 sh.inputs['Coat Weight'].default_value=.21 if rough<.5 else 0
 sh.inputs['Coat Roughness'].default_value=.23
 if image:
  t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(image),check_existing=False);t.image.pack();m.node_tree.links.new(t.outputs['Color'],sh.inputs['Base Color']);t.extension='EXTEND'
 return m
def build(id):
 rad,h,p=P[id]; form,kind=id.split('-')
 N=144
 rim=max(range(len(p)), key=lambda j:p[j][1])
 verts=[];ring=[]
 def aq(fr,z,i):
  a=math.tau*i/N
  rr=rad*fr*(1+.0018*math.sin(3*a+.42)+.0012*math.sin(7*a+.63))
  dz=0 if z<7 else .00016*fr*math.sin(3*a+.6)
  return rr*math.cos(a),rr*math.sin(a),z/1000+dz
 for fr,z in p:
  ring.append(len(verts));verts.extend(aq(fr,z,i) for i in range(N if fr else 1))
 faces=[];ui=[];mi=[]
 for j in range(len(p)-1):
  for i in range(N):
   j1=(i+1)%N
   a,b,c,d=ring[j]+i,ring[j]+j1,ring[j+1]+j1,ring[j+1]+i
   pat=(form=='dia' and j>=rim-1) or (form!='dia' and 8<=j<rim-2)
   mi.append(0 if pat else 1 if j>=7 else 2 if j in (3,4,5) else 1)
   def calc(k,l):
    if form=='dia':
     x,y,_=aq(*p[k],l);return .5+x/(2*rad),.5+y/(2*rad)
    return l/N, .04+.40*(p[k][1]/(h*1000))
   if p[j][0]==0:
    faces.append((ring[j],c,d));ui.append((calc(j,i),calc(j+1,i+1),calc(j+1,i)))
   elif p[j+1][0]==0:
    faces.append((a,b,ring[j+1]));ui.append((calc(j,i),calc(j,i+1),calc(j+1,i+1)))
   else:
    faces.append((a,b,c,d));ui.append((calc(j,i),calc(j,i+1),calc(j+1,i+1),calc(j+1,i)))
 mesh=bpy.data.meshes.new('Phôi gốm liền · '+id);mesh.from_pydata(verts,[],faces);mesh.update()
 ob=bpy.data.objects.new(id,mesh);bpy.context.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;ob.select_set(True)
 base=(.799,.716,.552) if kind=='ga' else (.768,.799,.695)
 for mat in (material('Họa tiết dưới lớp men',base,.27,tex/(id+'.jpg')),material('Men phủ',base,.28),material('Đất mộc · vòng chân',(.58,.457,.31),.58)):mesh.materials.append(mat)
 uv=mesh.uv_layers.new(name='UV men')
 for poly,coords,index in zip(mesh.polygons,ui,mi):
  poly.use_smooth=True;poly.material_index=index
  for l,val in zip(poly.loop_indices,coords):uv.data[l].uv=val
 b=bmesh.new();b.from_mesh(mesh)
 assert all(e.is_manifold and e.is_contiguous for e in b.edges)
 assert b.calc_volume(signed=True)>0
 b.free()
 assert abs(max(v[2] for v in verts)-h)<.001 and abs(max(v[0] for v in verts)-rad)<.001
 assert min(z for x,y,z in verts)>=0
 return ob
def studio(ob,id):
 scene=bpy.context.scene
 r,h,_=P[id]
 bpy.ops.object.camera_add(location=(r*.37,-r*2.43,r*(2.74 if id.startswith('dia') else 1.64)))
 camera=bpy.context.object;camera.rotation_euler=(Vector((0,0,h*.42))-camera.location).to_track_quat('-Z','Y').to_euler()
 camera.data.clip_start=.001;camera.data.type='ORTHO';camera.data.ortho_scale=r*2.57;scene.camera=camera
 ground=material('Nền studio',(.42,.44,.36),.83)
 bpy.ops.mesh.primitive_plane_add(size=3,location=(0,0,-.00038));bpy.context.object.data.materials.append(ground)
 for name,pos,power,size in [('Cửa sổ trái',(-.32,-.27,.44),8,.37),('Tấm hắt',(.38,.14,.39),5,.39),('Mềm trước',(.05,-.48,.34),3,.39)]:
  bpy.ops.object.light_add(type='AREA',location=pos); l=bpy.context.object;l.name=name;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.rotation_euler=(-l.location).to_track_quat('-Z','Y').to_euler()
 scene.world.color=(.36,.36,.36)
 scene.render.engine='CYCLES'; scene.cycles.samples=24;scene.cycles.use_denoising=False
 scene.render.threads_mode='FIXED';scene.render.threads=3
 scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=-.40
 scene.render.resolution_x=768;scene.render.resolution_y=576;scene.render.resolution_percentage=100
 scene.render.image_settings.file_format='PNG';scene.render.filepath=str(out/'stills'/(id+'.jpg'))
 bpy.ops.render.render(write_still=True)
def clear():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 for data in [bpy.data.meshes,bpy.data.materials,bpy.data.images,bpy.data.lights,bpy.data.cameras]:
  for x in list(data):
   if not x.users and getattr(x,'type','')!='RENDER_RESULT':data.remove(x)
for id in P:
 clear();o=build(id)
 if hasattr(bpy.context.scene,'unit_settings'):bpy.context.scene.unit_settings.system='METRIC'
 bpy.ops.wm.save_as_mainfile(filepath=str(out/'tep'/(id+'.blend')),compress=True)
 bpy.ops.export_scene.gltf(filepath=str(out/'tep'/(id+'.glb')),export_format='GLB',use_selection=True,export_yup=True)
 studio(o,id)
 print('VERIFIED',id,flush=True)
