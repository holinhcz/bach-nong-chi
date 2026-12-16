const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
 try{
 const page=await browser.newPage({viewport:{width:768,height:690}})
 await page.route('**/*',r=>{let f='patch'+new URL(r.request().url()).pathname;if(f.endsWith('/'))f+='index.html';return fs.existsSync(f)?r.fulfill({path:f}):r.fulfill({status:204})})
 await page.goto('https://local.test/cau-viet-360/?mon=cau-non')
 await page.waitForFunction(()=>!!active,null,{timeout:90000})
 for(let i=0;i<5;i++) for(let l=0;l<3;l++){
 const shots=await page.evaluate(async([i,l])=>{
 await loadTree(l,i);
 if(pending)cancelAnimationFrame(pending);pending=0
 if(photoMode||level!==l||id!==i)throw Error('Render')
 const [slug,title,n,y,w,h,d]=variants[i]
 canvas.width=768;canvas.height=690;
 const result={}
 const [cx,cz,top]=[[-.028,-.01,1.146],[.082,-.094,6.576],[.116,-.05,6.176],[1.17,-.16,6.996],[.371,-1.015,6.386]][i]
 let base=Math.min(590/w,508/h)
 for(const [kind,az,el,yy,scale,x,z,hidden] of [
 ['high',-.54,.86,y*1.22,base,-d,0,[]],
 ['side',-.22,.12,y,Math.min(655/w,600/h),-d,0,[]],
 ['leaf',.20,.41,top+[1.08,1.95,2.02,1.7,1.85][i],i===0?181:123,cx,cz,[]],
 ['join',-.32,.015,top+.08,i===2?245:470,cx,cz,[]],
 ['root',.52,.24,.17,i===4?295:555,0,0,[]],
 ['bare',.52,.24,.17,i===4?295:555,0,0,['Grass']],
 ['tip',-.29,-.16,top+[.77,1.46,1.48,1.21,1.31][i],i===0?430:335,cx,cz,[]],
 ['nut',-.18,.06,5.45,270,cx,cz,[]]]){
 if(kind==='nut'&&i!==2)continue
 active({el,az,zoom:scale/Math.min(768/20.1,690/16.8),y:yy,dx:-(x*Math.cos(az)-z*Math.sin(az))*scale/768,dy:(x*Math.sin(az)+z*Math.cos(az))*Math.sin(el)*scale/690,pale:true,hidden})
 result[kind]=canvas.toDataURL('image/jpeg',.96).split(',')[1]
 }
 return result
 },[i,l])
 for(const [k,v] of Object.entries(shots))fs.writeFileSync(k+i+'-'+l+'.jpg',Buffer.from(v,'base64'))
 console.log(i,l)
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
