import {writeFileSync,mkdirSync} from 'node:fs';
import {resolve,dirname,join} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {createRequire} from 'node:module';
const repo=resolve(fileURLToPath(new URL('../../',import.meta.url)));
const out=resolve(process.argv[2]||join(repo,'thu-vien-3d/tep'));
const req=createRequire(join(repo,'tools','library-export','package.json'));
const {createCanvas,ImageData}=req('@napi-rs/canvas');
 globalThis.ImageData=ImageData;
 globalThis.document={createElement(tag){
  if(tag!=='canvas')throw Error('Unexpected export element '+tag);
  const c=createCanvas(1,1);
  c.toBlob=(cb,type='image/png')=>{const mime=type==='image/jpeg'?'image/jpeg':'image/png';cb(new Blob([c.toBuffer(mime)],{type:mime}));};
  return c;
 }};
const T=await import(pathToFileURL(join(dirname(req.resolve('three')),'three.module.js')).href);
const {GLTFExporter}=await import(pathToFileURL(req.resolve('three/addons/exporters/GLTFExporter.js')).href);
const {MODELS,makeModel}=await import(pathToFileURL(join(repo,'do-bep-rieng-360','models.mjs')).href);
mkdirSync(out,{recursive:true});
globalThis.FileReader=class{
 readAsArrayBuffer(b){b.arrayBuffer().then(x=>{this.result=x;this.onloadend?.();});}
 readAsDataURL(b){b.arrayBuffer().then(x=>{this.result='data:'+b.type+';base64,'+Buffer.from(x).toString('base64');this.onloadend?.();});}
};
const exp=new GLTFExporter(),chosen=new Set(process.argv.slice(3));
for(const [id,info] of Object.entries(MODELS)){
 if(chosen.size&&!chosen.has(id))continue;
 const model=await makeModel(T,id,{basic:false});
 if(!model?.isGroup)throw Error('Missing mesh group: '+id);
 const b=new T.Box3().setFromObject(model,true),c=b.getCenter(new T.Vector3());
 const wrap=new T.Group();wrap.name=info.name;wrap.position.set(-c.x,-b.min.y,-c.z);wrap.add(model);
 const scene=new T.Scene();scene.name=info.name;scene.add(wrap);
 const d=Buffer.from(await exp.parseAsync(scene,{binary:true,onlyVisible:true}));
 if(d.toString('ascii',0,4)!=='glTF'||d.readUInt32LE(4)!==2||d.length!==d.readUInt32LE(8))throw Error('Invalid GLB: '+id);
 const j=JSON.parse(d.toString('utf8',20,20+d.readUInt32LE(12)));
 if(!j.meshes?.length||j.cameras?.length||j.extensions?.KHR_lights_punctual)throw Error('Wrong asset contents: '+id);
 writeFileSync(join(out,id+'.glb'),d);
 console.log(id,d.length,j.meshes.length,b.getSize(new T.Vector3()).toArray().map(x=>x.toFixed(3)).join('×'));
}
