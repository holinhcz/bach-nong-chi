const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../../..');
const url='https://local.test/bang-lang-rung-360/';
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
    const snap=async(file,w,h,az,el,format)=>{
     const data=await page.evaluate(([w,h,az,el,format])=>{
      if(pending){cancelAnimationFrame(pending);pending=0}
      canvas.width=w;canvas.height=h;
      const [tw,th,cx,cy]=framing(az,el),k=Math.min(w/tw,h/th)*.9;
      active({az,el,y:0,pale:true,zoom:k/Math.min(w/20.1,h/16.8),dx:-cx*k/w,dy:-cy*k/h});
      if(canvas.getContext('webgl2').getError())throw Error('webgl');
      return canvas.toDataURL(format,.95).split(',')[1];
     },[w,h,az,el,format]);
     fs.writeFileSync(file,Buffer.from(data,'base64'));
    };
    await snap(slug+'-'+lod+'.jpg',1000,1060,-.055,.13,'image/jpeg');
    if(!lod)await snap(path.join(root,'thu-vien-3d','anh',slug+'.webp'),480,370,-.055,.13,'image/webp');
    assert.equal(new URL(page.url()).searchParams.get('mon'),slug);
    console.log(slug,lod);
   }
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
