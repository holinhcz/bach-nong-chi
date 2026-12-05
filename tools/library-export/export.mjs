import {readFileSync, writeFileSync, mkdirSync, existsSync} from 'node:fs';
import {resolve, join} from 'node:path';
import * as THREE from 'three';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';
import {createCanvas,ImageData} from '@napi-rs/canvas';

const repo=resolve(process.argv[2]||'.');
const output=resolve(process.argv[3]||'thu-vien-3d/tep');
const selected=new Set(process.argv.slice(4));
mkdirSync(output,{recursive:true});
function canvas(){
 const c=createCanvas(1,1);
 c.toBlob=(cb,type='image/png')=>{const mime=type==='image/jpeg'?'image/jpeg':'image/png';cb(new Blob([c.toBuffer(mime)],{type:mime}));};
 return c;
}
globalThis.document={createElement:tag=>{if(tag!=='canvas')throw Error('Unexpected element '+tag);return canvas();}};
globalThis.ImageData=ImageData;
globalThis.FileReader=class{
 readAsArrayBuffer(blob){blob.arrayBuffer().then(buf=>{this.result=buf;this.onloadend?.();},e=>{this.onerror?.(e);});}
 readAsDataURL(blob){blob.arrayBuffer().then(buf=>{this.result='data:'+blob.type+';base64,'+Buffer.from(buf).toString('base64');this.onloadend?.();});}
};
const specs=[
 ['ghe-tre-360',{chair:'ghe-tre'}],
 ['ban-tre-360',{table:'ban-tra'}],
 ['sap-tre-360',{sap:'sap-tre'}],
 ['ben-ghe-360',{dock:'ben-ghe',boat:'xuong-ba-la'}],
 ['san-que-360',{fence:'rao-tre',trellis:'gian-bau',nia:'nia-lua',broom:'choi-dot'}],
 ['bep-cuoi-360',{stove:'bep-dat',pot:'noi-nhom',logs:'bo-cui',rack:'chan-tre',basket:'ro-tre'}],
];
const vietnamese={'ghe-tre':'Ghế tre','ban-tra':'Bàn trà tre','sap-tre':'Sạp tre','ben-ghe':'Bến ghe','xuong-ba-la':'Xuồng ba lá','rao-tre':'Hàng rào tre','gian-bau':'Giàn bầu','nia-lua':'Nia phơi lúa','choi-dot':'Chổi đót','bep-dat':'Bếp đất ba chấu','noi-nhom':'Nồi nhôm','bo-cui':'Bó củi chẻ','chan-tre':'Chạn tre','ro-tre':'Rổ tre đan'};
const exporter=new GLTFExporter();
function assertGlb(bin,id){
 if(bin.subarray(0,4).toString()!=='glTF'||bin.readUInt32LE(4)!==2||bin.length!==bin.readUInt32LE(8))throw Error('Bad GLB: '+id);
 const json=JSON.parse(bin.subarray(20,20+bin.readUInt32LE(12)).toString());
 if(!json.meshes?.length||json.cameras?.length||json.extensions?.KHR_lights_punctual||json.images?.some(i=>i.uri))throw Error('Incorrect contents: '+id);
 return json;
}
for(const [source,ids] of specs){
 const allowed=Object.entries(ids).filter(([,id])=>!selected.size||selected.has(id));if(!allowed.length)continue;
 const file=join(repo,source,'index.html');
 const html=readFileSync(file,'utf8');
 const start=html.indexOf('function bambooTexture(){');
 const end=html.indexOf('const groundMat',start);
 if(start<0||end<=start)throw Error('Viewer build boundaries changed: '+source);
 const scene=new THREE.Scene();
 const assets=new Function('THREE','scene','basic','renderer',html.slice(start,end)+'\nreturn {'+Object.keys(ids).join(',')+'};')(THREE,scene,false,{capabilities:{getMaxAnisotropy:()=>4}});
 for(const [prop,id] of allowed){
  const group=assets[prop].clone(true);
  if(prop==='chair')group.scale.y=.9;
  if(prop==='boat')group.rotation.y=0;
  const wrapper=new THREE.Group();wrapper.name=vietnamese[id]; wrapper.add(group);
  wrapper.updateMatrixWorld(true);
  const b=new THREE.Box3().setFromObject(wrapper,true),size=b.getSize(new THREE.Vector3()),c=b.getCenter(new THREE.Vector3());
  if(!size.toArray().every(x=>x>.005&&x<15))throw Error('Unexpected dimensions: '+id+' '+size.toArray());
  wrapper.position.set(-c.x,-b.min.y,-c.z);
  wrapper.updateMatrixWorld(true);
  const result=new THREE.Scene();result.name=vietnamese[id];result.add(wrapper);
  const bin=Buffer.from(await exporter.parseAsync(result,{binary:true,onlyVisible:true,maxTextureSize:1024}));
  const json=assertGlb(bin,id); if(json.meshes.length<1)throw Error(id+' no meshes');
  writeFileSync(join(output,id+'.glb'),bin);
  console.log(id, size.toArray().map(x=>x.toFixed(3)).join('×')+' m',bin.length+' bytes',json.meshes.length+' meshes');
 }
}
