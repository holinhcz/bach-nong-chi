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
 await p.goto('https://local.test/duong-xi-than-go-360/',{waitUntil:'domcontentloaded'})
 await p.locator('#auto').waitFor()
 for(let j of [0,1,2]){
 let variants=mode==='leaf'?[['leaf',.076,.19,6.6,0]]:mode==='base'?[['root',-.145,.145,1,0],['joint',.13,.047,1,0]]:mode==='trial'?[['trial',0,.282,1,0]]:mode==='lod'?[['mid',0,.282,1,1],['far',0,.282,1,2]]:[['front',0,.282,1,0],['high',-.39,1.033,1,0],['side',1.88,.26,1,0],['near',.076,.19,2.72,0]]
 if(mode==='all')variants=[['root',-.145,.145,1,0],...variants,['joint',.13,.047,1,0],['leaf',.076,.19,6.6,0],['mid',0,.282,1,1],['far',0,.282,1,2]]
 if(mode==='macro')variants=[['leaf',.076,.19,6.6,0],['near',.076,.19,2.72,0]];
 if(mode==='under'||mode==='all'&&j>0){
  const views=[['low',.38,-.84,1,0],['lowB',-.48,-.91,1,0],['lowC',1.07,-1.03,1,0]];
  if(mode==='under')variants=j?views:[];else variants.push(...views)
 }
 for(const [name,a,e,z,l] of variants){
 let photo=await p.evaluate(async([j,a,e,z,l,name])=>{
 if(!active||level!==l||id!==j)await loadTree(l,j);
 if(pending){cancelAnimationFrame(pending);pending=0}
 if(level!==l||id!==j)throw Error(statusBox.innerText)
 return await new Promise(resolve=>requestAnimationFrame(now=>{
 az=a;el=e;zoom=z;dx=dy=0;
 if(name.startsWith('low')){
  const [tx,ty]=({low:[[1.5004,2.7067],[-.8259,4.5651]],lowB:[[-2.0928,2.6942],[-2.26,4.264]],lowC:[[-.257,3.206],[-2.1242,3.2733]]})[name][j-1]
  const scale=(name==="lowC"&&j===1||name==="lowB"&&j===2)?3.9:2.32;
  canvas.width=1300;canvas.height=1170;
  active({az,el,zoom:scale*20.1,y:0,dx:-tx*scale,dy:-ty*scale/0.9,offset:0,hidden:[],pale:true})
 }else if(['near','leaf','root','joint'].includes(name)){
   const [mag,tx,ty]={
    root:[[18,0,.29],[11,0,.48],[8,-.06,.65]],
    joint:[[23,.01,.32],[10,.08,2.17],[8,-.88,4.01]],
    near:[[25,.237,1.246],[17,.536,4.031],[15,-.245,6.11]],
    leaf:[[39,-.45,.611],[22,-1.32,2.83],[21,-2.69,4.93]]
   }[name][j]
   canvas.width=1300;canvas.height=1170;active({az,el,zoom:mag,y:ty,dx:-tx*mag/20.1,dy:0,offset:0,hidden:name==='near'?['Leaves','Rachis','Veins','Crown','Sori']:[],pale:true})
  }else paint(now)
 resolve(canvas.toDataURL('image/jpeg',.969).split(',')[1])
 }))
 },[j,a,e,z,l,name])
 fs.writeFileSync(name+j+'.jpg',Buffer.from(photo,'base64'));console.log(name,j)
 }
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
