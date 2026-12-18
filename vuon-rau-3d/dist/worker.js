import {prepare} from './geometry.js'
self.onmessage=({data:[i,s]})=>{
 const m=prepare(i,s)
 self.postMessage(m,Object.values(m.parts).flatMap(o=>[o.p.buffer,o.n.buffer,o.c.buffer,o.f.buffer]))
}
