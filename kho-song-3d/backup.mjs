import {rackOf,normalize,itemKey,positive,total} from './data.mjs';

export const MAX_BACKUP=8*1024*1024;
const FORMAT='kho-song-3d';
const isInt=(n,low=0)=>Number.isSafeInteger(n)&&n>=low;
const cleanText=(v,max)=>typeof v==='string'&&v.length>0&&v.length<=max&&v.trim()===v;
const validDate=v=>typeof v==='string'&&v.length<=32&&Number.isFinite(Date.parse(v));
const fail=()=>{throw Error('Tệp không phải bản sao Kho Sống hợp lệ hoặc đã bị sửa. Kho hiện tại chưa thay đổi.');};
export const stockMode=s=>s.mode==='live'?'live':'demo';
export const emptyStock=()=>({version:3,mode:'live',rev:0,items:[],journal:[]});
export const stockSummary=s=>({mode:stockMode(s),units:total(positive(s)),positions:new Set(positive(s).map(i=>i.bin)).size,journals:s.journal.length});
function item(i){
 if(!i||!cleanText(i.code,32)||!cleanText(i.size,70)||!cleanText(i.material,48))fail();
 return normalize(i);
}
export function makeBackup(s,date=new Date().toISOString()){
 return JSON.stringify({format:FORMAT,backupVersion:1,createdAt:date,stock:{...s,mode:stockMode(s)}});
}
export function parseBackup(raw){
 if(typeof raw!=='string'||raw.length>MAX_BACKUP)fail();
 let f;try{f=JSON.parse(raw);}catch{fail();}
 if(!f||f.format!==FORMAT||f.backupVersion!==1||!validDate(f.createdAt))fail();
 const s=f.stock;
 if(!s||s.version!==3||!['demo','live'].includes(s.mode)||!isInt(s.rev)||!Array.isArray(s.items)||!Array.isArray(s.journal)||s.journal.length!==s.rev)fail();
 const ids=new Set(),keys=new Set();let units=0;
 const items=s.items.map(i=>{
  const model=item(i);
  if(!rackOf(i.bin)||!isInt(i.qty)||!cleanText(i.id,48)||!/^seed-\d+$|^item-\d+$/.test(i.id)||ids.has(i.id)||s.mode==='live'&&i.id.startsWith('seed-'))fail();
  const key=JSON.stringify([i.bin,itemKey(model)]);if(keys.has(key))fail();
  ids.add(i.id);keys.add(key);units+=i.qty;if(!isInt(units))fail();
  return {id:i.id,bin:i.bin,...model,qty:i.qty};
 });
 const journal=s.journal.map((j,index)=>{
  const model=item(j);
  if(j.id!=='P'+String(s.rev-index).padStart(4,'0')||!['in','out'].includes(j.kind)||!validDate(j.at)||!isInt(j.qty,1)||j.qty>999999||!Array.isArray(j.lines)||!j.lines.length||j.lines.length>94||j.kind==='in'&&j.lines.length!==1)fail();
  const seen=new Set();let sum=0;
  const lines=j.lines.map(l=>{
   const part=item(l);
   if(!rackOf(l.bin)||seen.has(l.bin)||!isInt(l.qty,1)||l.qty>j.qty||itemKey(part)!==itemKey(model)||j.kind==='out'&&!ids.has(l.id))fail();
   seen.add(l.bin);sum+=l.qty;
   return { ...(j.kind==='out'?{id:l.id}:{}),bin:l.bin,...part,qty:l.qty };
  });
  if(sum!==j.qty)fail();
  return {id:j.id,kind:j.kind,qty:j.qty,at:j.at,...model,lines};
 });
 return {createdAt:f.createdAt,stock:{version:3,mode:s.mode,rev:s.rev,items,journal}};
}
