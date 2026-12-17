from pathlib import Path as P
import shutil
p=P('diag')
p.mkdir(exist_ok=True)
shutil.copytree('patch/qua-viet-360','diag/patch/qua-viet-360',dirs_exist_ok=True)
(p/'patch/thu-vien-3d').symlink_to(P('patch/thu-vien-3d').resolve(),target_is_directory=True)
s=P('inspect.cjs').read_text().split(' for(const sp')[0]+""" await p.goto('https://holinhcz.github.io/bach-nong-chi/qua-viet-360/?mon=vai-thieu&v=qua-2',{waitUntil:'domcontentloaded'})
 await p.waitForFunction(()=>typeof active!=="undefined"&&!!active&&!pending)
 for(let l of [0,1,2]) {
 let imgs=await p.evaluate(async(l)=>{
 if(l)await loadTree(l,1);
 if(pending)cancelAnimationFrame(pending);pending=0
 const out={};canvas.width=540;canvas.height=540;
 const idx=extra.focus[0];
 const [x,y,z,h]=fruitTarget(extra,idx);
 const best=extra.tags.map((t,j)=>j).filter(j=>extra.tags[j]===extra.tags[idx]).sort((r,t)=>((extra.fruit[t][2]-extra.fruit[r][2])*z+(extra.fruit[t][0]-extra.fruit[r][0])*x))[0];
 const [bx,by,bz,bh]=extra.fruit[best]
 const a=Math.atan2(x,z)
 function capture(tag,X,Y,Z,az,el,span,hidden){
 const sx=X*Math.cos(az)-Z*Math.sin(az),sy=Y*Math.cos(el)-Math.sin(el)*(X*Math.sin(az)+Z*Math.cos(az))
 active({az,el,y:0,zoom:20.1/span,dx:-sx/span,dy:-sy/span,pale:true,hidden})
 out[tag]=canvas.toDataURL('image/jpeg',.958).split(',')[1]
 }
 const cut=['Trunk','Twigs','Grass','Roots','Petioles','Leaves','Litter']
 capture('cluster',x,y,z,a,.065,h*5.6,[])
 capture('zoom',bx,by,bz,a,.034,bh*1.71,cut)
 if(!l) {
 capture('side',x,y,z,a+1.461,.17,h*5.6,cut)
 capture('stem',x,y,z,a-1.2,.527,h*5.6,cut.concat('Fruit','Calyx'))
 }
 capture('gray',bx,by,bz,a,.034,bh*1.71,cut.concat('diagnostic'))
 return out
 },l);for(const [k,v] of Object.entries(imgs))fs.writeFileSync(k+l+'.jpg',Buffer.from(v,'base64'));console.log('OK',l)
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
"""
(p/'diagnose.cjs').write_text(s)
p=p/'patch/qua-viet-360/studio.js'
s=p.read_text()
s=s.replace('if(kind==5){lightness','if(kind==8 && grayMode==1){c=vec3(.44);n=normalize(N);d=max(0.,dot(n,light));} if(kind==5){lightness')
s=s.replace('float hash(vec2 p)','uniform int grayMode;float hash(vec2 p)')
s=s.replace("gl.uniform1i(p.u('kind'),id);","gl.uniform1i(p.u('kind'),id);gl.uniform1i(p.u('grayMode'),hidden.includes('diagnostic')?1:0);")
p.write_text(s)
