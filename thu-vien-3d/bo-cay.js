'use strict';
// Build the ZIP locally, using exactly the GLBs loaded by the viewer.
function bindTreeZip(link,variants,asset,title){
 const table=Uint32Array.from({length:256},(_,n)=>{
  for(let i=0;i<8;i++)n=n&1?(n>>>1)^0xedb88320:n>>>1;
  return n;
 });
 const words=(...a)=>new Uint8Array(a.flatMap(v=>[v&255,(v>>>8)&255]));
 const dwords=(...a)=>words(...a.flatMap(v=>[v,v>>>16]));
 let loading=false;
 link.onclick=async e=>{
  e.preventDefault();
  if(loading)return;
  loading=true;
  const chunks=[],central=[],original=link.innerHTML;
  let offset=0,size=0,count=0;
  try{
   for(const [slug] of variants)for(let lod=0;lod<3;lod++){
    link.textContent='Đang đóng gói '+(++count)+'/'+(variants.length*3)+'…';
    const url=asset(slug,lod);
    const name=new TextEncoder().encode(url.split('?')[0].split('/').pop());
    const res=await fetch(url);
    if(!res.ok)throw Error('GLB');
    const data=new Uint8Array(await res.arrayBuffer());
    if(new DataView(data.buffer).getUint32(0,true)!==0x46546c67)throw Error('GLB');
    let crc=0xffffffff;
    for(let j=0;j<data.length;j++)crc=(crc>>>8)^table[(crc^data[j])&255];
    const info=[words(20,0,0,0,33),dwords(~crc,data.length,data.length),words(name.length,0)];
    chunks.push(dwords(0x04034b50),...info,name,new Blob([data]));
    central.push(dwords(0x02014b50),words(20),...info,words(0,0,0),dwords(0,offset),name);
    offset+=30+name.length+data.length;size+=46+name.length;
   }
   const zip=new Blob([...chunks,...central,dwords(0x06054b50),words(0,0,count,count),dwords(size,offset),words(0)],{type:'application/zip'});
   const a=document.createElement('a');
   a.href=URL.createObjectURL(zip);a.download=title+'.zip';a.click();
   setTimeout(()=>URL.revokeObjectURL(a.href),120000);link.innerHTML=original;
  }catch{link.textContent='Chưa tải được ZIP · Thử lại'}
  finally{loading=false}
 };
}
