export async function build(T,id,{light=false}={}){
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
 const url=new URL((location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/'+id+'.glb?v=men-xua-1',import.meta.url);
 const gltf=await new GLTFLoader().loadAsync(url.href);
 gltf.scene.traverse(o=>{if(o.isMesh){
  const mats=Array.isArray(o.material)?o.material:[o.material];
  for(const m of mats)if(m.map)m.map.anisotropy=light?2:8;
 }});
 return gltf.scene;
}
