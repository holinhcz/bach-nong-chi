const {chromium}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict');
const mode=process.argv[2]||'trial'
;(async()=>{
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
 try{
 const p=await browser.newPage({viewport:{width:1540,height:960}});
 p.on('pageerror',e=>console.error(e.message));
 if(!process.argv[2])await p.route('**/*',route=>{
 let path='patch'+new URL(route.request().url()).pathname
 if(path.startsWith('patch/thu-vien-3d/tep/dau-')&&!fs.existsSync(path))return route.fulfill({status:404});
 if(path.endsWith('/'))path+='index.html';
 if(fs.existsSync(path))return route.fulfill({path})
 return route.fulfill({status:204})
 })
 await p.goto(process.argv[2]||'https://local.test/co-ta-360/rung.html?v=ct-2');
 await p.waitForSelector('canvas[data-ready="200"],output:not([hidden])',{timeout:40000});
 await p.waitForFunction(()=>document.querySelector('canvas').dataset.ready||!document.querySelector('output').textContent.includes('Đang tải'),null,{timeout:60000});
 if(!await p.locator('output').isHidden())throw Error(await p.locator('output').innerText());
 assert.equal(await p.locator('canvas').getAttribute('data-ready'),'200');
 const snap=async path=>p.screenshot({path,quality:95,timeout:60000});
 await snap(process.argv[2]?'forest-live.jpg':'Rung-co-ta-V2.jpg');
 await p.locator('#plus').click();
 await p.mouse.move(330,350);await p.mouse.down();await p.mouse.move(430,340);await p.mouse.up();
 await p.setViewportSize({width:390,height:813});
 await snap('forest-phone.jpg');
 await p.locator('#wind').check();await p.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok()))));await p.locator('#wind').uncheck();
 assert.equal(await p.locator('canvas').evaluate(c=>c.getContext('webgl2').getError()),0);
 console.log('200 OK');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
