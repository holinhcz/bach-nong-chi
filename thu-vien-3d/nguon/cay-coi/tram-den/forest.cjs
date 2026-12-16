const {chromium}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict');
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
 try{
 const p=await browser.newPage({viewport:{width:1540,height:960}});
 p.on('pageerror',e=>console.error(e.message));
 if(!process.argv[2])await p.route('**/*',route=>{
 let path=require('path').resolve(__dirname,'../../../..')+new URL(route.request().url()).pathname
 if(path.endsWith('/'))path+='index.html';
 if(fs.existsSync(path))return route.fulfill({path})
 return route.fulfill({status:204})
 })
 await p.goto(process.argv[2]||'https://local.test/tram-den-360/rung.html?v=tram-2');
 await p.waitForSelector('canvas[data-ready="90"],output:not([hidden])',{timeout:40000});
 await p.waitForFunction(()=>document.querySelector('canvas').dataset.ready||!document.querySelector('output').textContent.includes('Đang tải'),null,{timeout:60000});
 if(!await p.locator('output').isHidden())throw Error(await p.locator('output').innerText());
 assert.equal(await p.locator('canvas').getAttribute('data-ready'),'90');
 const snap=async path=>p.screenshot({path,quality:95,timeout:60000});
 await snap(process.argv[2]?'forest-live.jpg':'Rung-tram-den-V2.jpg');
 await p.locator('#tactical').click();
 await p.mouse.move(550,415);
 const full=await snap('tactical.jpg');
 await p.mouse.click(550,415);
 const open=await snap('peek.jpg');
 assert(!open.equals(full),'Tap did not reveal the ground');
 await p.mouse.click(550,415);
 assert((await p.screenshot({type:'jpeg',quality:95})).equals(full),'Tap did not restore canopy');
 await p.locator('#canopy').uncheck();
 await snap('bare-grove.jpg');
 await p.locator('#canopy').check();
 await p.locator('#plus').click();
 await p.mouse.move(330,350);await p.mouse.down();await p.mouse.move(430,340);await p.mouse.up();
 await p.setViewportSize({width:390,height:813});
 await snap('forest-phone.jpg');
 assert.equal(await p.locator('canvas').evaluate(c=>c.getContext('webgl2').getError()),0);
 // Check both sides of the responsive breakpoint, including landscape phones.
 for(const width of [320,390,620,621,640,643,720,721,820]){
  await p.setViewportSize({width,height:width<600?760:390});
  const boxes=await p.evaluate(()=>['header','#tools','nav'].map(id=>document.querySelector(id).getBoundingClientRect().toJSON()));
  for(const [i,r] of boxes.entries()){
   assert(r.left>=0 && r.right<=width,'Clipped controls at '+width);
   for(const t of boxes.slice(0,i))assert(r.left>=t.right || r.right<=t.left || r.top>=t.bottom || r.bottom<=t.top,'Overlapping controls at '+width);
  }
 }
 console.log('90 OK');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
