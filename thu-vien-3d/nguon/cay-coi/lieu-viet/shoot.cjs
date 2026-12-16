const {chromium}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict');
const mode=process.argv[2]||'trial'
;(async()=>{
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
 try{
 const p=await browser.newPage({viewport:{width:mode=='trial'?970:1400,height:mode=='trial'?872:1270}});
 p.on('pageerror',e=>console.error(e.message));
 await p.route('**/*',route=>{
 let path='patch'+new URL(route.request().url()).pathname
 if(path.endsWith('/'))path+='index.html';
 if(fs.existsSync(path))return route.fulfill({path})
 return route.fulfill({status:204})
 })
 await p.goto('https://local.test/lieu-viet-360/',{waitUntil:'domcontentloaded'})
 await p.locator('#auto').waitFor()
 for(let j of [1,2,0]){
 let variants=mode==='base'?[['root',-.135,.295,1,0],['joint',.13,.047,1,0]]:mode==='trial'?[['trial',-.055,.198,1,0]]:mode==='lod'?[['mid',-.055,.198,1,1],['far',-.055,.198,1,2]]:[['front',-.055,.198,1,0],['high',-.64,.896,1,0],['side',1.88,.16,1,0],['near',.076,.19,2.72,0]]
 for(const [name,a,e,z,l] of variants){
 let photo=await p.evaluate(async([j,a,e,z,l,name])=>{
 await loadTree(l,j);
 if(level!==l||id!==j)throw Error(statusBox.innerText)
 return await new Promise(resolve=>requestAnimationFrame(now=>{
 az=a;el=e;zoom=z;dx=z>1?.33:0;dy=z>1?-.26:0;if(name==='root'||name==='joint'){
   const base=name==='root'
   const mag=base?[24,8.3,5.27][j]:[11.5,5.,4.12][j]
   const tx=base?[0,.02,-.065][j]:[-.19,.035,1.14][j]
   const ty=base?[.17,.422,.67][j]:[1.23,2.76,2.1][j]
   active({az,el,zoom:mag,y:ty,dx:-tx*mag/20.1,dy:0,offset:0,hidden:[],pale:true})
  }else paint(now)
 resolve(canvas.toDataURL('image/jpeg',.969).split(',')[1])
 }))
 },[j,a,e,z,l,name])
 fs.writeFileSync(name+j+'.jpg',Buffer.from(photo,'base64'));console.log(name,j)
 }
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
