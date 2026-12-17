const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../..');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
  const page=await browser.newPage({viewport:{width:560,height:580}});
  const errors=[];
  page.on('pageerror',e=>{console.error(e);errors.push(e.message)});
  page.on('console',m=>{if(m.type()==='error'&&!m.text().includes('404'))console.error(m.text())});
  await page.route('**/*',r=>{
   const pathname=new URL(r.request().url()).pathname;
   const file=path.join(root,pathname,pathname.endsWith('/')?'index.html':'');
   return fs.existsSync(file)?r.fulfill({path:file}):r.fulfill({status:404});
  });
  await page.goto('https://local.test/dia-chat-360/');
  await page.waitForFunction(()=>!document.querySelector('[aria-busy]'));
  assert(await page.locator('#status').isHidden());
  const keys=process.argv.length>2?process.argv.slice(2).map(Number):Array.from({length:144},(_,i)=>i);
  for(const n of keys){
   const k=Math.floor(n/3),slug='dc-'+String(k+1).padStart(2,'0')+'-'+(n%3+1);
   const file=path.join(root,'thu-vien-3d','tep',slug+'.glb');
   for(let i=0;!fs.existsSync(file)&&i<240;i++)await new Promise(r=>setTimeout(r,1000));
   const data=await page.evaluate(async([slug,k])=>{
    if(pending){cancelAnimationFrame(pending);pending=0}
    const buf=await (await fetch(asset(slug))).arrayBuffer();
    bounds=prepare(buf);active?.dispose();active=await studio(canvas,buf);
    const [az,el]=pose(k);
    canvas.width=600;canvas.height=446;
    const [tw,th,cx,cy]=framing(az,el),unit=Math.min(600/tw,446/th)*.83;
    active({az,el,y:0,zoom:unit/Math.min(600/20.1,446/16.8),pale:true,dx:-cx*unit/600,dy:-cy*unit/446});
    if(canvas.getContext('webgl2').getError())throw Error(slug);
    return canvas.toDataURL('image/webp',.938).split(',')[1];
   },[slug,k]);
   fs.writeFileSync(path.join(root,'thu-vien-3d','anh',slug+'.webp'),Buffer.from(data,'base64'));
   console.log(slug,data.length)
  }
  assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
