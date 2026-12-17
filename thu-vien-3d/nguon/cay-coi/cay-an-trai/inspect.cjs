const {chromium}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict')
;(async()=>{
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
 try{
 const p=await browser.newPage({viewport:{width:393,height:788},hasTouch:true,isMobile:true,ignoreHTTPSErrors:true})
 const errors=[]
 p.on('pageerror',e=>console.log(String(e)))
 await p.route('**/*',r=>{let path='patch'+new URL(r.request().url()).pathname.replace(/^\/bach-nong-chi/,'');if(path.endsWith('/'))path+='index.html';return fs.existsSync(path)?r.fulfill({path}):r.fulfill({status:204})})
 for(const sp of [0,1,2]){
 await p.goto('https://holinhcz.github.io/bach-nong-chi/cay-an-trai-360/?mon='+['xoai-cat','mit-dai','buoi-da-xanh'][sp]+'-con&v=trai-4',{waitUntil:'domcontentloaded'})
 await p.waitForFunction(()=>typeof active!=="undefined"&&!!active&&!pending)
 for(let l of [0,1,2])for(let i of [sp+3,sp,sp+6]){
  let shots=await p.evaluate(async([i,l])=>{
   const index=[1,0,2][Math.floor(i/3)];await loadTree(l,index);if(!active||level!==l||id!==index)throw Error('load')
   if(pending)cancelAnimationFrame(pending);pending=0
   const S=l===0?640:430;canvas.width=S;canvas.height=S
   let out={}
   function shot(tag,az,el,x,y,span,hidden=[]){
    active({az,el,y:0,zoom:20.1/span,dx:-x/span,dy:-y/span,pale:true,hidden})
    out[tag]=canvas.toDataURL('image/jpeg',.957).split(',')[1]
   }
   if(!l&&!window.frame)window.frame={}
   for(let [tag,az,el] of [['front',-.055,.198],['rts',-.64,.896]]){
    if(l&&tag==="front")continue; if(!l)window.frame[tag+i]=framing(az,el)
    let [w,h,x,y]=window.frame[tag+i]
    shot(tag,az,el,x,y,Math.max(w,h)*1.066)
    if(!l&&tag==='front')shot('bare',az,el,x,y,Math.max(w,h)*1.066,['Leaves','Petioles','Grass','Litter'])
   }
   if(!l){
    const [w,h,x,y]=window.frame['front'+i]
    shot('root',-.055,.14,0,h*.116,h*.34,['Grass','Litter'])
    shot('fork',-.055,.15,0,h*.297,h*.393,['Leaves','Petioles','Grass','Litter'])
    if(i>=3&&i<6)shot('leaf',-.055,.198,x,y+.354*h,h*.342)
   }
   for(let [idx,n] of extra.focus.entries()){
    if(l||idx>=2)break
    const [x,y,z,h]=extra.fruit[n],az=Math.atan2(x,z),el=.065
    shot('pick'+idx,az,el,0,y*Math.cos(el)-Math.hypot(x,z)*Math.sin(el),h*[4.15,2.64,3.31][i%3])
   }
   if(canvas.getContext('webgl2').getError()!==0)throw Error('webgl')
   return out
  },[i,l])
  for(let [k,v] of Object.entries(shots))fs.writeFileSync(k+i+'-'+l+'.jpg',Buffer.from(v,'base64'));console.log(i,l)
 }
 }}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
