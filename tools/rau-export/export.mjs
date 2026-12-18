import { mkdir, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { glb,prepare } from '../../vuon-rau-3d/dist/geometry.js';
import { list } from '../../vuon-rau-3d/dist/plants.js';
const out=resolve(process.argv[2]);
await mkdir(out,{recursive:true});
for(const [plant,[slug,name]] of list.entries()){
 for(const [age,stage] of ['non','hoa','trai'].entries()){
  const geometry=prepare(plant,age);
  const bytes=glb(geometry,name+' · '+['Cây non','Ra hoa','Sai trái'][age]);
  await writeFile(resolve(out,'rau-'+slug+'-'+stage+'.glb'),bytes);
 }
}
