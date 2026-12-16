const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../../..');
const url='https://local.test/reu-rung-360/';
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
   for(const j of [0,1,2,3,4]){
    const [az,el]=await page.evaluate(i=>poses[i],j);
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
    await snap(slug+'-'+lod+'.jpg',1100,804,az,el,'image/jpeg');
    if(!lod)await snap(path.join(root,'thu-vien-3d','anh',slug+'.webp'),480,370,az,el,'image/webp');
    if(process.argv.includes('details')){
     await snap(slug+'-high-'+lod+'.jpg',640,620,-.52,.98,'image/jpeg');
     if(!lod){
      const pts=await page.evaluate(()=>pointsOfInterest);
      await snap(slug+'-edge.jpg',760,580,0,.17,'image/jpeg',pts.edge);
      await snap(slug+'-shoot.jpg',760,580,-.22,j===2?1.27:.86,'image/jpeg',pts.shoot);
      if(pts.capsule)await snap(slug+'-capsule.jpg',760,580,-.35,.22,'image/jpeg',pts.capsule);
      await snap(slug+'-top.jpg',840,680,0,Math.PI/2,'image/jpeg');
      await snap(slug+'-side.jpg',800,480,.09,.085,'image/jpeg');
     }
    }
    assert.equal(new URL(page.url()).searchParams.get('mon'),slug);
    console.log(slug,lod);
   }
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
