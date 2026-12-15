import bpy, json, struct, os, numpy as np
from mathutils import Vector
root=os.getcwd();path=root+'/.build/da/patch/thu-vien-3d/tep/da-lang.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
s=bpy.context.scene;mat=bpy.data.objects['Leaves'].data.materials[0]
b=bpy.data
for o in list(s.objects):b.objects.remove(o,do_unlink=True)
raw=open(path,'rb').read();n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:n+20]);bin=raw[28+n:]
p=next(m for m in doc['meshes'] if m['name']=='Leaves')['primitives'][0]
def get(idx):
 a=doc['accessors'][idx];v=doc['bufferViews'][a['bufferView']];x=v['byteOffset'];dtype={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']]
 q=np.frombuffer(bin[x:x+v['byteLength']],dtype=dtype)
 return q.reshape(a['count'],-1)
V=get(p['attributes']['POSITION']);UV=get(p['attributes']['TEXCOORD_0']);C=get(p['attributes']['COLOR_0'])/255
faces=get(p['indices']).reshape(-1,3)
vn=28 # 2 endpoints + 22 outline + 4 rib points.
N=len(V)//vn
assert len(V)%vn==0
for j,k in enumerate([N//7,N//2,N*4//5]):
 a=k*vn;last=a+vn;vv=V[a:last].copy().astype(float)
 f=faces[np.all((faces>=a)&(faces<last),axis=1)]-a
 assert len(f)>18
 axis=vv[12]-vv[0];axis/=np.linalg.norm(axis)
 left=vv[5]-vv[18];left-=left.dot(axis)*axis;left/=np.linalg.norm(left);top=np.cross(left,axis)
 local=(vv-vv.mean(axis=0))@np.column_stack([left,axis,top])
 rotate=[-.11,.18,-.16][j];rr=np.array([[np.cos(rotate),np.sin(rotate)],[-np.sin(rotate),np.cos(rotate)]])
 local[:,:2]=local[:,:2]@rr;local[:,0]+=(j-1)*.36;local[:,2]+=.1
 m=b.meshes.new('Phiến lá trích nguyên từ GLB');m.from_pydata(local.tolist(),[],f.tolist());m.update()
 o=b.objects.new('Phiến lá '+str(j+1),m);s.collection.objects.link(o);m.materials.append(mat)
 uv=m.uv_layers.new(name='UVMap')
 for li in m.loops:uv.data[li.index].uv=(UV[a+li.vertex_index][0],1-UV[a+li.vertex_index][1])
 name=next((n.layer_name for n in mat.node_tree.nodes if n.type=='VERTEX_COLOR'),'Color')
 col=m.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT')
 for i,clr in enumerate(C[a:last]):col.data[i].color=tuple(clr)
 for d in m.polygons:d.use_smooth=True
nodes=mat.node_tree.nodes;links=mat.node_tree.links
bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
src=bs.inputs['Base Color'].links[0].from_socket
e=nodes.new('ShaderNodeEmission');links.new(src,e.inputs[0]);e.inputs[1].default_value=1.2
links.new(e.outputs[0],next(n for n in nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
world=b.worlds.new('Cream');s.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.49,.49,.42,1)
cam=b.objects.new('Camera',b.cameras.new('Camera'));s.collection.objects.link(cam);s.camera=cam
cam.location=(.015,-.035,2.5);cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=1.13
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=3
s.render.resolution_x=1150;s.render.resolution_y=770;s.render.resolution_percentage=100
s.view_settings.view_transform='Standard';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
s.render.filepath=root+'/cay-da-360/stills/phien-la-v7.jpg';bpy.ops.render.render(write_still=True)
