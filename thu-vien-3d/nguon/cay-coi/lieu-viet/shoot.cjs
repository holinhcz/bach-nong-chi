const {chromium}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict')
;(async()=>{
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
 try{
 const p=await browser.newPage({viewport:{width:393,height:788},hasTouch:true,isMobile:true,ignoreHTTPSErrors:true})
 let tests=[],errors=[]
 p.on('pageerror',e=>errors.push(String(e)))
 p.on('response',res=>{let path=new URL(res.url()).pathname
 if(path.endsWith('.glb')||path.endsWith('studio.js')||path.endsWith('/viewer.js'))tests.push(res.body().then(buf=>[path,buf.equals(fs.readFileSync('patch'+path.replace('/bach-nong-chi','')))]))})
 if(process.argv[2])await p.route('**/*',r=>{let path='patch'+new URL(r.request().url()).pathname.replace(/^\/bach-nong-chi/,'');if(path.endsWith('/'))path+='index.html';return fs.existsSync(path)?r.fulfill({path}):r.fulfill({status:204})})
 await p.goto('https://holinhcz.github.io/bach-nong-chi/lieu-viet-360/?mon=lieu-ru&v=lieu-3',{waitUntil:'domcontentloaded'})
 await p.waitForFunction(()=>!!active&&!pending)
 const ids=['lieu-non','lieu-ru','lieu-ben-nuoc']
 for(let i of [1,2,0])for(let l of [0,1,2]){
  let shots=await p.evaluate(async([i,l])=>{
   await loadTree(l,i);if(!active||level!==l||id!==i)throw Error('load')
   if(pending)cancelAnimationFrame(pending);pending=0
   const S=700;canvas.width=S;canvas.height=S
   let out={}
   function shot(tag,az,el,x,y,span,hidden=[]){
    active({az,el,y:0,zoom:20.1/span,dx:-x/span,dy:-y/span,pale:true,hidden})
    out[tag]=canvas.toDataURL('image/jpeg',.96).split(',')[1]
   }
   if(!l)window.frame={}
   for(let [tag,az,el] of [['front',-.055,.198],['rts',-.64,.896],['side',1.88,.16]]){
    if(!l)window.frame[tag]=framing(az,el)
    let [w,h,x,y]=window.frame[tag]
    shot(tag,az,el,x,y,Math.max(w,h)*1.075)
    if(tag==='front')shot('bare',az,el,x,y,Math.max(w,h)*1.075,['Leaves','Grass','Litter'])
   }
   if(!l){
    const b=await (await fetch(asset(variants[i][0],0))).arrayBuffer(),len=new DataView(b).getUint32(12,true)
    const g=JSON.parse(new TextDecoder().decode(new Uint8Array(b,20,len)))
    const a=g.accessors[g.meshes.find(m=>m.name=='Leaves').primitives[0].attributes.POSITION],v=new Float32Array(b,28+len+g.bufferViews[a.bufferView].byteOffset,a.count*3)
    let best=-Infinity;for(let k=0;k<v.length;k+=24){
      let x=v[k],y=v[k+1],z=v[k+2],score=z-.39*Math.abs(y-[2,4,3][i])-.09*Math.abs(x)
      if(score>best){best=score;window.target=[x,y,z]}
    }
   }
   const [x,y,z]=window.target
   shot('leaf',0,.07,x,y*.99755-z*.06994-(i?.07:.048),i?.73:.47)
   shot('spray',0,.07,x,y*.99755-z*.06994,i?3.5:1.4)
   shot('base',-.135,.295,[0,.02,-.065][i],[.14,.39,.57][i],[1.02,3.1,4.16][i])
   shot('joint',.13,.047,[-.19,.035,1.14][i],[1.23,2.76,2.1][i],[1.78,3.88,4.6][i],['Leaves','Grass','Litter'])
   if(canvas.getContext('webgl2').getError()!==0)throw Error('webgl')
   return out
  },[i,l])
  for(let [k,v] of Object.entries(shots))fs.writeFileSync(k+i+'-'+l+'.jpg',Buffer.from(v,'base64'));console.log(i,l)
 }
 const checks=await Promise.all(tests);console.log(checks,errors);assert(checks.every(o=>o[1]));assert(!errors.length)
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
