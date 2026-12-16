const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
 try{
 const page=await browser.newPage({viewport:{width:768,height:690}})
 await page.route('**/*',r=>{let f='patch'+new URL(r.request().url()).pathname;if(f.endsWith('/'))f+='index.html';return fs.existsSync(f)?r.fulfill({path:f}):r.fulfill({status:204})})
 await page.goto('https://local.test/dua-viet-360/?mon=dua-non')
 await page.waitForFunction(()=>!!active,null,{timeout:90000})
 for(let i=0;i<5;i++) for(let l=0;l<3;l++){
 const shots=await page.evaluate(async([i,l])=>{
 await loadTree(l,i);
 if(pending)cancelAnimationFrame(pending);pending=0
 if(level!==l||id!==i)throw Error('Render')
 if(l===0)window.ref={}
 function camera(az,el){
  const k=az+','+el
  if(!window.ref[k])window.ref[k]=framing(az,el)
  const [w,h,x,y]=window.ref[k],s=Math.min(649/w,565/h)
  return {az,el,zoom:s/Math.min(768/20.1,690/16.8),y:0,dx:-x*s/768,dy:-y*s/690,pale:true}
 }
 canvas.width=768;canvas.height=690;
 const result={}
 const [cx,cz,top]=[[.042,0,.31],[1.32,-.43,7.44],[-.51,-.17,5.41],[-5.74,-.59,6.7],[-3.07,-.99,7.12]][i]
 for(const [kind,az,el,yy,scale,x,z,hidden] of [
 ['high',-.54,.86],['side',-.06,.11],
 ['leaf',.14,.54,top+[1.21,1.92,1.92,1.37,1.59][i],i===0?190:100,cx,cz,[]],
 [1,2,4].includes(i)?['join',-.22,-.05,top-.39,i===2?211:225,cx,cz,['Leaves']]:['join',-.22,.06,top+.16,i===0?391:245,cx,cz,[]],
 ['macro',.14,.54,top+[1.21,1.92,1.92,1.37,1.59][i]+[.21,1.26,1.67,1.39,1.19][i],i===0?1170:743,cx-[.6,1.77,1.27,1.92,1.51][i],cz,[]],
 ['root',.52,.24,.27,i===4?182:342,0,0,[]],
 ['bare',.52,.24,.27,i===4?182:352,0,0,['Grass']]]){
 if(['macro','side','bare'].includes(kind)&&l>0)continue
 active(!scale?camera(az,el):{el,az,zoom:scale/Math.min(768/20.1,690/16.8),y:yy,dx:-(x*Math.cos(az)-z*Math.sin(az))*scale/768,dy:(x*Math.sin(az)+z*Math.cos(az))*Math.sin(el)*scale/690,pale:true,hidden})
 result[kind]=canvas.toDataURL('image/jpeg',.96).split(',')[1]
 }
 return result
 },[i,l])
 for(const [k,v] of Object.entries(shots))fs.writeFileSync(k+i+'-'+l+'.jpg',Buffer.from(v,'base64'))
 console.log(i,l)
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
