const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
 try{
 const page=await browser.newPage({viewport:{width:768,height:690}})
 await page.route('**/*',r=>{let f='patch'+new URL(r.request().url()).pathname;if(f.endsWith('/'))f+='index.html';return fs.existsSync(f)?r.fulfill({path:f}):r.fulfill({status:204})})
 await page.goto('https://local.test/thong-viet-360/?mon=thong-non')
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
 if(l===0){
 const b=await (await fetch(asset(variants[i][0],0))).arrayBuffer()
 const len=new DataView(b).getUint32(12,true)
 const m=JSON.parse(new TextDecoder().decode(new Uint8Array(b,20,len)))
 function target(name){
 const a=m.accessors[m.meshes.find(ob=>ob.name===name).primitives[0].attributes.POSITION]
 const v=new Float32Array(b,28+len+m.bufferViews[a.bufferView].byteOffset,a.count*3)
 let best=-1e8,c
 for(let j=0;j<v.length;j+=3){
 const x=v[j],y=v[j+1],z=v[j+2],score=z+.15*y-.17*Math.abs(x)
 if(score>best){c=[x,y,z];best=score}
 }
 return c
 }
 window.loc=target(i?'Cones':'Leaves')
 }
 const [x,y,z]=window.loc
 const scale=[560,225,239,192,252][i]
 const h=[.16,.47,.53,.79,.67][i]
 for(const [kind,cam] of [
 ['high',camera(-.54,.86)],['side',camera(-.06,.11)],
 ['bare', {...camera(-.06,.11),hidden:['Leaves','Candles','Cones','Grass','Litter']}],
 ['root',{el:.21,az:.2,y:h,dx:0,dy:0,zoom:[635,209,167,98,143][i]/Math.min(768/20.1,690/16.8),pale:true}],
 ['leaf',{el:.17,az:0,y:y,dx:-x*scale/768,dy:z*Math.sin(.17)*scale/690,zoom:scale/Math.min(768/20.1,690/16.8),pale:true}],
 ['macro',{el:.17,az:0,y:y,dx:-x*scale*3.35/768,dy:z*Math.sin(.17)*scale*3.35/690,zoom:scale*3.35/Math.min(768/20.1,690/16.8),pale:true}],
 ]){
 if((kind==='bare'||kind==='macro')&&l===1)continue
 active(cam)
 result[kind]=canvas.toDataURL('image/jpeg',.96).split(',')[1]
 }
 return result
 },[i,l])
 for(const [k,v] of Object.entries(shots))fs.writeFileSync(k+i+'-'+l+'.jpg',Buffer.from(v,'base64'))
 console.log(i,l)
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
