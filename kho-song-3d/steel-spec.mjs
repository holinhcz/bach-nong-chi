import {fold} from './data.mjs';
// Only unambiguous, supported formats. Reject unknown or out-of-bay shapes rather than guessing.
export function profileSpec(item){
 const size=fold(item.size).replaceAll('×','x').replaceAll('ø','o').replaceAll('⌀','o');
 const code=fold(item.code),prime=size.split(/[·;|]|\bdai\b|\blength\b|\bl\s*=/)[0].trim();
 const number=t=>Number(t.includes(',')?t.replace(/\.(?=\d{3}(?:\.|,|$))/g,'').replace(',','.'):t.replace(/\.(?=\d{3}(?:\.|$))/g,''));
 const dims=prime.match(/\d+(?:[.,]\d+)*/g)?.map(t=>number(t)/1000)||[];
 const match=size.match(/(?:dai|length|l\s*=)\s*(\d+(?:[.,]\d+)*)\s*(mm|cm|m)\b/);
 const length=match?number(match[1])*({m:1,cm:.01,mm:.001}[match[2]]):0;
 const mm=/\bmm\b/.test(prime);
 if(!mm||dims.some(x=>!Number.isFinite(x)||x<=0))return null;
 if(code.startsWith('tam')&&dims.length===3&&dims[0]<=2.05&&dims[1]<=1.28&&dims[2]<.060&&dims[2]<dims[1]/4)return {type:'plate',length:dims[0],width:dims[1],height:dims[2]};
 if(length<=0||length>2.07)return null;
 if(code.startsWith('hop')&&dims.length===3&&dims[0]<=.25&&dims[1]<=.25&&dims[2]*2<Math.min(...dims.slice(0,2)))return {type:'box',length,width:dims[0],height:dims[1],wall:dims[2]};
 if(code.startsWith('ong')&&dims.length===2&&dims[0]<=.25&&dims[1]*2<dims[0])return {type:'pipe',length,width:dims[0],height:dims[0],wall:dims[1]};
 if(code.startsWith('tron')&&dims.length===1&&dims[0]<=.25)return {type:'rod',length,width:dims[0],height:dims[0]};
 if(code.startsWith('v-')&&dims.length===3&&dims[0]<=.25&&dims[1]<=.25&&dims[2]<Math.min(...dims.slice(0,2)))return {type:'angle',length,width:dims[0],height:dims[1],wall:dims[2]};
 return null;
}
