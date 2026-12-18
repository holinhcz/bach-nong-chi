import {readFileSync,writeFileSync} from 'node:fs'
import {glb} from './dist/geometry.js'
const root=process.env.TMPDIR
for(let i=0;i<7;i++)for(let age of [2,1,0]){
 const key=i+'-'+age
 let b=readFileSync(root+'/'+key+'.glb'),len=b.readUInt32LE(12),g=JSON.parse(b.subarray(20,20+len)),o=28+len
 const get=k=>{const a=g.accessors[k],v=g.bufferViews[a.bufferView],u={5126:Float32Array,5125:Uint32Array,5123:Uint16Array,5121:Uint8Array}[a.componentType];return new u(b.buffer,b.byteOffset+o+v.byteOffset,v.byteLength/u.BYTES_PER_ELEMENT)}
 for(let [name,range] of Object.entries(g.extras.detail)){
   const mesh=g.meshes.find(m=>m.name===name).primitives[0],at=mesh.attributes
   const [start,n]=range[name]
   let f=get(mesh.indices).slice(start,start+n),lo=1e9,hi=-1
   for(let q of f){lo=Math.min(lo,q);hi=Math.max(hi,q)}
   let p=get(at.POSITION).slice(3*lo,3*(hi+1)),min=[1e3,1e3,1e3],max=[-1e3,-1e3,-1e3]
   p.forEach((v,i)=>{min[i%3]=Math.min(min[i%3],v);max[i%3]=Math.max(max[i%3],v)})
   const m={p,n:get(at.NORMAL).slice(3*lo,3*(hi+1)),c:get(at.COLOR_0).slice(4*lo,4*(hi+1)),f:f.map(x=>x-lo),min,max}
   writeFileSync(root+'/'+key+'-'+name+'.glb',glb({parts:{[name]:m},stats:{},sample:{}},name))
 }
}
