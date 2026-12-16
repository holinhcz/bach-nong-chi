const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path');
// Render the leaf alpha mask with the real depth, mipmaps, LOD and camera transform.
// 72 points at head height on each ring, sampled from eight camera bearings.
fs.mkdirSync('audit',{recursive:true});
const root=path.resolve(__dirname,'../../../..');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
 const page=await browser.newPage({viewport:{width:340,height:380}});
 page.on('pageerror',err=>console.error(err));
 await page.route('**/*',route=>{
  const {pathname}=new URL(route.request().url());
  const file=path.join(root,pathname,pathname.endsWith('/')?'index.html':'');
  if(!fs.existsSync(file))return route.fulfill({status:404});
  if(pathname.endsWith('/studio.js')){
   const js=fs.readFileSync(file,'utf8').replace('pixel=vec4(pow(max(vec3(0),outC),vec3(.45455)),1.);','pixel=vec4(1.);').replace('pixel=vec4(color,1.);','pixel=vec4(0.,0.,0.,1.);');
   if(!js.includes('pixel=vec4(1.);')||!js.includes('pixel=vec4(0.,0.,0.,1.);'))throw Error('Unexpected shader output');
   return route.fulfill({body:js,contentType:'text/javascript'});
  }
  return route.fulfill({path:file});
 });
 await page.goto('https://local.test/lim-xanh-360/');
 await page.waitForFunction(()=>!document.querySelector('[aria-busy]'));
 for(const j of [0,1,2]){
  for(const lod of [0,1,2]){
   let snaps=await page.evaluate(async([i,l])=>{
    if(id!==i||level!==l)await loadTree(l,i);
    if(id!==i||level!==l||!active)throw Error(statusBox.textContent);
    if(pending){cancelAnimationFrame(pending);pending=0}
    const gl=canvas.getContext('webgl2');
    const w=512, k=10, y=12, el=56*Math.PI/180;
    canvas.width=w;canvas.height=w;
    const pixel=new Uint8Array(w*w*4);
    const radii=[6,10,14,18,22];
    const hidden=['Trunk','Roots','Boughs','Twigs','Petioles','Fruit','Litter','Grass'];
    const view=[];
    for(let turn=0;turn<8;turn++){
     const az=turn*Math.PI/4;
     active({az,el,y,pale:true,zoom:k/Math.min(w/20.1,w/16.8),hidden});
     gl.readPixels(0,0,w,w,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
     if(gl.getError())throw Error('webgl');
     const test=(x,z)=>{
      const u=x*Math.cos(az)-z*Math.sin(az);
      const v=(1.7-y)*Math.cos(el)-Math.sin(el)*(x*Math.sin(az)+z*Math.cos(az));
      const X=Math.floor(w*.5+k*u), Y=Math.floor(w*.5+k*v);
      if(X<0||Y<0||X>=w||Y>=w)throw Error('framing');
      return +(pixel[4*(X+Y*w)]>=128);
     }
     const counts=radii.map(r=>{
      let n=0;
      for(let i=0;i<72;i++)n+=test(r*Math.cos(i*Math.PI/36),r*Math.sin(i*Math.PI/36));
      return n;
     });
     let area=0;
     for(let i=0;i<pixel.length;i+=4)area+=+(pixel[i]>=128);
     view.push({turn,counts,area});
    }
    return view;
   },[j,lod]);
   fs.writeFileSync('audit/mask'+j+'-'+lod+'.json',JSON.stringify(snaps));
   console.log(j,lod, snaps[0].counts.map((_,i)=>Math.round(snaps.reduce((sum,a)=>sum+a.counts[i],0)/5.76)));
  }
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
