const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
 try{
 const page=await browser.newPage({viewport:{width:768,height:690}})
 await page.route('**/*',r=>{
 let f='patch'+new URL(r.request().url()).pathname;if(f.endsWith('/'))f+='index.html';
 if(f.endsWith('studio.js')){
 let js=fs.readFileSync(f,'utf8').replace('vec3 n=normalize(N);','if(kind!=2)discard;pixel=vec4(1.);return; vec3 n=normalize(N);').replace('pixel=vec4(color,1.);','pixel=vec4(0.,0.,0.,1.);')
 return r.fulfill({body:js,contentType:'application/javascript'})
 }
 return fs.existsSync(f)?r.fulfill({path:f}):r.fulfill({status:204})})
 await page.goto('https://local.test/thong-viet-360/?mon=thong-non')
 await page.waitForFunction(()=>!!active)
 let all={}
 if(process.argv[2])all=JSON.parse(fs.readFileSync(process.argv[2]))
 for(let i=Number(process.argv[3]||0);i<5;i++){
 if(!all[i])all[i]=[]
 for(let l=process.argv[2]?2:0;l<3;l++)all[i][l]=await page.evaluate(async([i,l])=>{
 await loadTree(l,i)
 if(pending)cancelAnimationFrame(pending);pending=0
 if(level!==l||id!==i)throw Error('Render')
 if(l===0){window.ref={};window.mask={}}
 function camera(az,el){
  const k=az+','+el
  if(!window.ref[k])window.ref[k]=framing(az,el)
  const [w,h,x,y]=window.ref[k],s=Math.min(649/w,565/h)
  return {az,el,zoom:s/Math.min(768/20.1,690/16.8),y:0,dx:-x*s/768,dy:-y*s/690,pale:true}
 }
 canvas.width=768;canvas.height=690
 const gl=canvas.getContext('webgl2'),buf=new Uint8Array(768*690*4)
 return [-.54,.55,1.6,-1.6].map(az=>{
  active(camera(az,.86))
  gl.readPixels(0,0,768,690,gl.RGBA,gl.UNSIGNED_BYTE,buf)
  if(gl.getError())throw Error('WebGL')
  if(l===0)window.mask[az]=buf.slice()
  const old=window.mask[az]
  let n=0,both=0,uni=0
  for(let j=0;j<buf.length;j+=4){n+=buf[j];both+=Math.min(old[j],buf[j]);uni+=Math.max(old[j],buf[j])}
  return [Math.round(n/255),Math.round(100*both/uni)]
 })
 },[i,l])
 console.log(i,...all[i].slice(1).map(v=>v.map(([n,ov],j)=>Math.round(n/all[i][0][j][0]*100)+"/"+ov)))
 }
 fs.writeFileSync('measure.json',JSON.stringify(all))
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
