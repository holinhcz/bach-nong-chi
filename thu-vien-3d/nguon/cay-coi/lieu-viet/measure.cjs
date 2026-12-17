const {chromium}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict')
;(async()=>{
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
 try{
 const p=await browser.newPage({viewport:{width:393,height:788},hasTouch:true,isMobile:true,ignoreHTTPSErrors:true})
 let tests=[],errors=[]
 p.on('pageerror',e=>errors.push(String(e)))
 if(process.argv[2])await p.route('**/*',r=>{let path='patch'+new URL(r.request().url()).pathname.replace(/^\/bach-nong-chi/,'');if(path.endsWith('studio.js'))return r.fulfill({contentType:'application/javascript',body:fs.readFileSync(path,'utf8').replace('pixel=vec4(color,1.);','pixel=vec4(color*0.00001,1.);').replace('pixel=vec4(pow(max(vec3(0),outC),vec3(.45455)),1.);','pixel=vec4(1.+outC*.00001,1.);')});if(path.endsWith('/'))path+='index.html';return fs.existsSync(path)?r.fulfill({path}):r.fulfill({status:204})})
 await p.goto('https://holinhcz.github.io/bach-nong-chi/lieu-viet-360/?mon=lieu-ru',{waitUntil:'domcontentloaded'})
 await p.waitForFunction(()=>!!active&&!pending)
 const ids=['lieu-non','lieu-ru','lieu-ben-nuoc']
 for(let i of [1,2,0])for(let l of [0,1,2]){
  let shots=await p.evaluate(async([i,l])=>{
   await loadTree(l,i);if(!active||level!==l||id!==i)throw Error('load')
   if(pending)cancelAnimationFrame(pending);pending=0
   if(!l)window.frame={}
   let out={}
   for(let [tag,az,el] of [['front',-.055,.198],['rts',-.64,.896],['side',1.88,.16],['rev',2.51,.896]]){
    if(!l)window.frame[tag]=framing(az,el)
    let [w,h,x,y]=window.frame[tag],span=Math.max(w,h)*1.075
    for (let S of [160,700]){
     canvas.width=S;canvas.height=S
     active({az,el,y:0,zoom:20.1/span,dx:-x/span,dy:-y/span,pale:true,hidden:['Trunk','Twigs','Boughs','Grass','Litter','Roots']})
     let gl=canvas.getContext('webgl2'),v=new Uint8Array(S*S*4);gl.readPixels(0,0,S,S,gl.RGBA,gl.UNSIGNED_BYTE,v)
     let count=0;for(let k=0;k<v.length;k+=4)count+=v[k]/255
     out[tag+S]=Math.round(count)
    }
   }
   return out
  },[i,l])
  console.log(i,l,JSON.stringify(shots))
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
