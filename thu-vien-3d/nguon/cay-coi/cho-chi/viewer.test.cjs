// Run with Node and Playwright from a checkout containing the Chò chỉ assets.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const path=require('node:path');
const root=path.resolve(__dirname,'../../../..');
const url='https://local.test/cho-chi-360/';

(async()=>{
 const browser=await chromium.launch({
  executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',
  args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']
 });
 try{
  const page=await browser.newPage({viewport:{width:390,height:813}});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  let failNext=false;
  await page.route('**/*',route=>{
   const {pathname,origin}=new URL(route.request().url());
   if(origin!=='https://local.test')return route.abort();
   if(failNext&&pathname.endsWith('.glb')){
    failNext=false;
    return route.fulfill({status:503});
   }
   return route.fulfill({path:path.join(root,pathname,pathname.endsWith('/')?'index.html':'')});
  });
  async function check(slug,lod){
   await page.locator('[aria-busy]').first().waitFor({state:'detached'});
   await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>resolve())));
   assert.equal(await page.locator('[data-tree][aria-pressed=true]').getAttribute('data-tree'),slug);
   assert.equal(await page.locator('[data-lod][aria-pressed=true]').getAttribute('data-lod'),String(lod));
   const params=new URL(page.url()).searchParams;
   assert.equal(params.get('mon'),slug);
   assert.equal(Number(params.get('lod')),lod);
   assert.equal(await page.locator('#near-file').getAttribute('download'),slug+'.glb');
   assert.equal(await page.locator('canvas').evaluate(c=>c.getContext('webgl2').getError()),0);
  }
  await page.goto(url+'?lod=2');
  await page.waitForSelector('#auto');
  // Both clicks in one task so the first fetch cannot finish between them.
  const clickPair=(a,b)=>page.evaluate(([a,b])=>{
   document.querySelector(a).click();
   document.querySelector(b).click();
  },[a,b]);
  await clickPair('[data-tree=cho-ngan-nam]','[data-lod="1"]');
  await check('cho-ngan-nam',1);
  await clickPair('[data-lod="2"]','[data-tree=cho-dai-thu]');
  await check('cho-dai-thu',2);

  failNext=true;
  await page.locator('[data-tree=cho-ngan-nam]').click();
  await page.waitForSelector('#status:not([hidden])');
  await check('cho-dai-thu',2);
  await page.locator('[data-lod="1"]').click();
  await check('cho-dai-thu',1);

  for(const slug of ['cho-dai-thu','cho-truong-thanh','cho-ngan-nam']){
   await page.locator('[data-tree='+slug+']').click();
   await page.locator('[aria-busy]').first().waitFor({state:'detached'});
   for(const lod of [0,1,2]){
    await page.locator('[data-lod="'+lod+'"]').click();
    await check(slug,lod);
   }
  }

  const movement=await page.evaluate(()=>{
   scale(50,50,70);
   const x=dx,y=dy;
   pan(1,1);
   return [(dx-x)*canvas.clientWidth,(dy-y)*canvas.clientHeight];
  });
  assert.ok(Math.abs(movement[0]-1)<1e-6&&Math.abs(movement[1]+1)<1e-6);

  await page.addInitScript(()=>{window.createImageBitmap=undefined});
  await page.goto(url+'?lod=2');
  await page.waitForSelector('#auto');
  await check('cho-truong-thanh',2);
  assert.deepEqual(errors,[]);
  console.log('Chò chỉ OK: 9 GLBs, rapid changes, failed load, pan, fallback texture');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
