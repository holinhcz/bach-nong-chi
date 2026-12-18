import {prepare,glb} from './dist/geometry.js'
import {list} from './dist/plants.js'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const keys=process.argv.slice(2)
for(let s of [2,1,0])for(let i=0;i<7;i++){
 const key=i+'-'+s
 if(keys.length&&!keys.includes(key))continue
 let a=prepare(i,s)
 for(let [k,o] of Object.entries(a.parts)){
  assert(o.p.every(Number.isFinite)&&o.n.every(Number.isFinite))
  assert(o.f.every(a=>a<o.p.length/3))
  assert(o.min[1]>-.036,key+k+o.min[1])
 }
 for(let [k,ranges] of Object.entries(a.sample))for(let [name,[offset,length]] of Object.entries(ranges))assert(offset+length<=a.parts[name].f.length&&length>0)
 assert(a.stats.leaves>0&&(!s||a.stats.flowers>0&&a.stats.fruits>0))
 const bytes=glb(a,list[i][1])
 fs.writeFileSync(process.env.TMPDIR+'/'+key+'.glb',bytes)
 console.log(key,a.stats,bytes.length)
}
