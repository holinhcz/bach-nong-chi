const {chromium}=require('playwright'),fs=require('fs');
(async()=>{
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
 const p=await browser.newPage();
 await p.route('**/*',r=>r.fulfill({path:'Vuon-chuoi-V3.1.glb',headers:{'Access-Control-Allow-Origin':'*'}}))
 let src=fs.readFileSync('patch/chuoi-viet-360/studio.js','utf8').replace('*.189;', '*.061;').replace('Litter:6','Litter:6,Ground:9,Stone:13').replace('if(kind==5)', 'if(kind==9){ c*=.62+.51*noise(P.xz*9.)+.34*noise(P.xz*44.);lightness=.38;} if(kind==13){c*=.74+.26*noise(P.xz*3.)+.23*noise(P.xz*56.);lightness=.445;} if(kind==5)')
 await p.addScriptTag({content:src})
 let pic=await p.evaluate(async()=>{
 const bin=await (await fetch('https://local.test/yard.glb')).arrayBuffer(),can=document.createElement('canvas');can.width=1800;can.height=1250
 const render=studio(can,bin,await readGrain(bin));render({az:-.257,el:.79,zoom:1.222,y:2.53,pale:true})
 return can.toDataURL('image/jpeg',.91).split(',')[1]})
 fs.writeFileSync('Vuon-chuoi-V3.1.jpg',Buffer.from(pic,'base64'))
 }finally{await browser.close()}
})()
