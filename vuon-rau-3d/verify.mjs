import {readFileSync,existsSync} from 'node:fs'
import assert from 'node:assert/strict'
import {list} from './dist/plants.js'
import {makeViewer} from './dist/viewer.js'
let html=readFileSync("dist/index.html","utf8"),js=readFileSync('dist/app.js','utf8')
const ids=[...html.matchAll(/ id="([^"]+)"/g)].map(x=>x[1])
assert.equal((new Set(ids)).size,ids.length)
for(const ref of js.matchAll(/\$\('([^']+)'\)/g))assert(ids.includes(ref[1]),ref[1])
for(let i=0;i<list.length;i++)for(let s of [0,1,2])for(let k of s?['','-Fruit','-Leaf','-Bloom']:['','-Leaf'])assert(existsSync('dist/pics/'+i+'-'+s+k+'.webp'))
for(const u of readFileSync('dist/style.css','utf8').matchAll(/url\(([^)]+)\)/g))assert(existsSync('dist/'+u[1]))
console.log(list.length+" loài, 21 dáng. Đủ điểm điều khiển và 70 ảnh dựng.")
