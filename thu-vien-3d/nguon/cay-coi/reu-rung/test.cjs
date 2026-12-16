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
  await page.goto(site+(standalone?'reu-rung-360/':'thu-vien-3d/?nhom=tham-nen&mon=reu-rung-dem&v=reu-1'),{waitUntil:'domcontentloaded'});
  if(!standalone){
   assert.equal(await page.locator('#grid [data-model="reu-rung"]').count(),1);
   assert.equal(await page.locator('#groupName').textContent(),'Thảm nền rừng');
  }
  const btn=key=>frame.locator('#'+key);
  await btn('auto').waitFor();
  const ready=async()=>frame.locator('[aria-busy]').first().waitFor({state:'detached'});
  await ready();
  assert.notEqual(await btn('capsule').getAttribute('hidden'),null);
  for(const id of ['dem','bo','sao','long-chim','bao-tu']){
   const name='reu-rung-'+id;
   await frame.locator('[data-tree="'+name+'"]').click();
   await ready();
   await page.waitForURL(new RegExp('mon='+name));
   if(!standalone)for(const suffix of ['GLB','Blend'])assert((await page.locator('#download'+suffix).getAttribute('href')).includes(name+'.'+suffix.toLowerCase()+'?v=reu-1'));
   await snap(id);
   assert(await btn('status').isHidden());
  }
  await btn('layers').click();
  for(const w of [320,360,390,430,640,820]){
   await page.setViewportSize({width:w,height:w>600?395:830});
   const info=await btn('settings').evaluate(el=>[el.getBoundingClientRect().left,el.scrollWidth-el.clientWidth]);
   assert(info[0]>=0 && info[1]<=1,'Settings exceed width '+w+' '+info);
  }
  await page.setViewportSize({width:390,height:844});
  await btn('mat').uncheck();await btn('mat').check();
  await btn('setae').uncheck();await btn('setae').check();
  await btn('layers').click();
  for(const part of ['edge','shoot','top','capsule','whole']){
   await btn('layers').click();await btn(part).click();await snap(part);
  }
  for(const l of [1,2,0]){
   const b=frame.locator('[data-lod="'+l+'"]');
   await b.click();await ready();
   assert.equal(await b.getAttribute('aria-pressed'),'true');
   assert.equal(await btn('capsule').getAttribute('hidden'),null);
  }
  assert.equal(await frame.locator('canvas').evaluate(c=>c.getContext('webgl2').getError()),0);
  if(!standalone){
   await page.locator('#back').click();
   for(const width of [320,390,570,820,1180,1366]){
    await page.setViewportSize({width,height:860});
    const overflow=await page.locator('#tabs button').evaluateAll(buttons=>buttons.filter(b=>b.scrollWidth>b.clientWidth+1).map(b=>b.innerText));
    assert.deepEqual(overflow,[],'Tab width '+width+' '+overflow);
   }
   await snap('gallery');
   await page.locator('[data-model="reu-rung"]').click();
   await ready();
   await btn('auto').waitFor();
  }
  assert.deepEqual(errors,[]);
  console.log('OK',site,standalone?'standalone':'library');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
