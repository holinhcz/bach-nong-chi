import {BufferGeometry,BufferAttribute} from './lib/three.module.min.js'
import {grow,labels} from './plants.js?v=rau-2'
export function prepare(i,s,lod=0){
 const model=grow(i,s,lod), result={}
 for(const [k,o] of Object.entries(model.meshes)){
  if(!o.p.length)continue
  const g=new BufferGeometry(),p=new Float32Array(o.p),f=o.p.length/3<65536?new Uint16Array(o.f):new Uint32Array(o.f)
  g.setAttribute('position',new BufferAttribute(p,3))
  g.setIndex(new BufferAttribute(f,1))
  g.computeVertexNormals()
  const n=g.attributes.normal.array
  for(let j=0;j<n.length;j+=3)if(n[j]===0&&n[j+1]===0&&n[j+2]===0)n[j+1]=1
  const c=new Uint8Array(o.c.length/3*4)
  for(let j=0;j<o.c.length/3;j++){
   for(let a=0;a<3;a++)c[4*j+a]=Math.max(0,Math.min(255,Math.round(o.c[3*j+a]*255)))
   c[4*j+3]=255
  }
  g.computeBoundingBox()
  result[k]={p,n,c,f,min:g.boundingBox.min.toArray(),max:g.boundingBox.max.toArray()}
 }
 return {parts:result,stats:model.stats,sample:model.sample}
}
export function glb(model,name){
 let data=[],size=0
 let doc={asset:{version:'2.0',generator:'Nông Bách Chí · Vườn rau 3D'},scene:0,scenes:[{nodes:[],name}],nodes:[],meshes:[],materials:[],buffers:[],bufferViews:[],accessors:[],extras:{...model.stats,detail:model.sample}}
 function acc(arr,type,extra={}){
  let bytes=arr.byteLength,idx=doc.bufferViews.length
  doc.bufferViews.push({buffer:0,byteOffset:size,byteLength:bytes})
  data.push([size,arr]);size=(size+bytes+3)&~3
  const components={SCALAR:1,VEC3:3,VEC4:4}[type]
  doc.accessors.push({bufferView:idx,componentType:arr instanceof Uint8Array?5121:arr instanceof Float32Array?5126:arr instanceof Uint16Array?5123:5125,count:arr.length/components,type,...extra})
  return idx
 }
 for(let [k,{p,n,c,f,min,max}] of Object.entries(model.parts)){
  const index=doc.nodes.length
  const attributes={POSITION:acc(p,'VEC3',{min,max}),NORMAL:acc(n,'VEC3'),COLOR_0:acc(c,'VEC4',{normalized:true})}
  doc.scenes[0].nodes.push(index)
  doc.nodes.push({name:labels[k],mesh:index})
  doc.meshes.push({name:k,primitives:[{attributes,indices:acc(f,'SCALAR'),material:index}]})
  doc.materials.push({name:k,doubleSided:true,pbrMetallicRoughness:{metallicFactor:0,roughnessFactor:k==='Fruit'?.39:.76}})
 }
 doc.buffers=[{byteLength:size}]
 const j=new TextEncoder().encode(JSON.stringify(doc)),h=(j.length+3)&~3
 const out=new Uint8Array(28+h+size)
 new Uint32Array(out.buffer,0,5).set([0x46546c67,2,out.byteLength,h,0x4e4f534a])
 out.fill(32,20,20+h);out.set(j,20)
 new Uint32Array(out.buffer,h+20,2).set([size,0x004e4942])
 for(const [n,a] of data)out.set(new Uint8Array(a.buffer),28+h+n)
 return out
}
