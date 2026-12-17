const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../..'),live=process.argv.includes('live');
const site=live?'https://holinhcz.github.io/bach-nong-chi/':'https://local.test/';
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
  const page=await browser.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true});
  const errors=[];
  page.setDefaultTimeout(60000);
  page.on('pageerror',e=>{console.error(e);errors.push(e.message)});
  if(!live)await page.route('**/*',r=>{
   const pathname=new URL(r.request().url()).pathname;
   const file=path.join(root,pathname,pathname.endsWith('/')?'index.html':'');
   return fs.existsSync(file)?r.fulfill({path:file}):r.fulfill({status:404});
  });
  const view=page.frameLocator('iframe'),btn=k=>view.locator('#'+k);
  const ready=async()=>{await btn('auto').waitFor();await view.locator('[aria-busy]').first().waitFor({state:'detached'});assert(await btn('status').isHidden())};
  const snap=key=>page.screenshot({path:(live?'live-':'test-')+key+'.jpg',quality:92});
  await page.goto(site+'thu-vien-3d/?nhom=dia-chat&v=dc2',{waitUntil:'domcontentloaded'});
  const cards=page.locator('.card[data-group="dia-chat"]');
  assert.equal(await cards.count(),48);
  await page.locator('.card[data-model="dc-01"] img').evaluate(img=>img.decode());
  await snap('mobile');
  for(const width of [320,390,560,650,768,860,1024,1152,1368]){
   await page.setViewportSize({width,height:width>720?940:844});
   const fit=await page.evaluate(()=>[document.body.scrollWidth-innerWidth,...Array.from(document.querySelectorAll('.tab'),e=>e.scrollWidth-e.clientWidth)]);
   assert(Math.max(...fit)<=1,width+' '+fit);
  }
  await page.locator('.card[data-model="dc-05"] img').evaluate(img=>img.decode());
  await snap('desktop');
  const items=await page.evaluate(()=>JSON.parse(document.getElementById('models').textContent).filter(x=>x.group==='dia-chat'));
  const zones=[...new Set(items.map(m=>m.zone))];
  assert.equal(zones.length,12);
  for(const zone of zones){
   await page.selectOption('#terrain',zone);
   assert.equal(await cards.count(),4);
  }
  await page.selectOption('#terrain','');
  await page.fill('#geoSearch','thach anh');
  assert.equal(await cards.count(),2);
  await page.fill('#geoSearch','khongco');
  assert(await page.locator('#geoEmpty').isVisible());
  await page.fill('#geoSearch','');
  await page.setViewportSize({width:390,height:844});
  for(const i of (process.argv.includes('all')?items.map((_,i)=>i):[44,36,11,17])){
   const item=items[i];
   await page.locator('.card[data-model="'+item.id+'"]').click();
   await ready();
   for(const [j,m] of item.variants.entries()){
    const b=view.locator('[data-model="'+m.id+'"]');
    if(j){await b.click();await ready()}
    await page.waitForURL(new RegExp('mon='+m.id+'(&|$)'));
    for(const suffix of ['GLB','Blend'])assert((await page.locator('#download'+suffix).getAttribute('href')).includes(m.id+'.'+suffix.toLowerCase()+'?v=dc2'));
    assert.equal(await b.getAttribute('aria-pressed'),'true');
    assert.equal(await view.locator('canvas').evaluate(c=>c.getContext('webgl2').getError()),0);
    if(j===0&&[44,36,11,17].includes(i))await snap(item.id);
   }
   if(i===44){
    for(const key of ['top','under','foot','whole']){await btn('layers').click();await btn(key).click()}
    await btn('auto').click();await btn('auto').click();
    await btn('layers').click();await btn('clay').check();await btn('bright').uncheck();await btn('layers').click();
    await btn('reset').click();
   }
   await page.locator('#back').click();
   await page.locator('dialog').waitFor({state:'hidden'});
   console.log(item.id,'ok')
  }
  for(const [id,src] of [['tham-nen&mon=da-rung','da-rung-360'],['cay-xanh&mon=da-rung','cay-da-360'],['dia-chat&mon=dc-39-3','dia-chat-360']]){
   await page.goto(site+'thu-vien-3d/?nhom='+id,{waitUntil:'domcontentloaded'});
   assert((await page.locator('iframe').getAttribute('src')).includes(src));
  }
  await ready();
  assert.deepEqual(errors,[]);
  console.log('OK',site)
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
