const {chromium}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
 const p=await browser.newPage({viewport:{width:393,height:788},hasTouch:true,isMobile:true,ignoreHTTPSErrors:true});
 let tests=[],errors=[];
 p.on('pageerror',e=>errors.push(String(e)))
 p.on('response',res=>{let path=new URL(res.url()).pathname;
 if(path.endsWith('.glb')||path.endsWith('studio.js')||path.endsWith('/viewer.js'))tests.push(res.body().then(buf=>assert(buf.equals(fs.readFileSync('patch'+path.replace('/bach-nong-chi',''))),path)))})
 if(!process.argv[2])await p.route('**/*',r=>{
 let path='patch'+new URL(r.request().url()).pathname.replace(/^\/bach-nong-chi/,'')
 if(path.endsWith('/'))path+='index.html'
 return fs.existsSync(path)?r.fulfill({path}):r.fulfill({status:204})})
 await p.goto(process.argv[2]||'https://local.test/bach-nong-chi/chuoi-viet-360/?mon=chuoi-non',{waitUntil:'domcontentloaded'})
 await p.waitForFunction(()=>!!active&&!pending)
 for (let i of [3,2,4,1,0])for(let l of [0,1,2]){
 let shots=await p.evaluate(async([i,l])=>{
  await loadTree(l,i);if(!active||level!==l||id!==i)throw Error('load')
  if(pending)cancelAnimationFrame(pending);pending=0
  const S=808;canvas.width=S;canvas.height=S
  let out={}
  function shot(tag,az,el,x,y,span,hidden=[]){
   active({az,el,y:0,zoom:20.1/span,dx:-x/span,dy:-y/span,pale:true,hidden})
   out[tag]=canvas.toDataURL('image/jpeg',.97).split(',')[1]
  }
  if(!l)window.frame={}
  for(let [tag,az,el] of [['front',...homeAngles[i]],['rts',-.65,.89],['back',2.44,.35]]){
   if(!l)window.frame[tag]=framing(az,el)
   let [w,h,x,y]=window.frame[tag]
   shot(tag,az,el,x,y,Math.max(w,h)*1.065)
  }
  if(i>=2){
   shot('fruit',.13,.16,[0,0,.73,.84,1.05][i],[0,0,1.99,1.66,1.59][i],i===2?1.1:2.35)
   if(i===2)shot('petal',.13,.16,.731,2.104,.46); if(i===3)shot('hand',.13,.1,.96,2.29,.89)
  }
  shot('foot',.038,.197,0,[.14,.46,.47,.48,.43][i],[.54,1.44,1.44,1.44,1.9][i])
  shot('top',.13,.16,[0,0,-.08,.15,.36][i],[.6,2.62,2.86,3.01,2.78][i],i?.98:.46)
  if(i===1)shot('leaf',-.65,.896,-1.31,2.06,2.22)
  if(canvas.getContext('webgl2').getError()!==0)throw Error('webgl')
  return out
 },[i,l])
 for(let [k,v]of Object.entries(shots))fs.writeFileSync((process.argv[2]?'live-':'')+k+i+'-'+l+'.jpg',Buffer.from(v,'base64'));console.log(i,l)
 }
 await Promise.all(tests);console.log('matched',tests.length, errors)
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
