const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../../..');
const url='https://local.test/tram-den-360/';
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
  const page=await browser.newPage({viewport:{width:940,height:1100}});
  page.on('pageerror',err=>console.error(err));
  await page.route('**/*',route=>{
   const {pathname}=new URL(route.request().url());
   const file=path.join(root,pathname,pathname.endsWith('/')?'index.html':'');
   if(!fs.existsSync(file))return route.fulfill({status:404});
   return route.fulfill({path:file});
  });
  await page.goto(url);
  await page.waitForFunction(()=>!document.querySelector('[aria-busy]'));
  if(!await page.locator('#status').isHidden())throw Error(await page.locator('#status').innerText());
  for(const lod of (process.argv[2]==='all'?[0,1,2]:[0])){
   for(const j of [0,1,2]){
    const slug=await page.evaluate(async([index,quality])=>{
     if(id!==index||level!==quality)await loadTree(quality,index);
     if(id!==index||level!==quality||!active)throw Error(statusBox.textContent);
     return variants[id][0];
    },[j,lod]);
    const snap=async(file,w,h,az,el,format,focus)=>{
     const data=await page.evaluate(([w,h,az,el,format,focus])=>{
      if(pending){cancelAnimationFrame(pending);pending=0}
      canvas.width=w;canvas.height=h;
      let [tw,th,cx,cy]=framing(az,el),k=Math.min(w/tw,h/th)*.9;
      if(focus){
       const [x,y,z,span]=focus;
       cx=x*Math.cos(az)-z*Math.sin(az);
       cy=y*Math.cos(el)-Math.sin(el)*(x*Math.sin(az)+z*Math.cos(az));
       k=w/span;
      }
      active({az,el,y:0,pale:true,zoom:k/Math.min(w/20.1,h/16.8),dx:-cx*k/w,dy:-cy*k/h});
      if(canvas.getContext('webgl2').getError())throw Error('webgl');
      return canvas.toDataURL(format,.95).split(',')[1];
     },[w,h,az,el,format,focus]);
     fs.writeFileSync(file,Buffer.from(data,'base64'));
    };
    await snap(slug+'-'+lod+'.jpg',1000,1060,-.055,.13,'image/jpeg');
    if(!lod)await snap(path.join(root,'thu-vien-3d','anh',slug+'.webp'),480,370,-.055,.13,'image/webp');
    if(process.argv.includes('details')){
     await snap(slug+'-high-'+lod+'.jpg',640,620,-.52,.98,'image/jpeg');
     if(!lod){
      await snap(slug+'-root.jpg',760,620,.24,.18,'image/jpeg',[0,.52,0,3.4]);
      await snap(slug+'-fork.jpg',760,620,-.1,.09,'image/jpeg',[[.1,4.25,0,3.7],[0,2.69,0,3.5],[1.36,3.82,0,3.8]][j]);
      const b=fs.readFileSync(path.join(root,'thu-vien-3d','tep',slug+'.glb'));
      const size=b.readUInt32LE(12),g=JSON.parse(b.toString('utf8',20,20+size));
      const get=name=>{
       const a=g.accessors[g.meshes.find(m=>m.name===name).primitives[0].attributes.POSITION];
       return new Float32Array(b.buffer,b.byteOffset+28+size+g.bufferViews[a.bufferView].byteOffset,a.count*3);
      };
      for(const part of ['Fruit','Leaves']){
       const p=get(part);
       let front=-Infinity,point;
       for(let i=0;i<p.length;i+=3){
        if(p[i+2]>front){front=p[i+2];point=[p[i],p[i+1],p[i+2]]}
       }
       if(part==='Fruit')point=await page.evaluate(()=>fruitPoint);
       await snap(slug+'-'+part+'.jpg',760,620,0,part==='Fruit'?-.28:0,'image/jpeg',[...point,part==='Fruit'?.52:.82]);
      }
      await snap(slug+'-side.jpg',600,630,1.54,.13,'image/jpeg');
      await snap(slug+'-back.jpg',600,630,3.2,.15,'image/jpeg');
     }
    }
    assert.equal(new URL(page.url()).searchParams.get('mon'),slug);
    console.log(slug,lod);
   }
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
