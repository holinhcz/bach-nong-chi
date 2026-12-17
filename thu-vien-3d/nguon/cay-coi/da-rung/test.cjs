const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../../..');
const live=process.argv[2]==='live';
const site=live?'https://holinhcz.github.io/bach-nong-chi/':'https://local.test/';
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
  const page=await browser.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true});
  page.setDefaultTimeout(60000);
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  if(!live)await page.route('**/*',r=>{
   let file=path.join(root,new URL(r.request().url()).pathname);
   if(file.endsWith('/'))file+='index.html';
   return fs.existsSync(file)?r.fulfill({path:file}):r.fulfill({status:404});
  });
  const standalone=process.argv[2]==='standalone';
  const frame=standalone?page:page.frameLocator('iframe');
  const snap=name=>page.screenshot({path:(live?'live-':'test-')+name+'.jpg',quality:92});
  const btn=key=>frame.locator('#'+key);
  const ready=async()=>{await btn('auto').waitFor();await frame.locator('[aria-busy]').first().waitFor({state:'detached'});assert(await btn('status').isHidden())};
  const variants=['tang','phien','voi','cuoi'];
  if(!standalone){
   const library=site+'thu-vien-3d/?';
   for(const query of ['nhom=cay-xanh&mon=da-rung','mon=da-rung']){
    await page.goto(library+query,{waitUntil:'domcontentloaded'});
    assert.match(await page.locator('iframe').getAttribute('src'),/cay-da-360\/\?mon=da-rung(&|$)/);
   }
   await page.goto(library+'nhom=tham-nen&v=da-2',{waitUntil:'domcontentloaded'});
   await page.locator('[data-group="tham-nen"][data-model="da-rung"]').click();
   assert.match(await page.locator('iframe').getAttribute('src'),/da-rung-360\/\?mon=da-rung-tang(&|$)/);
   await ready();
   await page.locator('#back').click();
   await page.locator('dialog').waitFor({state:'hidden'});
  }
  await page.goto(site+(standalone?'da-rung-360/':'thu-vien-3d/?nhom=tham-nen&mon=da-rung-tang&v=da-2'),{waitUntil:'domcontentloaded'});
  await ready();
  {
   for(const id of variants){
    const name='da-rung-'+id;
    await frame.locator('[data-tree="'+name+'"]').click();
    await ready();
    await page.waitForURL(new RegExp('mon='+name));
    if(!standalone)for(const suffix of ['GLB','Blend'])assert((await page.locator('#download'+suffix).getAttribute('href')).includes(name+'.'+suffix.toLowerCase()+'?v=da-2'));
    assert.equal(await frame.locator('nav button:visible').count(),variants.length);
    await snap(id);
    for(const key of ['cap','under','foot','whole']){
     await btn('layers').click();await btn(key).click();
    }
    await btn('layers').click();await btn('clay').check();await snap(id+'-clay');await btn('clay').uncheck();await btn('layers').click();
    assert.equal(await frame.locator('canvas').evaluate(c=>c.getContext('webgl2').getError()),0);
   }
   for(const l of [1,2,0]){
    const b=frame.locator('[data-lod="'+l+'"]');
    await b.click();await ready();assert.equal(await b.getAttribute('aria-pressed'),'true');
   }
   await btn('layers').click();
   for(const key of ['base','decor','chips','bright','clay']){await btn(key).uncheck();await btn(key).check()}
   for(const w of [320,390,620,860,1340]){
    await page.setViewportSize({width:w,height:w>600?472:830});
    const info=await btn('settings').evaluate(el=>[el.getBoundingClientRect().left,el.scrollWidth-el.clientWidth]);
    assert(info[0]>=0&&info[1]<=1);
   }
   await btn('layers').click();
   await page.setViewportSize({width:390,height:844});
   assert.equal(await frame.locator('canvas').evaluate(c=>c.getContext('webgl2').getError()),0);
  }
  assert.deepEqual(errors,[]);
  console.log('OK',site,standalone?'standalone':'library');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
