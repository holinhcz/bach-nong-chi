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
 await p.goto('https://local.test/gao-viet-360/',{waitUntil:'domcontentloaded'})
 await p.locator('#auto').waitFor()
 for(let j of (mode==='trial'?[2,1,4]:[2,1,4,0,3])){
 let variants=[...require('./targets.json')[j],['high',-.65,.93,1,0,0]]
 if(mode==='all')variants.push(['front',-.055,.15,1,0,0],['root',.04,.2,[10,5,5,3.2,3.2][j],0,[.59,.94,.94,1.55,1.56][j]],['mid',-.65,.93,1,0,0],['far',-.65,.93,1,0,0])
 if(mode==='lod'){
  const focus=require('./targets.json')[j][0]
  variants=[]
  for(const level of [0,1,2]){
   const pre=['near','mid','far'][level]
   variants.push([pre,-.65,.93,1,0,0],[pre+'Front',-.055,.15,1,0,0],[pre+'Detail',focus[1],focus[2],focus[3]*.82,focus[4],focus[5]])
  }
 }
 for(const [name,a,e,z,x,y] of variants){
 const photo=await p.evaluate(async([j,name,a,e,z,x,y])=>{
  const lod=name.startsWith('mid')?1:name.startsWith('far')?2:0; if(!active||id!==j||level!==lod)await loadTree(lod,j)
  if(pending){cancelAnimationFrame(pending);pending=0}
  if(!active||id!==j||level!==lod) throw Error(statusBox.innerText)
  if(z===1){az=a;el=e;zoom=1;dx=dy=0;paint(performance.now())}
  else{
   canvas.width=864;canvas.height=720
   active({az:a,el:e,y:0,zoom:z,dx:-x*z/20.16,dy:-y*z/16.8,pale:true})
  }
  return canvas.toDataURL('image/jpeg',.97).split(',')[1]
 },[j,name,a,e,z,x,y])
 fs.writeFileSync(name+j+'.jpg',Buffer.from(photo,'base64'));console.log(name,j)
 }
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
