import {prepare} from './geometry.js?v=rau-2'
self.onmessage=({data:[i,s,lod]})=>{
 const m=prepare(i,s,lod)
 self.postMessage(m,Object.values(m.parts).flatMap(o=>[o.p.buffer,o.n.buffer,o.c.buffer,o.f.buffer]))
}
