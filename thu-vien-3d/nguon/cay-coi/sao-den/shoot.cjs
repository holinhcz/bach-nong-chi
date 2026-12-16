const {chromium}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict');
const mode=process.argv[2]||'trial'
;(async()=>{
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
 try{
 const p=await browser.newPage({viewport:{width:mode=='trial'?810:1000,height:mode=='trial'?735:900}});
 p.on('pageerror',e=>console.error(e.message));
 await p.route('**/*',route=>{
 let path='patch'+new URL(route.request().url()).pathname
 if(path.endsWith('/'))path+='index.html';
 if(fs.existsSync(path))return route.fulfill({path})
 return route.fulfill({status:204})
 })
 await p.goto('https://local.test/sao-den-360/',{waitUntil:'domcontentloaded'})
 await p.locator('#auto').waitFor()
 for(let j of [2,1,0]){
 const focus=require('./targets.json')[j];
 let variants=[['front',-.072,.159,1,0],['root',-.145,.148,1,0],['high',-.54,.86,1,0],['side',1.83,.13,1,0],['joint',.16,.064,1,0],['top',-.52,1.32,1,0],...focus.map(([name,a,e,zoom,x,y])=>[name,a,e,zoom,0,x,y]),['mid',-.072,.159,1,1],['midhigh',-.54,.86,1,1],['far',-.072,.159,1,2],['farhigh',-.54,.86,1,2]];
 if(mode!=='all')variants=variants.filter(([name])=>mode.split(',').includes(name))
 for(const [name,a,e,z,l,x,y] of variants){
 let photo=await p.evaluate(async([j,a,e,z,l,name,x,y])=>{
 if(!active||level!==l||id!==j)await loadTree(l,j);
 if(l>0&&!window.pinned?.[j]){window.pinned??={};window.pinned[j]=true;bounds=outline(await (await fetch(asset(variants[j][0],0))).arrayBuffer());}
 if(pending){cancelAnimationFrame(pending);pending=0}
 if(level!==l||id!==j)throw Error(statusBox.innerText)
 return await new Promise(resolve=>requestAnimationFrame(now=>{
 az=a;el=e;zoom=z;dx=dy=0;
 if(x!=null){
   canvas.width=1200;canvas.height=1000;active({az,el,zoom:z,y:0,dx:-x*z/20.16,dy:-y*z/16.8,pale:true})
 }else if(name==='root'||name==='joint'){
   const base=name==='root'
   const mag=base?[5.744,3.006,1.637][j]:[2.87,1.65,1.187][j]
   const tx=base?[0,0,-.15,-.14,.16][j]:[0,0,-1.1][j]
   const ty=base?[1.007,1.963,3.514][j]:[4.02,11.95,12.33][j]
   canvas.width=1300;canvas.height=1170;active({az,el,zoom:mag,y:ty,dx:-tx*mag/20.1,dy:0,offset:0,hidden:[],pale:true})
  }else paint(now)
 resolve(canvas.toDataURL('image/jpeg',.969).split(',')[1])
 }))
 },[j,a,e,z,l,name,x,y])
 fs.writeFileSync(name+j+'.jpg',Buffer.from(photo,'base64'));console.log(name,j)
 }
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
