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
 await p.goto('https://local.test/dau-rai-360/',{waitUntil:'domcontentloaded'})
 await p.locator('#auto').waitFor()
 for(let j of [0,1,2,3,4]){
 let variants=mode==='leaf'?[['leaf',.076,.19,6.6,0]]:mode==='base'?[['root',-.145,.145,1,0],['joint',.13,.047,1,0]]:mode==='trial'?[['trial',0,.17,1,0]]:mode==='lod'?[['mid',0,.17,1,1],['far',0,.17,1,2]]:[['front',0,.17,1,0],['high',-.54,.86,1,0],['side',1.88,.16,1,0],['near',.076,.19,2.72,0]]
 if(mode==='all')variants=[['root',-.145,.145,1,0],...variants,['joint',.13,.047,1,0],['leaf',.076,.19,6.6,0],['mid',0,.17,1,1],['far',0,.17,1,2]]
 for(const [name,a,e,z,l] of variants){
 let photo=await p.evaluate(async([j,a,e,z,l,name])=>{
 if(!active||level!==l||id!==j)await loadTree(l,j);
 if(pending){cancelAnimationFrame(pending);pending=0}
 if(level!==l||id!==j)throw Error(statusBox.innerText)
 return await new Promise(resolve=>requestAnimationFrame(now=>{
 az=a;el=e;zoom=z;dx=z>1?.33:0;dy=z>1?-.55:0;if(name==='leaf'){dx=[.60,.544,1.00,.77,.38][j];dy=[-1.18,-1.76,-1.46,-1.563,-1.78][j]}if(name==='root'||name==='joint'){
   const base=name==='root'
   const mag=base?[12.8,3.9,2.42,3.45,2.84][j]:[7.6,3,2.19,3.318,2.36][j]
   const tx=base?[0,0,-.15,-.14,.16][j]:[0,0,-.22,-3,.53][j]
   const ty=base?[.48,1.64,2.59,1.78,2.21][j]:[1.83,8.68,9.183,7.83,10.17][j]
   canvas.width=1300;canvas.height=1170;active({az,el,zoom:mag,y:ty,dx:-tx*mag/20.1,dy:0,offset:0,hidden:[],pale:true})
  }else paint(now)
 resolve(canvas.toDataURL('image/jpeg',.969).split(',')[1])
 }))
 },[j,a,e,z,l,name])
 fs.writeFileSync(name+j+'.jpg',Buffer.from(photo,'base64'));console.log(name,j)
 }
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
