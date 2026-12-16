const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
 try{
 const page=await browser.newPage({viewport:{width:768,height:690}})
 await page.route('**/*',r=>{let f='patch'+new URL(r.request().url()).pathname;if(f.endsWith('/'))f+='index.html';return fs.existsSync(f)?r.fulfill({path:f}):r.fulfill({status:204})})
 await page.goto('https://local.test/tre-viet-360/?mon=tre-lang')
 await page.waitForFunction(()=>!!active,null,{timeout:90000})
 for(let i=0;i<5;i++) for(let l=0;l<3;l++){
 const shots=await page.evaluate(async([i,l])=>{
 await loadTree(l,i,5);
 if(pending)cancelAnimationFrame(pending);pending=0
 if(photoMode||level!==l||id!==i)throw Error('Render')
 const [slug,title,n,y,w,h,d]=variants[i]
 canvas.width=768;canvas.height=690;
 const result={}
 for(const kind of ['high','front','close','root']){

  let el=kind==='high'?.86:.17, az=kind==='high'?-.54:-.055
  let scale=Math.min(660/w,585/h)*(kind==='close'?5.8:1)
  if(kind==="root"){scale=133;az=-.18;el=.28;}
  active({el,az,zoom:scale/Math.min(768/20.1,690/16.8),y:kind==='root'?1.45:kind==='close'?[10.58,7.22,12.75,8.02,6.8][i]:y,dx:kind==="root"?0:d*Math.cos(az)*scale/768,dy:kind==="root"?0:-d*Math.sin(az)*Math.sin(el)*scale/690,pale:true})
  result[kind]=canvas.toDataURL('image/jpeg',.965).split(',')[1]
 }
 return result
 },[i,l])
 for(const [k,v] of Object.entries(shots))fs.writeFileSync(k+i+'-'+l+'.jpg',Buffer.from(v,'base64'))
 console.log(i,l)
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
