const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../../..'),live=process.argv.includes('live');
const site=live?'https://holinhcz.github.io/bach-nong-chi/':'https://local.test/';
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
 const page=await browser.newPage({viewport:{width:1140,height:760}});
 const errors=[];page.on('pageerror',err=>errors.push(err.message));
 if(!live)await page.route('**/*',r=>{
  let file=path.join(root,new URL(r.request().url()).pathname);
  if(file.endsWith('/'))file+='index.html';
  return fs.existsSync(file)?r.fulfill({path:file}):r.fulfill({status:404});
 });
 await page.goto(site+'thu-vien-3d/?nhom=tham-nen&mon=reu-dat-am&v=dat-am-1');
 const f=page.frameLocator('iframe');
 const snap=name=>page.screenshot({path:(live?'live-':'dev-')+name+'.jpg',quality:90});
 await f.locator('nav').waitFor({timeout:90000});
 for(const ext of ['GLB','Blend'])assert((await page.locator('#download'+ext).getAttribute('href')).includes('reu-dat-am.'+ext.toLowerCase()));
 const angles=f.locator('nav button');
 for(const i of [0,1,2,3,4,5,6,7]){
  await angles.nth(i).click();
  await snap('angle'+i);
 }
 await f.locator('#photo').click();
 assert(await f.locator('#original').evaluate(el=>el.naturalWidth===1800));
 await snap('photo');await f.locator('#model').click();
 await page.setViewportSize({width:390,height:844});
 await f.locator('#reset').click();await snap('phone');
 await f.locator('#plus').click();await f.locator('#minus').click();
 await f.locator('#auto').click();await f.locator('#auto').click();
 assert.equal(await f.locator('canvas').evaluate(c=>c.getContext('webgl2').getError()),0);
 await page.locator('#back').click();
 assert.equal(await page.locator('#grid [data-model="reu-rung"]').count(),1);
 await snap('cards');await page.locator('#grid [data-model="reu-dat-am"]').click();
 await f.locator('nav').waitFor();
 assert.deepEqual(errors,[]);
 console.log('OK',site);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
