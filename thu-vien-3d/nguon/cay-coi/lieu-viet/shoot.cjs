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
 let variants=mode==='trial'?[['trial',-.055,.198,1,0]]:mode==='lod'?[['mid',-.055,.198,1,1],['far',-.055,.198,1,2]]:[['front',-.055,.198,1,0],['high',-.64,.896,1,0],['side',1.88,.16,1,0],['near',.076,.19,2.72,0]]
 for(const [name,a,e,z,l] of variants){
 let photo=await p.evaluate(async([j,a,e,z,l])=>{
 await loadTree(l,j);
 if(level!==l||id!==j)throw Error(statusBox.innerText)
 return await new Promise(resolve=>requestAnimationFrame(now=>{
 az=a;el=e;zoom=z;dx=z>1?.33:0;dy=z>1?-.26:0;paint(now)
 resolve(canvas.toDataURL('image/jpeg',.969).split(',')[1])
 }))
 },[j,a,e,z,l])
 fs.writeFileSync(name+j+'.jpg',Buffer.from(photo,'base64'));console.log(name,j)
 }
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
