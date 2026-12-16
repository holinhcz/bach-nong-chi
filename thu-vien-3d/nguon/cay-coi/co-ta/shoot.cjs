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
 await p.goto('https://local.test/co-ta-360/',{waitUntil:'domcontentloaded'})
 await p.locator('#auto').waitFor()
 for(let j of [0,1,2]){
 let variants=mode==='leaf'?[['leaf',.076,.19,6.6,0]]:mode==='base'?[['root',-.145,.145,1,0],['joint',.13,.047,1,0]]:mode==='trial'?[['trial',0,.282,1,0]]:mode==='lod'?[['mid',0,.282,1,1],['far',0,.282,1,2]]:[['front',0,.282,1,0],['high',-.39,1.033,1,0],['side',1.88,.26,1,0],['near',.076,.19,2.72,0]]
 if(mode==='all')variants=[['root',-.145,.145,1,0],...variants,['joint',.13,.047,1,0],['leaf',.076,.19,6.6,0],['mid',0,.282,1,1],['far',0,.282,1,2]]
 if(mode==='all')variants.push(['low',-.24,-.63,1,0]);
 if(mode==='macro')variants=[['leaf',.076,.19,6.6,0],['near',.076,.19,2.72,0]];
 for(const [name,a,e,z,l] of variants){
 let photo=await p.evaluate(async([j,a,e,z,l,name])=>{
 if(!active||level!==l||id!==j)await loadTree(l,j);
 if(pending){cancelAnimationFrame(pending);pending=0}
 if(level!==l||id!==j)throw Error(statusBox.innerText)
 return await new Promise(resolve=>requestAnimationFrame(now=>{
 az=a;el=e;zoom=z;dx=dy=0;
 if(['near','leaf','root','joint','low'].includes(name)){
   const [mag,tx,ty]={
    low:[[13,0,1.01],[8,-.23,3.9],[7.6,-.98,6.82]],
    root:[[19,0,.27],[13,0,.45],[12,0,.48]],
    joint:[[19,.01,.41],[9,0,3.06],[8,-1.03,6.16]],
    near:[[14,0,1.28],[12,0,2.85],[12,-1.06,5.84]],
    leaf:[[14,-.48,1.06],[9,-1.15,3.96],[9,-2.1,6.98]]
   }[name][j]
   canvas.width=1300;canvas.height=1170;active({az,el,zoom:mag,y:ty,dx:-tx*mag/20.1,dy:0,offset:0,hidden:name==='near'?['Leaves','Skirt']:[],pale:true})
  }else paint(now)
 resolve(canvas.toDataURL('image/jpeg',.969).split(',')[1])
 }))
 },[j,a,e,z,l,name])
 fs.writeFileSync(name+j+'.jpg',Buffer.from(photo,'base64'));console.log(name,j)
 }
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
