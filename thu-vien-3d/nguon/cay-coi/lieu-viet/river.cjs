const {chromium}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict');
const mode=process.argv[2]||'trial'
;(async()=>{
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
 try{
 const p=await browser.newPage({viewport:{width:mode=='trial'?970:1400,height:mode=='trial'?872:1270}});
 p.on('pageerror',e=>console.error(e.message));
 await p.route('**/*',route=>{
 let path='patch'+new URL(route.request().url()).pathname
 if(path==='patch/Ben-lieu-V2.glb')path='Ben-lieu-V2.glb';if(path.endsWith('/'))path+='index.html';
 if(fs.existsSync(path))return route.fulfill({path})
 return route.fulfill({status:204})
 })
 await p.goto('https://local.test/lieu-viet-360/',{waitUntil:'domcontentloaded'})
 await p.locator('#auto').waitFor()
 const photo=await p.evaluate(async()=>{
 let raw=await (await fetch('/Ben-lieu-V2.glb')).arrayBuffer()
 let script=await (await fetch('studio.js')).text()
 script=script.replace('Litter:6','Litter:6,Ground:10,Stone:3,Wild:5,River:9,Pads:4,Petals:5').replace('*.113;','*.052;').replace('outC*=1.095;',`
 if(kind==9){
  float m=noise(P.xz*vec2(2.4,19.)+noise(P.xz*1.35)*2.47);
  outC=outC*vec3(.62,.85,.95)*(.87+.23*m)+vec3(.05,.12,.16)*(.37+.65*s);
  outC+=vec3(.7,.86,.93)*smoothstep(.87,.999,m)*s;
 }
 outC*=1.095;`)
 const im=await readGrain(raw)
 const draw=eval(script+';studio')(canvas,raw,im)
 canvas.width=1930;canvas.height=1250;
 draw({az:.18,el:.719,zoom:.758,y:3.86,dx:0,dy:0,offset:0,hidden:[],pale:true})
 return canvas.toDataURL('image/jpeg',.96).split(',')[1]
 })
 fs.writeFileSync('Ben-lieu-V2.jpg',Buffer.from(photo,'base64'))
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
