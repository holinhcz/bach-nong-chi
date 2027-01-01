(()=>{var D1=0,fo=1,U1=2;var po=1,N1=2,hn=3,Sn=0,Lt=1,St=2,un=0,ii=1,mo=2,xo=3,go=4,F1=5,Gn=100,O1=101,B1=102,z1=103,V1=104,k1=200,G1=201,H1=202,W1=203,ar=204,or=205,X1=206,q1=207,Y1=208,Z1=209,J1=210,$1=211,K1=212,Q1=213,j1=214,Rr=0,Ir=1,Pr=2,si=3,Lr=4,Dr=5,Ur=6,Nr=7,_o=0,ec=1,tc=2,En=0,nc=1,ic=2,sc=3,rc=4,ac=5,oc=6,cc=7;var vo=300,li=301,hi=302,Fr=303,Or=304,Ss=306,cr=1e3,rn=1001,lr=1002,Ft=1003,lc=1004;var Ts=1005;var It=1006,Br=1007;var dn=1008;var fn=1009,yo=1010,bo=1011,Yi=1012,zr=1013,Yn=1014,Ot=1015,ui=1016,Vr=1017,kr=1018,Zi=1020,Mo=35902,So=35899,To=1021,wo=1022,Tt=1023,Oi=1026,Ji=1027,Ao=1028,Gr=1029,Hr=1030,Wr=1031;var Xr=1033,ws=33776,As=33777,Es=33778,Cs=33779,qr=35840,Yr=35841,Zr=35842,Jr=35843,$r=36196,Kr=37492,Qr=37496,jr=37808,ea=37809,ta=37810,na=37811,ia=37812,sa=37813,ra=37814,aa=37815,oa=37816,ca=37817,la=37818,ha=37819,ua=37820,da=37821,fa=36492,pa=36494,ma=36495,xa=36283,ga=36284,_a=36285,va=36286;var cs=2300,hr=2301,sr=2302,ao=2400,oo=2401,co=2402;var hc=3200,uc=3201;var dc=0,fc=1,Cn="",Rt="srgb",ri="srgb-linear",ls="linear",Je="srgb";var ti=7680;var lo=519,pc=512,mc=513,xc=514,Eo=515,gc=516,_c=517,vc=518,yc=519,ho=35044;var Co="300 es",en=2e3,hs=2001;function Ro(i){for(let e=i.length-1;e>=0;--e)if(i[e]>=65535)return!0;return!1}function Bi(i){return document.createElementNS("http://www.w3.org/1999/xhtml",i)}function bc(){let i=Bi("canvas");return i.style.display="block",i}var m1={},zi=null;function Io(...i){let e="THREE."+i.shift();zi?zi("log",e,...i):console.log(e,...i)}function Ie(...i){let e="THREE."+i.shift();zi?zi("warn",e,...i):console.warn(e,...i)}function Be(...i){let e="THREE."+i.shift();zi?zi("error",e,...i):console.error(e,...i)}function Vi(...i){let e=i.join(" ");e in m1||(m1[e]=!0,Ie(...i))}function Mc(i,e,t){return new Promise(function(n,s){function r(){switch(i.clientWaitSync(e,i.SYNC_FLUSH_COMMANDS_BIT,0)){case i.WAIT_FAILED:s();break;case i.TIMEOUT_EXPIRED:setTimeout(r,t);break;default:n()}}setTimeout(r,t)})}var Tn=class{addEventListener(e,t){this._listeners===void 0&&(this._listeners={});let n=this._listeners;n[e]===void 0&&(n[e]=[]),n[e].indexOf(t)===-1&&n[e].push(t)}hasEventListener(e,t){let n=this._listeners;return n===void 0?!1:n[e]!==void 0&&n[e].indexOf(t)!==-1}removeEventListener(e,t){let n=this._listeners;if(n===void 0)return;let s=n[e];if(s!==void 0){let r=s.indexOf(t);r!==-1&&s.splice(r,1)}}dispatchEvent(e){let t=this._listeners;if(t===void 0)return;let n=t[e.type];if(n!==void 0){e.target=this;let s=n.slice(0);for(let r=0,a=s.length;r<a;r++)s[r].call(this,e);e.target=null}}},bt=["00","01","02","03","04","05","06","07","08","09","0a","0b","0c","0d","0e","0f","10","11","12","13","14","15","16","17","18","19","1a","1b","1c","1d","1e","1f","20","21","22","23","24","25","26","27","28","29","2a","2b","2c","2d","2e","2f","30","31","32","33","34","35","36","37","38","39","3a","3b","3c","3d","3e","3f","40","41","42","43","44","45","46","47","48","49","4a","4b","4c","4d","4e","4f","50","51","52","53","54","55","56","57","58","59","5a","5b","5c","5d","5e","5f","60","61","62","63","64","65","66","67","68","69","6a","6b","6c","6d","6e","6f","70","71","72","73","74","75","76","77","78","79","7a","7b","7c","7d","7e","7f","80","81","82","83","84","85","86","87","88","89","8a","8b","8c","8d","8e","8f","90","91","92","93","94","95","96","97","98","99","9a","9b","9c","9d","9e","9f","a0","a1","a2","a3","a4","a5","a6","a7","a8","a9","aa","ab","ac","ad","ae","af","b0","b1","b2","b3","b4","b5","b6","b7","b8","b9","ba","bb","bc","bd","be","bf","c0","c1","c2","c3","c4","c5","c6","c7","c8","c9","ca","cb","cc","cd","ce","cf","d0","d1","d2","d3","d4","d5","d6","d7","d8","d9","da","db","dc","dd","de","df","e0","e1","e2","e3","e4","e5","e6","e7","e8","e9","ea","eb","ec","ed","ee","ef","f0","f1","f2","f3","f4","f5","f6","f7","f8","f9","fa","fb","fc","fd","fe","ff"],x1=1234567,as=Math.PI/180,ki=180/Math.PI;function $i(){let i=Math.random()*4294967295|0,e=Math.random()*4294967295|0,t=Math.random()*4294967295|0,n=Math.random()*4294967295|0;return(bt[i&255]+bt[i>>8&255]+bt[i>>16&255]+bt[i>>24&255]+"-"+bt[e&255]+bt[e>>8&255]+"-"+bt[e>>16&15|64]+bt[e>>24&255]+"-"+bt[t&63|128]+bt[t>>8&255]+"-"+bt[t>>16&255]+bt[t>>24&255]+bt[n&255]+bt[n>>8&255]+bt[n>>16&255]+bt[n>>24&255]).toLowerCase()}function He(i,e,t){return Math.max(e,Math.min(t,i))}function Po(i,e){return(i%e+e)%e}function Dl(i,e,t,n,s){return n+(i-e)*(s-n)/(t-e)}function Ul(i,e,t){return i!==e?(t-i)/(e-i):0}function os(i,e,t){return(1-t)*i+t*e}function Nl(i,e,t,n){return os(i,e,1-Math.exp(-t*n))}function Fl(i,e=1){return e-Math.abs(Po(i,e*2)-e)}function Ol(i,e,t){return i<=e?0:i>=t?1:(i=(i-e)/(t-e),i*i*(3-2*i))}function Bl(i,e,t){return i<=e?0:i>=t?1:(i=(i-e)/(t-e),i*i*i*(i*(i*6-15)+10))}function zl(i,e){return i+Math.floor(Math.random()*(e-i+1))}function Vl(i,e){return i+Math.random()*(e-i)}function kl(i){return i*(.5-Math.random())}function Gl(i){i!==void 0&&(x1=i);let e=x1+=1831565813;return e=Math.imul(e^e>>>15,e|1),e^=e+Math.imul(e^e>>>7,e|61),((e^e>>>14)>>>0)/4294967296}function Hl(i){return i*as}function Wl(i){return i*ki}function Xl(i){return(i&i-1)===0&&i!==0}function ql(i){return Math.pow(2,Math.ceil(Math.log(i)/Math.LN2))}function Yl(i){return Math.pow(2,Math.floor(Math.log(i)/Math.LN2))}function Zl(i,e,t,n,s){let r=Math.cos,a=Math.sin,o=r(t/2),c=a(t/2),l=r((e+n)/2),h=a((e+n)/2),u=r((e-n)/2),f=a((e-n)/2),p=r((n-e)/2),x=a((n-e)/2);switch(s){case"XYX":i.set(o*h,c*u,c*f,o*l);break;case"YZY":i.set(c*f,o*h,c*u,o*l);break;case"ZXZ":i.set(c*u,c*f,o*h,o*l);break;case"XZX":i.set(o*h,c*x,c*p,o*l);break;case"YXY":i.set(c*p,o*h,c*x,o*l);break;case"ZYZ":i.set(c*x,c*p,o*h,o*l);break;default:Ie("MathUtils: .setQuaternionFromProperEuler() encountered an unknown order: "+s)}}function Ni(i,e){switch(e.constructor){case Float32Array:return i;case Uint32Array:return i/4294967295;case Uint16Array:return i/65535;case Uint8Array:return i/255;case Int32Array:return Math.max(i/2147483647,-1);case Int16Array:return Math.max(i/32767,-1);case Int8Array:return Math.max(i/127,-1);default:throw new Error("Invalid component type.")}}function Ct(i,e){switch(e.constructor){case Float32Array:return i;case Uint32Array:return Math.round(i*4294967295);case Uint16Array:return Math.round(i*65535);case Uint8Array:return Math.round(i*255);case Int32Array:return Math.round(i*2147483647);case Int16Array:return Math.round(i*32767);case Int8Array:return Math.round(i*127);default:throw new Error("Invalid component type.")}}var pn={DEG2RAD:as,RAD2DEG:ki,generateUUID:$i,clamp:He,euclideanModulo:Po,mapLinear:Dl,inverseLerp:Ul,lerp:os,damp:Nl,pingpong:Fl,smoothstep:Ol,smootherstep:Bl,randInt:zl,randFloat:Vl,randFloatSpread:kl,seededRandom:Gl,degToRad:Hl,radToDeg:Wl,isPowerOfTwo:Xl,ceilPowerOfTwo:ql,floorPowerOfTwo:Yl,setQuaternionFromProperEuler:Zl,normalize:Ct,denormalize:Ni},Ye=class i{constructor(e=0,t=0){i.prototype.isVector2=!0,this.x=e,this.y=t}get width(){return this.x}set width(e){this.x=e}get height(){return this.y}set height(e){this.y=e}set(e,t){return this.x=e,this.y=t,this}setScalar(e){return this.x=e,this.y=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y)}copy(e){return this.x=e.x,this.y=e.y,this}add(e){return this.x+=e.x,this.y+=e.y,this}addScalar(e){return this.x+=e,this.y+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this}subScalar(e){return this.x-=e,this.y-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this}multiply(e){return this.x*=e.x,this.y*=e.y,this}multiplyScalar(e){return this.x*=e,this.y*=e,this}divide(e){return this.x/=e.x,this.y/=e.y,this}divideScalar(e){return this.multiplyScalar(1/e)}applyMatrix3(e){let t=this.x,n=this.y,s=e.elements;return this.x=s[0]*t+s[3]*n+s[6],this.y=s[1]*t+s[4]*n+s[7],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this}clamp(e,t){return this.x=He(this.x,e.x,t.x),this.y=He(this.y,e.y,t.y),this}clampScalar(e,t){return this.x=He(this.x,e,t),this.y=He(this.y,e,t),this}clampLength(e,t){let n=this.length();return this.divideScalar(n||1).multiplyScalar(He(n,e,t))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this}negate(){return this.x=-this.x,this.y=-this.y,this}dot(e){return this.x*e.x+this.y*e.y}cross(e){return this.x*e.y-this.y*e.x}lengthSq(){return this.x*this.x+this.y*this.y}length(){return Math.sqrt(this.x*this.x+this.y*this.y)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)}normalize(){return this.divideScalar(this.length()||1)}angle(){return Math.atan2(-this.y,-this.x)+Math.PI}angleTo(e){let t=Math.sqrt(this.lengthSq()*e.lengthSq());if(t===0)return Math.PI/2;let n=this.dot(e)/t;return Math.acos(He(n,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){let t=this.x-e.x,n=this.y-e.y;return t*t+n*n}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this}lerpVectors(e,t,n){return this.x=e.x+(t.x-e.x)*n,this.y=e.y+(t.y-e.y)*n,this}equals(e){return e.x===this.x&&e.y===this.y}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this}rotateAround(e,t){let n=Math.cos(t),s=Math.sin(t),r=this.x-e.x,a=this.y-e.y;return this.x=r*n-a*s+e.x,this.y=r*s+a*n+e.y,this}random(){return this.x=Math.random(),this.y=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y}},wn=class{constructor(e=0,t=0,n=0,s=1){this.isQuaternion=!0,this._x=e,this._y=t,this._z=n,this._w=s}static slerpFlat(e,t,n,s,r,a,o){let c=n[s+0],l=n[s+1],h=n[s+2],u=n[s+3],f=r[a+0],p=r[a+1],x=r[a+2],_=r[a+3];if(o<=0){e[t+0]=c,e[t+1]=l,e[t+2]=h,e[t+3]=u;return}if(o>=1){e[t+0]=f,e[t+1]=p,e[t+2]=x,e[t+3]=_;return}if(u!==_||c!==f||l!==p||h!==x){let m=c*f+l*p+h*x+u*_;m<0&&(f=-f,p=-p,x=-x,_=-_,m=-m);let d=1-o;if(m<.9995){let w=Math.acos(m),T=Math.sin(w);d=Math.sin(d*w)/T,o=Math.sin(o*w)/T,c=c*d+f*o,l=l*d+p*o,h=h*d+x*o,u=u*d+_*o}else{c=c*d+f*o,l=l*d+p*o,h=h*d+x*o,u=u*d+_*o;let w=1/Math.sqrt(c*c+l*l+h*h+u*u);c*=w,l*=w,h*=w,u*=w}}e[t]=c,e[t+1]=l,e[t+2]=h,e[t+3]=u}static multiplyQuaternionsFlat(e,t,n,s,r,a){let o=n[s],c=n[s+1],l=n[s+2],h=n[s+3],u=r[a],f=r[a+1],p=r[a+2],x=r[a+3];return e[t]=o*x+h*u+c*p-l*f,e[t+1]=c*x+h*f+l*u-o*p,e[t+2]=l*x+h*p+o*f-c*u,e[t+3]=h*x-o*u-c*f-l*p,e}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get w(){return this._w}set w(e){this._w=e,this._onChangeCallback()}set(e,t,n,s){return this._x=e,this._y=t,this._z=n,this._w=s,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._w)}copy(e){return this._x=e.x,this._y=e.y,this._z=e.z,this._w=e.w,this._onChangeCallback(),this}setFromEuler(e,t=!0){let n=e._x,s=e._y,r=e._z,a=e._order,o=Math.cos,c=Math.sin,l=o(n/2),h=o(s/2),u=o(r/2),f=c(n/2),p=c(s/2),x=c(r/2);switch(a){case"XYZ":this._x=f*h*u+l*p*x,this._y=l*p*u-f*h*x,this._z=l*h*x+f*p*u,this._w=l*h*u-f*p*x;break;case"YXZ":this._x=f*h*u+l*p*x,this._y=l*p*u-f*h*x,this._z=l*h*x-f*p*u,this._w=l*h*u+f*p*x;break;case"ZXY":this._x=f*h*u-l*p*x,this._y=l*p*u+f*h*x,this._z=l*h*x+f*p*u,this._w=l*h*u-f*p*x;break;case"ZYX":this._x=f*h*u-l*p*x,this._y=l*p*u+f*h*x,this._z=l*h*x-f*p*u,this._w=l*h*u+f*p*x;break;case"YZX":this._x=f*h*u+l*p*x,this._y=l*p*u+f*h*x,this._z=l*h*x-f*p*u,this._w=l*h*u-f*p*x;break;case"XZY":this._x=f*h*u-l*p*x,this._y=l*p*u-f*h*x,this._z=l*h*x+f*p*u,this._w=l*h*u+f*p*x;break;default:Ie("Quaternion: .setFromEuler() encountered an unknown order: "+a)}return t===!0&&this._onChangeCallback(),this}setFromAxisAngle(e,t){let n=t/2,s=Math.sin(n);return this._x=e.x*s,this._y=e.y*s,this._z=e.z*s,this._w=Math.cos(n),this._onChangeCallback(),this}setFromRotationMatrix(e){let t=e.elements,n=t[0],s=t[4],r=t[8],a=t[1],o=t[5],c=t[9],l=t[2],h=t[6],u=t[10],f=n+o+u;if(f>0){let p=.5/Math.sqrt(f+1);this._w=.25/p,this._x=(h-c)*p,this._y=(r-l)*p,this._z=(a-s)*p}else if(n>o&&n>u){let p=2*Math.sqrt(1+n-o-u);this._w=(h-c)/p,this._x=.25*p,this._y=(s+a)/p,this._z=(r+l)/p}else if(o>u){let p=2*Math.sqrt(1+o-n-u);this._w=(r-l)/p,this._x=(s+a)/p,this._y=.25*p,this._z=(c+h)/p}else{let p=2*Math.sqrt(1+u-n-o);this._w=(a-s)/p,this._x=(r+l)/p,this._y=(c+h)/p,this._z=.25*p}return this._onChangeCallback(),this}setFromUnitVectors(e,t){let n=e.dot(t)+1;return n<1e-8?(n=0,Math.abs(e.x)>Math.abs(e.z)?(this._x=-e.y,this._y=e.x,this._z=0,this._w=n):(this._x=0,this._y=-e.z,this._z=e.y,this._w=n)):(this._x=e.y*t.z-e.z*t.y,this._y=e.z*t.x-e.x*t.z,this._z=e.x*t.y-e.y*t.x,this._w=n),this.normalize()}angleTo(e){return 2*Math.acos(Math.abs(He(this.dot(e),-1,1)))}rotateTowards(e,t){let n=this.angleTo(e);if(n===0)return this;let s=Math.min(1,t/n);return this.slerp(e,s),this}identity(){return this.set(0,0,0,1)}invert(){return this.conjugate()}conjugate(){return this._x*=-1,this._y*=-1,this._z*=-1,this._onChangeCallback(),this}dot(e){return this._x*e._x+this._y*e._y+this._z*e._z+this._w*e._w}lengthSq(){return this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w}length(){return Math.sqrt(this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w)}normalize(){let e=this.length();return e===0?(this._x=0,this._y=0,this._z=0,this._w=1):(e=1/e,this._x=this._x*e,this._y=this._y*e,this._z=this._z*e,this._w=this._w*e),this._onChangeCallback(),this}multiply(e){return this.multiplyQuaternions(this,e)}premultiply(e){return this.multiplyQuaternions(e,this)}multiplyQuaternions(e,t){let n=e._x,s=e._y,r=e._z,a=e._w,o=t._x,c=t._y,l=t._z,h=t._w;return this._x=n*h+a*o+s*l-r*c,this._y=s*h+a*c+r*o-n*l,this._z=r*h+a*l+n*c-s*o,this._w=a*h-n*o-s*c-r*l,this._onChangeCallback(),this}slerp(e,t){if(t<=0)return this;if(t>=1)return this.copy(e);let n=e._x,s=e._y,r=e._z,a=e._w,o=this.dot(e);o<0&&(n=-n,s=-s,r=-r,a=-a,o=-o);let c=1-t;if(o<.9995){let l=Math.acos(o),h=Math.sin(l);c=Math.sin(c*l)/h,t=Math.sin(t*l)/h,this._x=this._x*c+n*t,this._y=this._y*c+s*t,this._z=this._z*c+r*t,this._w=this._w*c+a*t,this._onChangeCallback()}else this._x=this._x*c+n*t,this._y=this._y*c+s*t,this._z=this._z*c+r*t,this._w=this._w*c+a*t,this.normalize();return this}slerpQuaternions(e,t,n){return this.copy(e).slerp(t,n)}random(){let e=2*Math.PI*Math.random(),t=2*Math.PI*Math.random(),n=Math.random(),s=Math.sqrt(1-n),r=Math.sqrt(n);return this.set(s*Math.sin(e),s*Math.cos(e),r*Math.sin(t),r*Math.cos(t))}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._w===this._w}fromArray(e,t=0){return this._x=e[t],this._y=e[t+1],this._z=e[t+2],this._w=e[t+3],this._onChangeCallback(),this}toArray(e=[],t=0){return e[t]=this._x,e[t+1]=this._y,e[t+2]=this._z,e[t+3]=this._w,e}fromBufferAttribute(e,t){return this._x=e.getX(t),this._y=e.getY(t),this._z=e.getZ(t),this._w=e.getW(t),this._onChangeCallback(),this}toJSON(){return this.toArray()}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._w}},F=class i{constructor(e=0,t=0,n=0){i.prototype.isVector3=!0,this.x=e,this.y=t,this.z=n}set(e,t,n){return n===void 0&&(n=this.z),this.x=e,this.y=t,this.z=n,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;case 2:this.z=t;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y,this.z)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this.z=e.z+t.z,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this.z+=e.z*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this.z=e.z-t.z,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this}multiplyVectors(e,t){return this.x=e.x*t.x,this.y=e.y*t.y,this.z=e.z*t.z,this}applyEuler(e){return this.applyQuaternion(g1.setFromEuler(e))}applyAxisAngle(e,t){return this.applyQuaternion(g1.setFromAxisAngle(e,t))}applyMatrix3(e){let t=this.x,n=this.y,s=this.z,r=e.elements;return this.x=r[0]*t+r[3]*n+r[6]*s,this.y=r[1]*t+r[4]*n+r[7]*s,this.z=r[2]*t+r[5]*n+r[8]*s,this}applyNormalMatrix(e){return this.applyMatrix3(e).normalize()}applyMatrix4(e){let t=this.x,n=this.y,s=this.z,r=e.elements,a=1/(r[3]*t+r[7]*n+r[11]*s+r[15]);return this.x=(r[0]*t+r[4]*n+r[8]*s+r[12])*a,this.y=(r[1]*t+r[5]*n+r[9]*s+r[13])*a,this.z=(r[2]*t+r[6]*n+r[10]*s+r[14])*a,this}applyQuaternion(e){let t=this.x,n=this.y,s=this.z,r=e.x,a=e.y,o=e.z,c=e.w,l=2*(a*s-o*n),h=2*(o*t-r*s),u=2*(r*n-a*t);return this.x=t+c*l+a*u-o*h,this.y=n+c*h+o*l-r*u,this.z=s+c*u+r*h-a*l,this}project(e){return this.applyMatrix4(e.matrixWorldInverse).applyMatrix4(e.projectionMatrix)}unproject(e){return this.applyMatrix4(e.projectionMatrixInverse).applyMatrix4(e.matrixWorld)}transformDirection(e){let t=this.x,n=this.y,s=this.z,r=e.elements;return this.x=r[0]*t+r[4]*n+r[8]*s,this.y=r[1]*t+r[5]*n+r[9]*s,this.z=r[2]*t+r[6]*n+r[10]*s,this.normalize()}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this}divideScalar(e){return this.multiplyScalar(1/e)}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this}clamp(e,t){return this.x=He(this.x,e.x,t.x),this.y=He(this.y,e.y,t.y),this.z=He(this.z,e.z,t.z),this}clampScalar(e,t){return this.x=He(this.x,e,t),this.y=He(this.y,e,t),this.z=He(this.z,e,t),this}clampLength(e,t){let n=this.length();return this.divideScalar(n||1).multiplyScalar(He(n,e,t))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this.z+=(e.z-this.z)*t,this}lerpVectors(e,t,n){return this.x=e.x+(t.x-e.x)*n,this.y=e.y+(t.y-e.y)*n,this.z=e.z+(t.z-e.z)*n,this}cross(e){return this.crossVectors(this,e)}crossVectors(e,t){let n=e.x,s=e.y,r=e.z,a=t.x,o=t.y,c=t.z;return this.x=s*c-r*o,this.y=r*a-n*c,this.z=n*o-s*a,this}projectOnVector(e){let t=e.lengthSq();if(t===0)return this.set(0,0,0);let n=e.dot(this)/t;return this.copy(e).multiplyScalar(n)}projectOnPlane(e){return za.copy(this).projectOnVector(e),this.sub(za)}reflect(e){return this.sub(za.copy(e).multiplyScalar(2*this.dot(e)))}angleTo(e){let t=Math.sqrt(this.lengthSq()*e.lengthSq());if(t===0)return Math.PI/2;let n=this.dot(e)/t;return Math.acos(He(n,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){let t=this.x-e.x,n=this.y-e.y,s=this.z-e.z;return t*t+n*n+s*s}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)+Math.abs(this.z-e.z)}setFromSpherical(e){return this.setFromSphericalCoords(e.radius,e.phi,e.theta)}setFromSphericalCoords(e,t,n){let s=Math.sin(t)*e;return this.x=s*Math.sin(n),this.y=Math.cos(t)*e,this.z=s*Math.cos(n),this}setFromCylindrical(e){return this.setFromCylindricalCoords(e.radius,e.theta,e.y)}setFromCylindricalCoords(e,t,n){return this.x=e*Math.sin(t),this.y=n,this.z=e*Math.cos(t),this}setFromMatrixPosition(e){let t=e.elements;return this.x=t[12],this.y=t[13],this.z=t[14],this}setFromMatrixScale(e){let t=this.setFromMatrixColumn(e,0).length(),n=this.setFromMatrixColumn(e,1).length(),s=this.setFromMatrixColumn(e,2).length();return this.x=t,this.y=n,this.z=s,this}setFromMatrixColumn(e,t){return this.fromArray(e.elements,t*4)}setFromMatrix3Column(e,t){return this.fromArray(e.elements,t*3)}setFromEuler(e){return this.x=e._x,this.y=e._y,this.z=e._z,this}setFromColor(e){return this.x=e.r,this.y=e.g,this.z=e.b,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this.z=e[t+2],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e[t+2]=this.z,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this.z=e.getZ(t),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this}randomDirection(){let e=Math.random()*Math.PI*2,t=Math.random()*2-1,n=Math.sqrt(1-t*t);return this.x=n*Math.cos(e),this.y=t,this.z=n*Math.sin(e),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z}},za=new F,g1=new wn,Ue=class i{constructor(e,t,n,s,r,a,o,c,l){i.prototype.isMatrix3=!0,this.elements=[1,0,0,0,1,0,0,0,1],e!==void 0&&this.set(e,t,n,s,r,a,o,c,l)}set(e,t,n,s,r,a,o,c,l){let h=this.elements;return h[0]=e,h[1]=s,h[2]=o,h[3]=t,h[4]=r,h[5]=c,h[6]=n,h[7]=a,h[8]=l,this}identity(){return this.set(1,0,0,0,1,0,0,0,1),this}copy(e){let t=this.elements,n=e.elements;return t[0]=n[0],t[1]=n[1],t[2]=n[2],t[3]=n[3],t[4]=n[4],t[5]=n[5],t[6]=n[6],t[7]=n[7],t[8]=n[8],this}extractBasis(e,t,n){return e.setFromMatrix3Column(this,0),t.setFromMatrix3Column(this,1),n.setFromMatrix3Column(this,2),this}setFromMatrix4(e){let t=e.elements;return this.set(t[0],t[4],t[8],t[1],t[5],t[9],t[2],t[6],t[10]),this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,t){let n=e.elements,s=t.elements,r=this.elements,a=n[0],o=n[3],c=n[6],l=n[1],h=n[4],u=n[7],f=n[2],p=n[5],x=n[8],_=s[0],m=s[3],d=s[6],w=s[1],T=s[4],A=s[7],R=s[2],S=s[5],I=s[8];return r[0]=a*_+o*w+c*R,r[3]=a*m+o*T+c*S,r[6]=a*d+o*A+c*I,r[1]=l*_+h*w+u*R,r[4]=l*m+h*T+u*S,r[7]=l*d+h*A+u*I,r[2]=f*_+p*w+x*R,r[5]=f*m+p*T+x*S,r[8]=f*d+p*A+x*I,this}multiplyScalar(e){let t=this.elements;return t[0]*=e,t[3]*=e,t[6]*=e,t[1]*=e,t[4]*=e,t[7]*=e,t[2]*=e,t[5]*=e,t[8]*=e,this}determinant(){let e=this.elements,t=e[0],n=e[1],s=e[2],r=e[3],a=e[4],o=e[5],c=e[6],l=e[7],h=e[8];return t*a*h-t*o*l-n*r*h+n*o*c+s*r*l-s*a*c}invert(){let e=this.elements,t=e[0],n=e[1],s=e[2],r=e[3],a=e[4],o=e[5],c=e[6],l=e[7],h=e[8],u=h*a-o*l,f=o*c-h*r,p=l*r-a*c,x=t*u+n*f+s*p;if(x===0)return this.set(0,0,0,0,0,0,0,0,0);let _=1/x;return e[0]=u*_,e[1]=(s*l-h*n)*_,e[2]=(o*n-s*a)*_,e[3]=f*_,e[4]=(h*t-s*c)*_,e[5]=(s*r-o*t)*_,e[6]=p*_,e[7]=(n*c-l*t)*_,e[8]=(a*t-n*r)*_,this}transpose(){let e,t=this.elements;return e=t[1],t[1]=t[3],t[3]=e,e=t[2],t[2]=t[6],t[6]=e,e=t[5],t[5]=t[7],t[7]=e,this}getNormalMatrix(e){return this.setFromMatrix4(e).invert().transpose()}transposeIntoArray(e){let t=this.elements;return e[0]=t[0],e[1]=t[3],e[2]=t[6],e[3]=t[1],e[4]=t[4],e[5]=t[7],e[6]=t[2],e[7]=t[5],e[8]=t[8],this}setUvTransform(e,t,n,s,r,a,o){let c=Math.cos(r),l=Math.sin(r);return this.set(n*c,n*l,-n*(c*a+l*o)+a+e,-s*l,s*c,-s*(-l*a+c*o)+o+t,0,0,1),this}scale(e,t){return this.premultiply(Va.makeScale(e,t)),this}rotate(e){return this.premultiply(Va.makeRotation(-e)),this}translate(e,t){return this.premultiply(Va.makeTranslation(e,t)),this}makeTranslation(e,t){return e.isVector2?this.set(1,0,e.x,0,1,e.y,0,0,1):this.set(1,0,e,0,1,t,0,0,1),this}makeRotation(e){let t=Math.cos(e),n=Math.sin(e);return this.set(t,-n,0,n,t,0,0,0,1),this}makeScale(e,t){return this.set(e,0,0,0,t,0,0,0,1),this}equals(e){let t=this.elements,n=e.elements;for(let s=0;s<9;s++)if(t[s]!==n[s])return!1;return!0}fromArray(e,t=0){for(let n=0;n<9;n++)this.elements[n]=e[n+t];return this}toArray(e=[],t=0){let n=this.elements;return e[t]=n[0],e[t+1]=n[1],e[t+2]=n[2],e[t+3]=n[3],e[t+4]=n[4],e[t+5]=n[5],e[t+6]=n[6],e[t+7]=n[7],e[t+8]=n[8],e}clone(){return new this.constructor().fromArray(this.elements)}},Va=new Ue,_1=new Ue().set(.4123908,.3575843,.1804808,.212639,.7151687,.0721923,.0193308,.1191948,.9505322),v1=new Ue().set(3.2409699,-1.5373832,-.4986108,-.9692436,1.8759675,.0415551,.0556301,-.203977,1.0569715);function Jl(){let i={enabled:!0,workingColorSpace:ri,spaces:{},convert:function(s,r,a){return this.enabled===!1||r===a||!r||!a||(this.spaces[r].transfer===Je&&(s.r=Mn(s.r),s.g=Mn(s.g),s.b=Mn(s.b)),this.spaces[r].primaries!==this.spaces[a].primaries&&(s.applyMatrix3(this.spaces[r].toXYZ),s.applyMatrix3(this.spaces[a].fromXYZ)),this.spaces[a].transfer===Je&&(s.r=Fi(s.r),s.g=Fi(s.g),s.b=Fi(s.b))),s},workingToColorSpace:function(s,r){return this.convert(s,this.workingColorSpace,r)},colorSpaceToWorking:function(s,r){return this.convert(s,r,this.workingColorSpace)},getPrimaries:function(s){return this.spaces[s].primaries},getTransfer:function(s){return s===Cn?ls:this.spaces[s].transfer},getToneMappingMode:function(s){return this.spaces[s].outputColorSpaceConfig.toneMappingMode||"standard"},getLuminanceCoefficients:function(s,r=this.workingColorSpace){return s.fromArray(this.spaces[r].luminanceCoefficients)},define:function(s){Object.assign(this.spaces,s)},_getMatrix:function(s,r,a){return s.copy(this.spaces[r].toXYZ).multiply(this.spaces[a].fromXYZ)},_getDrawingBufferColorSpace:function(s){return this.spaces[s].outputColorSpaceConfig.drawingBufferColorSpace},_getUnpackColorSpace:function(s=this.workingColorSpace){return this.spaces[s].workingColorSpaceConfig.unpackColorSpace},fromWorkingColorSpace:function(s,r){return Vi("ColorManagement: .fromWorkingColorSpace() has been renamed to .workingToColorSpace()."),i.workingToColorSpace(s,r)},toWorkingColorSpace:function(s,r){return Vi("ColorManagement: .toWorkingColorSpace() has been renamed to .colorSpaceToWorking()."),i.colorSpaceToWorking(s,r)}},e=[.64,.33,.3,.6,.15,.06],t=[.2126,.7152,.0722],n=[.3127,.329];return i.define({[ri]:{primaries:e,whitePoint:n,transfer:ls,toXYZ:_1,fromXYZ:v1,luminanceCoefficients:t,workingColorSpaceConfig:{unpackColorSpace:Rt},outputColorSpaceConfig:{drawingBufferColorSpace:Rt}},[Rt]:{primaries:e,whitePoint:n,transfer:Je,toXYZ:_1,fromXYZ:v1,luminanceCoefficients:t,outputColorSpaceConfig:{drawingBufferColorSpace:Rt}}}),i}var Xe=Jl();function Mn(i){return i<.04045?i*.0773993808:Math.pow(i*.9478672986+.0521327014,2.4)}function Fi(i){return i<.0031308?i*12.92:1.055*Math.pow(i,.41666)-.055}var Mi,ur=class{static getDataURL(e,t="image/png"){if(/^data:/i.test(e.src)||typeof HTMLCanvasElement>"u")return e.src;let n;if(e instanceof HTMLCanvasElement)n=e;else{Mi===void 0&&(Mi=Bi("canvas")),Mi.width=e.width,Mi.height=e.height;let s=Mi.getContext("2d");e instanceof ImageData?s.putImageData(e,0,0):s.drawImage(e,0,0,e.width,e.height),n=Mi}return n.toDataURL(t)}static sRGBToLinear(e){if(typeof HTMLImageElement<"u"&&e instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&e instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&e instanceof ImageBitmap){let t=Bi("canvas");t.width=e.width,t.height=e.height;let n=t.getContext("2d");n.drawImage(e,0,0,e.width,e.height);let s=n.getImageData(0,0,e.width,e.height),r=s.data;for(let a=0;a<r.length;a++)r[a]=Mn(r[a]/255)*255;return n.putImageData(s,0,0),t}else if(e.data){let t=e.data.slice(0);for(let n=0;n<t.length;n++)t instanceof Uint8Array||t instanceof Uint8ClampedArray?t[n]=Math.floor(Mn(t[n]/255)*255):t[n]=Mn(t[n]);return{data:t,width:e.width,height:e.height}}else return Ie("ImageUtils.sRGBToLinear(): Unsupported image type. No color space conversion applied."),e}},$l=0,Gi=class{constructor(e=null){this.isSource=!0,Object.defineProperty(this,"id",{value:$l++}),this.uuid=$i(),this.data=e,this.dataReady=!0,this.version=0}getSize(e){let t=this.data;return typeof HTMLVideoElement<"u"&&t instanceof HTMLVideoElement?e.set(t.videoWidth,t.videoHeight,0):t instanceof VideoFrame?e.set(t.displayHeight,t.displayWidth,0):t!==null?e.set(t.width,t.height,t.depth||0):e.set(0,0,0),e}set needsUpdate(e){e===!0&&this.version++}toJSON(e){let t=e===void 0||typeof e=="string";if(!t&&e.images[this.uuid]!==void 0)return e.images[this.uuid];let n={uuid:this.uuid,url:""},s=this.data;if(s!==null){let r;if(Array.isArray(s)){r=[];for(let a=0,o=s.length;a<o;a++)s[a].isDataTexture?r.push(ka(s[a].image)):r.push(ka(s[a]))}else r=ka(s);n.url=r}return t||(e.images[this.uuid]=n),n}};function ka(i){return typeof HTMLImageElement<"u"&&i instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&i instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&i instanceof ImageBitmap?ur.getDataURL(i):i.data?{data:Array.from(i.data),width:i.width,height:i.height,type:i.data.constructor.name}:(Ie("Texture: Unable to serialize Texture."),{})}var Kl=0,Ga=new F,Pt=class i extends Tn{constructor(e=i.DEFAULT_IMAGE,t=i.DEFAULT_MAPPING,n=rn,s=rn,r=It,a=dn,o=Tt,c=fn,l=i.DEFAULT_ANISOTROPY,h=Cn){super(),this.isTexture=!0,Object.defineProperty(this,"id",{value:Kl++}),this.uuid=$i(),this.name="",this.source=new Gi(e),this.mipmaps=[],this.mapping=t,this.channel=0,this.wrapS=n,this.wrapT=s,this.magFilter=r,this.minFilter=a,this.anisotropy=l,this.format=o,this.internalFormat=null,this.type=c,this.offset=new Ye(0,0),this.repeat=new Ye(1,1),this.center=new Ye(0,0),this.rotation=0,this.matrixAutoUpdate=!0,this.matrix=new Ue,this.generateMipmaps=!0,this.premultiplyAlpha=!1,this.flipY=!0,this.unpackAlignment=4,this.colorSpace=h,this.userData={},this.updateRanges=[],this.version=0,this.onUpdate=null,this.renderTarget=null,this.isRenderTargetTexture=!1,this.isArrayTexture=!!(e&&e.depth&&e.depth>1),this.pmremVersion=0}get width(){return this.source.getSize(Ga).x}get height(){return this.source.getSize(Ga).y}get depth(){return this.source.getSize(Ga).z}get image(){return this.source.data}set image(e=null){this.source.data=e}updateMatrix(){this.matrix.setUvTransform(this.offset.x,this.offset.y,this.repeat.x,this.repeat.y,this.rotation,this.center.x,this.center.y)}addUpdateRange(e,t){this.updateRanges.push({start:e,count:t})}clearUpdateRanges(){this.updateRanges.length=0}clone(){return new this.constructor().copy(this)}copy(e){return this.name=e.name,this.source=e.source,this.mipmaps=e.mipmaps.slice(0),this.mapping=e.mapping,this.channel=e.channel,this.wrapS=e.wrapS,this.wrapT=e.wrapT,this.magFilter=e.magFilter,this.minFilter=e.minFilter,this.anisotropy=e.anisotropy,this.format=e.format,this.internalFormat=e.internalFormat,this.type=e.type,this.offset.copy(e.offset),this.repeat.copy(e.repeat),this.center.copy(e.center),this.rotation=e.rotation,this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrix.copy(e.matrix),this.generateMipmaps=e.generateMipmaps,this.premultiplyAlpha=e.premultiplyAlpha,this.flipY=e.flipY,this.unpackAlignment=e.unpackAlignment,this.colorSpace=e.colorSpace,this.renderTarget=e.renderTarget,this.isRenderTargetTexture=e.isRenderTargetTexture,this.isArrayTexture=e.isArrayTexture,this.userData=JSON.parse(JSON.stringify(e.userData)),this.needsUpdate=!0,this}setValues(e){for(let t in e){let n=e[t];if(n===void 0){Ie(`Texture.setValues(): parameter '${t}' has value of undefined.`);continue}let s=this[t];if(s===void 0){Ie(`Texture.setValues(): property '${t}' does not exist.`);continue}s&&n&&s.isVector2&&n.isVector2||s&&n&&s.isVector3&&n.isVector3||s&&n&&s.isMatrix3&&n.isMatrix3?s.copy(n):this[t]=n}}toJSON(e){let t=e===void 0||typeof e=="string";if(!t&&e.textures[this.uuid]!==void 0)return e.textures[this.uuid];let n={metadata:{version:4.7,type:"Texture",generator:"Texture.toJSON"},uuid:this.uuid,name:this.name,image:this.source.toJSON(e).uuid,mapping:this.mapping,channel:this.channel,repeat:[this.repeat.x,this.repeat.y],offset:[this.offset.x,this.offset.y],center:[this.center.x,this.center.y],rotation:this.rotation,wrap:[this.wrapS,this.wrapT],format:this.format,internalFormat:this.internalFormat,type:this.type,colorSpace:this.colorSpace,minFilter:this.minFilter,magFilter:this.magFilter,anisotropy:this.anisotropy,flipY:this.flipY,generateMipmaps:this.generateMipmaps,premultiplyAlpha:this.premultiplyAlpha,unpackAlignment:this.unpackAlignment};return Object.keys(this.userData).length>0&&(n.userData=this.userData),t||(e.textures[this.uuid]=n),n}dispose(){this.dispatchEvent({type:"dispose"})}transformUv(e){if(this.mapping!==vo)return e;if(e.applyMatrix3(this.matrix),e.x<0||e.x>1)switch(this.wrapS){case cr:e.x=e.x-Math.floor(e.x);break;case rn:e.x=e.x<0?0:1;break;case lr:Math.abs(Math.floor(e.x)%2)===1?e.x=Math.ceil(e.x)-e.x:e.x=e.x-Math.floor(e.x);break}if(e.y<0||e.y>1)switch(this.wrapT){case cr:e.y=e.y-Math.floor(e.y);break;case rn:e.y=e.y<0?0:1;break;case lr:Math.abs(Math.floor(e.y)%2)===1?e.y=Math.ceil(e.y)-e.y:e.y=e.y-Math.floor(e.y);break}return this.flipY&&(e.y=1-e.y),e}set needsUpdate(e){e===!0&&(this.version++,this.source.needsUpdate=!0)}set needsPMREMUpdate(e){e===!0&&this.pmremVersion++}};Pt.DEFAULT_IMAGE=null;Pt.DEFAULT_MAPPING=vo;Pt.DEFAULT_ANISOTROPY=1;var it=class i{constructor(e=0,t=0,n=0,s=1){i.prototype.isVector4=!0,this.x=e,this.y=t,this.z=n,this.w=s}get width(){return this.z}set width(e){this.z=e}get height(){return this.w}set height(e){this.w=e}set(e,t,n,s){return this.x=e,this.y=t,this.z=n,this.w=s,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this.w=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setW(e){return this.w=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;case 2:this.z=t;break;case 3:this.w=t;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;case 3:return this.w;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y,this.z,this.w)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this.w=e.w!==void 0?e.w:1,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this.w+=e.w,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this.w+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this.z=e.z+t.z,this.w=e.w+t.w,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this.z+=e.z*t,this.w+=e.w*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this.w-=e.w,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this.w-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this.z=e.z-t.z,this.w=e.w-t.w,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this.w*=e.w,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this.w*=e,this}applyMatrix4(e){let t=this.x,n=this.y,s=this.z,r=this.w,a=e.elements;return this.x=a[0]*t+a[4]*n+a[8]*s+a[12]*r,this.y=a[1]*t+a[5]*n+a[9]*s+a[13]*r,this.z=a[2]*t+a[6]*n+a[10]*s+a[14]*r,this.w=a[3]*t+a[7]*n+a[11]*s+a[15]*r,this}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this.w/=e.w,this}divideScalar(e){return this.multiplyScalar(1/e)}setAxisAngleFromQuaternion(e){this.w=2*Math.acos(e.w);let t=Math.sqrt(1-e.w*e.w);return t<1e-4?(this.x=1,this.y=0,this.z=0):(this.x=e.x/t,this.y=e.y/t,this.z=e.z/t),this}setAxisAngleFromRotationMatrix(e){let t,n,s,r,c=e.elements,l=c[0],h=c[4],u=c[8],f=c[1],p=c[5],x=c[9],_=c[2],m=c[6],d=c[10];if(Math.abs(h-f)<.01&&Math.abs(u-_)<.01&&Math.abs(x-m)<.01){if(Math.abs(h+f)<.1&&Math.abs(u+_)<.1&&Math.abs(x+m)<.1&&Math.abs(l+p+d-3)<.1)return this.set(1,0,0,0),this;t=Math.PI;let T=(l+1)/2,A=(p+1)/2,R=(d+1)/2,S=(h+f)/4,I=(u+_)/4,B=(x+m)/4;return T>A&&T>R?T<.01?(n=0,s=.707106781,r=.707106781):(n=Math.sqrt(T),s=S/n,r=I/n):A>R?A<.01?(n=.707106781,s=0,r=.707106781):(s=Math.sqrt(A),n=S/s,r=B/s):R<.01?(n=.707106781,s=.707106781,r=0):(r=Math.sqrt(R),n=I/r,s=B/r),this.set(n,s,r,t),this}let w=Math.sqrt((m-x)*(m-x)+(u-_)*(u-_)+(f-h)*(f-h));return Math.abs(w)<.001&&(w=1),this.x=(m-x)/w,this.y=(u-_)/w,this.z=(f-h)/w,this.w=Math.acos((l+p+d-1)/2),this}setFromMatrixPosition(e){let t=e.elements;return this.x=t[12],this.y=t[13],this.z=t[14],this.w=t[15],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this.w=Math.min(this.w,e.w),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this.w=Math.max(this.w,e.w),this}clamp(e,t){return this.x=He(this.x,e.x,t.x),this.y=He(this.y,e.y,t.y),this.z=He(this.z,e.z,t.z),this.w=He(this.w,e.w,t.w),this}clampScalar(e,t){return this.x=He(this.x,e,t),this.y=He(this.y,e,t),this.z=He(this.z,e,t),this.w=He(this.w,e,t),this}clampLength(e,t){let n=this.length();return this.divideScalar(n||1).multiplyScalar(He(n,e,t))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this.w=Math.floor(this.w),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this.w=Math.ceil(this.w),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this.w=Math.round(this.w),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this.w=Math.trunc(this.w),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this.w=-this.w,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z+this.w*e.w}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)+Math.abs(this.w)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this.z+=(e.z-this.z)*t,this.w+=(e.w-this.w)*t,this}lerpVectors(e,t,n){return this.x=e.x+(t.x-e.x)*n,this.y=e.y+(t.y-e.y)*n,this.z=e.z+(t.z-e.z)*n,this.w=e.w+(t.w-e.w)*n,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z&&e.w===this.w}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this.z=e[t+2],this.w=e[t+3],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e[t+2]=this.z,e[t+3]=this.w,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this.z=e.getZ(t),this.w=e.getW(t),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this.w=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z,yield this.w}},dr=class extends Tn{constructor(e=1,t=1,n={}){super(),n=Object.assign({generateMipmaps:!1,internalFormat:null,minFilter:It,depthBuffer:!0,stencilBuffer:!1,resolveDepthBuffer:!0,resolveStencilBuffer:!0,depthTexture:null,samples:0,count:1,depth:1,multiview:!1},n),this.isRenderTarget=!0,this.width=e,this.height=t,this.depth=n.depth,this.scissor=new it(0,0,e,t),this.scissorTest=!1,this.viewport=new it(0,0,e,t);let s={width:e,height:t,depth:n.depth},r=new Pt(s);this.textures=[];let a=n.count;for(let o=0;o<a;o++)this.textures[o]=r.clone(),this.textures[o].isRenderTargetTexture=!0,this.textures[o].renderTarget=this;this._setTextureOptions(n),this.depthBuffer=n.depthBuffer,this.stencilBuffer=n.stencilBuffer,this.resolveDepthBuffer=n.resolveDepthBuffer,this.resolveStencilBuffer=n.resolveStencilBuffer,this._depthTexture=null,this.depthTexture=n.depthTexture,this.samples=n.samples,this.multiview=n.multiview}_setTextureOptions(e={}){let t={minFilter:It,generateMipmaps:!1,flipY:!1,internalFormat:null};e.mapping!==void 0&&(t.mapping=e.mapping),e.wrapS!==void 0&&(t.wrapS=e.wrapS),e.wrapT!==void 0&&(t.wrapT=e.wrapT),e.wrapR!==void 0&&(t.wrapR=e.wrapR),e.magFilter!==void 0&&(t.magFilter=e.magFilter),e.minFilter!==void 0&&(t.minFilter=e.minFilter),e.format!==void 0&&(t.format=e.format),e.type!==void 0&&(t.type=e.type),e.anisotropy!==void 0&&(t.anisotropy=e.anisotropy),e.colorSpace!==void 0&&(t.colorSpace=e.colorSpace),e.flipY!==void 0&&(t.flipY=e.flipY),e.generateMipmaps!==void 0&&(t.generateMipmaps=e.generateMipmaps),e.internalFormat!==void 0&&(t.internalFormat=e.internalFormat);for(let n=0;n<this.textures.length;n++)this.textures[n].setValues(t)}get texture(){return this.textures[0]}set texture(e){this.textures[0]=e}set depthTexture(e){this._depthTexture!==null&&(this._depthTexture.renderTarget=null),e!==null&&(e.renderTarget=this),this._depthTexture=e}get depthTexture(){return this._depthTexture}setSize(e,t,n=1){if(this.width!==e||this.height!==t||this.depth!==n){this.width=e,this.height=t,this.depth=n;for(let s=0,r=this.textures.length;s<r;s++)this.textures[s].image.width=e,this.textures[s].image.height=t,this.textures[s].image.depth=n,this.textures[s].isData3DTexture!==!0&&(this.textures[s].isArrayTexture=this.textures[s].image.depth>1);this.dispose()}this.viewport.set(0,0,e,t),this.scissor.set(0,0,e,t)}clone(){return new this.constructor().copy(this)}copy(e){this.width=e.width,this.height=e.height,this.depth=e.depth,this.scissor.copy(e.scissor),this.scissorTest=e.scissorTest,this.viewport.copy(e.viewport),this.textures.length=0;for(let t=0,n=e.textures.length;t<n;t++){this.textures[t]=e.textures[t].clone(),this.textures[t].isRenderTargetTexture=!0,this.textures[t].renderTarget=this;let s=Object.assign({},e.textures[t].image);this.textures[t].source=new Gi(s)}return this.depthBuffer=e.depthBuffer,this.stencilBuffer=e.stencilBuffer,this.resolveDepthBuffer=e.resolveDepthBuffer,this.resolveStencilBuffer=e.resolveStencilBuffer,e.depthTexture!==null&&(this.depthTexture=e.depthTexture.clone()),this.samples=e.samples,this}dispose(){this.dispatchEvent({type:"dispose"})}},on=class extends dr{constructor(e=1,t=1,n={}){super(e,t,n),this.isWebGLRenderTarget=!0}},us=class extends Pt{constructor(e=null,t=1,n=1,s=1){super(null),this.isDataArrayTexture=!0,this.image={data:e,width:t,height:n,depth:s},this.magFilter=Ft,this.minFilter=Ft,this.wrapR=rn,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1,this.layerUpdates=new Set}addLayerUpdate(e){this.layerUpdates.add(e)}clearLayerUpdates(){this.layerUpdates.clear()}};var fr=class extends Pt{constructor(e=null,t=1,n=1,s=1){super(null),this.isData3DTexture=!0,this.image={data:e,width:t,height:n,depth:s},this.magFilter=Ft,this.minFilter=Ft,this.wrapR=rn,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}};var Hn=class{constructor(e=new F(1/0,1/0,1/0),t=new F(-1/0,-1/0,-1/0)){this.isBox3=!0,this.min=e,this.max=t}set(e,t){return this.min.copy(e),this.max.copy(t),this}setFromArray(e){this.makeEmpty();for(let t=0,n=e.length;t<n;t+=3)this.expandByPoint(Kt.fromArray(e,t));return this}setFromBufferAttribute(e){this.makeEmpty();for(let t=0,n=e.count;t<n;t++)this.expandByPoint(Kt.fromBufferAttribute(e,t));return this}setFromPoints(e){this.makeEmpty();for(let t=0,n=e.length;t<n;t++)this.expandByPoint(e[t]);return this}setFromCenterAndSize(e,t){let n=Kt.copy(t).multiplyScalar(.5);return this.min.copy(e).sub(n),this.max.copy(e).add(n),this}setFromObject(e,t=!1){return this.makeEmpty(),this.expandByObject(e,t)}clone(){return new this.constructor().copy(this)}copy(e){return this.min.copy(e.min),this.max.copy(e.max),this}makeEmpty(){return this.min.x=this.min.y=this.min.z=1/0,this.max.x=this.max.y=this.max.z=-1/0,this}isEmpty(){return this.max.x<this.min.x||this.max.y<this.min.y||this.max.z<this.min.z}getCenter(e){return this.isEmpty()?e.set(0,0,0):e.addVectors(this.min,this.max).multiplyScalar(.5)}getSize(e){return this.isEmpty()?e.set(0,0,0):e.subVectors(this.max,this.min)}expandByPoint(e){return this.min.min(e),this.max.max(e),this}expandByVector(e){return this.min.sub(e),this.max.add(e),this}expandByScalar(e){return this.min.addScalar(-e),this.max.addScalar(e),this}expandByObject(e,t=!1){e.updateWorldMatrix(!1,!1);let n=e.geometry;if(n!==void 0){let r=n.getAttribute("position");if(t===!0&&r!==void 0&&e.isInstancedMesh!==!0)for(let a=0,o=r.count;a<o;a++)e.isMesh===!0?e.getVertexPosition(a,Kt):Kt.fromBufferAttribute(r,a),Kt.applyMatrix4(e.matrixWorld),this.expandByPoint(Kt);else e.boundingBox!==void 0?(e.boundingBox===null&&e.computeBoundingBox(),Vs.copy(e.boundingBox)):(n.boundingBox===null&&n.computeBoundingBox(),Vs.copy(n.boundingBox)),Vs.applyMatrix4(e.matrixWorld),this.union(Vs)}let s=e.children;for(let r=0,a=s.length;r<a;r++)this.expandByObject(s[r],t);return this}containsPoint(e){return e.x>=this.min.x&&e.x<=this.max.x&&e.y>=this.min.y&&e.y<=this.max.y&&e.z>=this.min.z&&e.z<=this.max.z}containsBox(e){return this.min.x<=e.min.x&&e.max.x<=this.max.x&&this.min.y<=e.min.y&&e.max.y<=this.max.y&&this.min.z<=e.min.z&&e.max.z<=this.max.z}getParameter(e,t){return t.set((e.x-this.min.x)/(this.max.x-this.min.x),(e.y-this.min.y)/(this.max.y-this.min.y),(e.z-this.min.z)/(this.max.z-this.min.z))}intersectsBox(e){return e.max.x>=this.min.x&&e.min.x<=this.max.x&&e.max.y>=this.min.y&&e.min.y<=this.max.y&&e.max.z>=this.min.z&&e.min.z<=this.max.z}intersectsSphere(e){return this.clampPoint(e.center,Kt),Kt.distanceToSquared(e.center)<=e.radius*e.radius}intersectsPlane(e){let t,n;return e.normal.x>0?(t=e.normal.x*this.min.x,n=e.normal.x*this.max.x):(t=e.normal.x*this.max.x,n=e.normal.x*this.min.x),e.normal.y>0?(t+=e.normal.y*this.min.y,n+=e.normal.y*this.max.y):(t+=e.normal.y*this.max.y,n+=e.normal.y*this.min.y),e.normal.z>0?(t+=e.normal.z*this.min.z,n+=e.normal.z*this.max.z):(t+=e.normal.z*this.max.z,n+=e.normal.z*this.min.z),t<=-e.constant&&n>=-e.constant}intersectsTriangle(e){if(this.isEmpty())return!1;this.getCenter(ns),ks.subVectors(this.max,ns),Si.subVectors(e.a,ns),Ti.subVectors(e.b,ns),wi.subVectors(e.c,ns),Nn.subVectors(Ti,Si),Fn.subVectors(wi,Ti),Kn.subVectors(Si,wi);let t=[0,-Nn.z,Nn.y,0,-Fn.z,Fn.y,0,-Kn.z,Kn.y,Nn.z,0,-Nn.x,Fn.z,0,-Fn.x,Kn.z,0,-Kn.x,-Nn.y,Nn.x,0,-Fn.y,Fn.x,0,-Kn.y,Kn.x,0];return!Ha(t,Si,Ti,wi,ks)||(t=[1,0,0,0,1,0,0,0,1],!Ha(t,Si,Ti,wi,ks))?!1:(Gs.crossVectors(Nn,Fn),t=[Gs.x,Gs.y,Gs.z],Ha(t,Si,Ti,wi,ks))}clampPoint(e,t){return t.copy(e).clamp(this.min,this.max)}distanceToPoint(e){return this.clampPoint(e,Kt).distanceTo(e)}getBoundingSphere(e){return this.isEmpty()?e.makeEmpty():(this.getCenter(e.center),e.radius=this.getSize(Kt).length()*.5),e}intersect(e){return this.min.max(e.min),this.max.min(e.max),this.isEmpty()&&this.makeEmpty(),this}union(e){return this.min.min(e.min),this.max.max(e.max),this}applyMatrix4(e){return this.isEmpty()?this:(gn[0].set(this.min.x,this.min.y,this.min.z).applyMatrix4(e),gn[1].set(this.min.x,this.min.y,this.max.z).applyMatrix4(e),gn[2].set(this.min.x,this.max.y,this.min.z).applyMatrix4(e),gn[3].set(this.min.x,this.max.y,this.max.z).applyMatrix4(e),gn[4].set(this.max.x,this.min.y,this.min.z).applyMatrix4(e),gn[5].set(this.max.x,this.min.y,this.max.z).applyMatrix4(e),gn[6].set(this.max.x,this.max.y,this.min.z).applyMatrix4(e),gn[7].set(this.max.x,this.max.y,this.max.z).applyMatrix4(e),this.setFromPoints(gn),this)}translate(e){return this.min.add(e),this.max.add(e),this}equals(e){return e.min.equals(this.min)&&e.max.equals(this.max)}toJSON(){return{min:this.min.toArray(),max:this.max.toArray()}}fromJSON(e){return this.min.fromArray(e.min),this.max.fromArray(e.max),this}},gn=[new F,new F,new F,new F,new F,new F,new F,new F],Kt=new F,Vs=new Hn,Si=new F,Ti=new F,wi=new F,Nn=new F,Fn=new F,Kn=new F,ns=new F,ks=new F,Gs=new F,Qn=new F;function Ha(i,e,t,n,s){for(let r=0,a=i.length-3;r<=a;r+=3){Qn.fromArray(i,r);let o=s.x*Math.abs(Qn.x)+s.y*Math.abs(Qn.y)+s.z*Math.abs(Qn.z),c=e.dot(Qn),l=t.dot(Qn),h=n.dot(Qn);if(Math.max(-Math.max(c,l,h),Math.min(c,l,h))>o)return!1}return!0}var Ql=new Hn,is=new F,Wa=new F,cn=class{constructor(e=new F,t=-1){this.isSphere=!0,this.center=e,this.radius=t}set(e,t){return this.center.copy(e),this.radius=t,this}setFromPoints(e,t){let n=this.center;t!==void 0?n.copy(t):Ql.setFromPoints(e).getCenter(n);let s=0;for(let r=0,a=e.length;r<a;r++)s=Math.max(s,n.distanceToSquared(e[r]));return this.radius=Math.sqrt(s),this}copy(e){return this.center.copy(e.center),this.radius=e.radius,this}isEmpty(){return this.radius<0}makeEmpty(){return this.center.set(0,0,0),this.radius=-1,this}containsPoint(e){return e.distanceToSquared(this.center)<=this.radius*this.radius}distanceToPoint(e){return e.distanceTo(this.center)-this.radius}intersectsSphere(e){let t=this.radius+e.radius;return e.center.distanceToSquared(this.center)<=t*t}intersectsBox(e){return e.intersectsSphere(this)}intersectsPlane(e){return Math.abs(e.distanceToPoint(this.center))<=this.radius}clampPoint(e,t){let n=this.center.distanceToSquared(e);return t.copy(e),n>this.radius*this.radius&&(t.sub(this.center).normalize(),t.multiplyScalar(this.radius).add(this.center)),t}getBoundingBox(e){return this.isEmpty()?(e.makeEmpty(),e):(e.set(this.center,this.center),e.expandByScalar(this.radius),e)}applyMatrix4(e){return this.center.applyMatrix4(e),this.radius=this.radius*e.getMaxScaleOnAxis(),this}translate(e){return this.center.add(e),this}expandByPoint(e){if(this.isEmpty())return this.center.copy(e),this.radius=0,this;is.subVectors(e,this.center);let t=is.lengthSq();if(t>this.radius*this.radius){let n=Math.sqrt(t),s=(n-this.radius)*.5;this.center.addScaledVector(is,s/n),this.radius+=s}return this}union(e){return e.isEmpty()?this:this.isEmpty()?(this.copy(e),this):(this.center.equals(e.center)===!0?this.radius=Math.max(this.radius,e.radius):(Wa.subVectors(e.center,this.center).setLength(e.radius),this.expandByPoint(is.copy(e.center).add(Wa)),this.expandByPoint(is.copy(e.center).sub(Wa))),this)}equals(e){return e.center.equals(this.center)&&e.radius===this.radius}clone(){return new this.constructor().copy(this)}toJSON(){return{radius:this.radius,center:this.center.toArray()}}fromJSON(e){return this.radius=e.radius,this.center.fromArray(e.center),this}},_n=new F,Xa=new F,Hs=new F,On=new F,qa=new F,Ws=new F,Ya=new F,pr=class{constructor(e=new F,t=new F(0,0,-1)){this.origin=e,this.direction=t}set(e,t){return this.origin.copy(e),this.direction.copy(t),this}copy(e){return this.origin.copy(e.origin),this.direction.copy(e.direction),this}at(e,t){return t.copy(this.origin).addScaledVector(this.direction,e)}lookAt(e){return this.direction.copy(e).sub(this.origin).normalize(),this}recast(e){return this.origin.copy(this.at(e,_n)),this}closestPointToPoint(e,t){t.subVectors(e,this.origin);let n=t.dot(this.direction);return n<0?t.copy(this.origin):t.copy(this.origin).addScaledVector(this.direction,n)}distanceToPoint(e){return Math.sqrt(this.distanceSqToPoint(e))}distanceSqToPoint(e){let t=_n.subVectors(e,this.origin).dot(this.direction);return t<0?this.origin.distanceToSquared(e):(_n.copy(this.origin).addScaledVector(this.direction,t),_n.distanceToSquared(e))}distanceSqToSegment(e,t,n,s){Xa.copy(e).add(t).multiplyScalar(.5),Hs.copy(t).sub(e).normalize(),On.copy(this.origin).sub(Xa);let r=e.distanceTo(t)*.5,a=-this.direction.dot(Hs),o=On.dot(this.direction),c=-On.dot(Hs),l=On.lengthSq(),h=Math.abs(1-a*a),u,f,p,x;if(h>0)if(u=a*c-o,f=a*o-c,x=r*h,u>=0)if(f>=-x)if(f<=x){let _=1/h;u*=_,f*=_,p=u*(u+a*f+2*o)+f*(a*u+f+2*c)+l}else f=r,u=Math.max(0,-(a*f+o)),p=-u*u+f*(f+2*c)+l;else f=-r,u=Math.max(0,-(a*f+o)),p=-u*u+f*(f+2*c)+l;else f<=-x?(u=Math.max(0,-(-a*r+o)),f=u>0?-r:Math.min(Math.max(-r,-c),r),p=-u*u+f*(f+2*c)+l):f<=x?(u=0,f=Math.min(Math.max(-r,-c),r),p=f*(f+2*c)+l):(u=Math.max(0,-(a*r+o)),f=u>0?r:Math.min(Math.max(-r,-c),r),p=-u*u+f*(f+2*c)+l);else f=a>0?-r:r,u=Math.max(0,-(a*f+o)),p=-u*u+f*(f+2*c)+l;return n&&n.copy(this.origin).addScaledVector(this.direction,u),s&&s.copy(Xa).addScaledVector(Hs,f),p}intersectSphere(e,t){_n.subVectors(e.center,this.origin);let n=_n.dot(this.direction),s=_n.dot(_n)-n*n,r=e.radius*e.radius;if(s>r)return null;let a=Math.sqrt(r-s),o=n-a,c=n+a;return c<0?null:o<0?this.at(c,t):this.at(o,t)}intersectsSphere(e){return e.radius<0?!1:this.distanceSqToPoint(e.center)<=e.radius*e.radius}distanceToPlane(e){let t=e.normal.dot(this.direction);if(t===0)return e.distanceToPoint(this.origin)===0?0:null;let n=-(this.origin.dot(e.normal)+e.constant)/t;return n>=0?n:null}intersectPlane(e,t){let n=this.distanceToPlane(e);return n===null?null:this.at(n,t)}intersectsPlane(e){let t=e.distanceToPoint(this.origin);return t===0||e.normal.dot(this.direction)*t<0}intersectBox(e,t){let n,s,r,a,o,c,l=1/this.direction.x,h=1/this.direction.y,u=1/this.direction.z,f=this.origin;return l>=0?(n=(e.min.x-f.x)*l,s=(e.max.x-f.x)*l):(n=(e.max.x-f.x)*l,s=(e.min.x-f.x)*l),h>=0?(r=(e.min.y-f.y)*h,a=(e.max.y-f.y)*h):(r=(e.max.y-f.y)*h,a=(e.min.y-f.y)*h),n>a||r>s||((r>n||isNaN(n))&&(n=r),(a<s||isNaN(s))&&(s=a),u>=0?(o=(e.min.z-f.z)*u,c=(e.max.z-f.z)*u):(o=(e.max.z-f.z)*u,c=(e.min.z-f.z)*u),n>c||o>s)||((o>n||n!==n)&&(n=o),(c<s||s!==s)&&(s=c),s<0)?null:this.at(n>=0?n:s,t)}intersectsBox(e){return this.intersectBox(e,_n)!==null}intersectTriangle(e,t,n,s,r){qa.subVectors(t,e),Ws.subVectors(n,e),Ya.crossVectors(qa,Ws);let a=this.direction.dot(Ya),o;if(a>0){if(s)return null;o=1}else if(a<0)o=-1,a=-a;else return null;On.subVectors(this.origin,e);let c=o*this.direction.dot(Ws.crossVectors(On,Ws));if(c<0)return null;let l=o*this.direction.dot(qa.cross(On));if(l<0||c+l>a)return null;let h=-o*On.dot(Ya);return h<0?null:this.at(h/a,r)}applyMatrix4(e){return this.origin.applyMatrix4(e),this.direction.transformDirection(e),this}equals(e){return e.origin.equals(this.origin)&&e.direction.equals(this.direction)}clone(){return new this.constructor().copy(this)}},ht=class i{constructor(e,t,n,s,r,a,o,c,l,h,u,f,p,x,_,m){i.prototype.isMatrix4=!0,this.elements=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],e!==void 0&&this.set(e,t,n,s,r,a,o,c,l,h,u,f,p,x,_,m)}set(e,t,n,s,r,a,o,c,l,h,u,f,p,x,_,m){let d=this.elements;return d[0]=e,d[4]=t,d[8]=n,d[12]=s,d[1]=r,d[5]=a,d[9]=o,d[13]=c,d[2]=l,d[6]=h,d[10]=u,d[14]=f,d[3]=p,d[7]=x,d[11]=_,d[15]=m,this}identity(){return this.set(1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1),this}clone(){return new i().fromArray(this.elements)}copy(e){let t=this.elements,n=e.elements;return t[0]=n[0],t[1]=n[1],t[2]=n[2],t[3]=n[3],t[4]=n[4],t[5]=n[5],t[6]=n[6],t[7]=n[7],t[8]=n[8],t[9]=n[9],t[10]=n[10],t[11]=n[11],t[12]=n[12],t[13]=n[13],t[14]=n[14],t[15]=n[15],this}copyPosition(e){let t=this.elements,n=e.elements;return t[12]=n[12],t[13]=n[13],t[14]=n[14],this}setFromMatrix3(e){let t=e.elements;return this.set(t[0],t[3],t[6],0,t[1],t[4],t[7],0,t[2],t[5],t[8],0,0,0,0,1),this}extractBasis(e,t,n){return e.setFromMatrixColumn(this,0),t.setFromMatrixColumn(this,1),n.setFromMatrixColumn(this,2),this}makeBasis(e,t,n){return this.set(e.x,t.x,n.x,0,e.y,t.y,n.y,0,e.z,t.z,n.z,0,0,0,0,1),this}extractRotation(e){let t=this.elements,n=e.elements,s=1/Ai.setFromMatrixColumn(e,0).length(),r=1/Ai.setFromMatrixColumn(e,1).length(),a=1/Ai.setFromMatrixColumn(e,2).length();return t[0]=n[0]*s,t[1]=n[1]*s,t[2]=n[2]*s,t[3]=0,t[4]=n[4]*r,t[5]=n[5]*r,t[6]=n[6]*r,t[7]=0,t[8]=n[8]*a,t[9]=n[9]*a,t[10]=n[10]*a,t[11]=0,t[12]=0,t[13]=0,t[14]=0,t[15]=1,this}makeRotationFromEuler(e){let t=this.elements,n=e.x,s=e.y,r=e.z,a=Math.cos(n),o=Math.sin(n),c=Math.cos(s),l=Math.sin(s),h=Math.cos(r),u=Math.sin(r);if(e.order==="XYZ"){let f=a*h,p=a*u,x=o*h,_=o*u;t[0]=c*h,t[4]=-c*u,t[8]=l,t[1]=p+x*l,t[5]=f-_*l,t[9]=-o*c,t[2]=_-f*l,t[6]=x+p*l,t[10]=a*c}else if(e.order==="YXZ"){let f=c*h,p=c*u,x=l*h,_=l*u;t[0]=f+_*o,t[4]=x*o-p,t[8]=a*l,t[1]=a*u,t[5]=a*h,t[9]=-o,t[2]=p*o-x,t[6]=_+f*o,t[10]=a*c}else if(e.order==="ZXY"){let f=c*h,p=c*u,x=l*h,_=l*u;t[0]=f-_*o,t[4]=-a*u,t[8]=x+p*o,t[1]=p+x*o,t[5]=a*h,t[9]=_-f*o,t[2]=-a*l,t[6]=o,t[10]=a*c}else if(e.order==="ZYX"){let f=a*h,p=a*u,x=o*h,_=o*u;t[0]=c*h,t[4]=x*l-p,t[8]=f*l+_,t[1]=c*u,t[5]=_*l+f,t[9]=p*l-x,t[2]=-l,t[6]=o*c,t[10]=a*c}else if(e.order==="YZX"){let f=a*c,p=a*l,x=o*c,_=o*l;t[0]=c*h,t[4]=_-f*u,t[8]=x*u+p,t[1]=u,t[5]=a*h,t[9]=-o*h,t[2]=-l*h,t[6]=p*u+x,t[10]=f-_*u}else if(e.order==="XZY"){let f=a*c,p=a*l,x=o*c,_=o*l;t[0]=c*h,t[4]=-u,t[8]=l*h,t[1]=f*u+_,t[5]=a*h,t[9]=p*u-x,t[2]=x*u-p,t[6]=o*h,t[10]=_*u+f}return t[3]=0,t[7]=0,t[11]=0,t[12]=0,t[13]=0,t[14]=0,t[15]=1,this}makeRotationFromQuaternion(e){return this.compose(jl,e,e0)}lookAt(e,t,n){let s=this.elements;return Vt.subVectors(e,t),Vt.lengthSq()===0&&(Vt.z=1),Vt.normalize(),Bn.crossVectors(n,Vt),Bn.lengthSq()===0&&(Math.abs(n.z)===1?Vt.x+=1e-4:Vt.z+=1e-4,Vt.normalize(),Bn.crossVectors(n,Vt)),Bn.normalize(),Xs.crossVectors(Vt,Bn),s[0]=Bn.x,s[4]=Xs.x,s[8]=Vt.x,s[1]=Bn.y,s[5]=Xs.y,s[9]=Vt.y,s[2]=Bn.z,s[6]=Xs.z,s[10]=Vt.z,this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,t){let n=e.elements,s=t.elements,r=this.elements,a=n[0],o=n[4],c=n[8],l=n[12],h=n[1],u=n[5],f=n[9],p=n[13],x=n[2],_=n[6],m=n[10],d=n[14],w=n[3],T=n[7],A=n[11],R=n[15],S=s[0],I=s[4],B=s[8],b=s[12],y=s[1],P=s[5],z=s[9],k=s[13],H=s[2],Z=s[6],q=s[10],ne=s[14],G=s[3],te=s[7],re=s[11],Me=s[15];return r[0]=a*S+o*y+c*H+l*G,r[4]=a*I+o*P+c*Z+l*te,r[8]=a*B+o*z+c*q+l*re,r[12]=a*b+o*k+c*ne+l*Me,r[1]=h*S+u*y+f*H+p*G,r[5]=h*I+u*P+f*Z+p*te,r[9]=h*B+u*z+f*q+p*re,r[13]=h*b+u*k+f*ne+p*Me,r[2]=x*S+_*y+m*H+d*G,r[6]=x*I+_*P+m*Z+d*te,r[10]=x*B+_*z+m*q+d*re,r[14]=x*b+_*k+m*ne+d*Me,r[3]=w*S+T*y+A*H+R*G,r[7]=w*I+T*P+A*Z+R*te,r[11]=w*B+T*z+A*q+R*re,r[15]=w*b+T*k+A*ne+R*Me,this}multiplyScalar(e){let t=this.elements;return t[0]*=e,t[4]*=e,t[8]*=e,t[12]*=e,t[1]*=e,t[5]*=e,t[9]*=e,t[13]*=e,t[2]*=e,t[6]*=e,t[10]*=e,t[14]*=e,t[3]*=e,t[7]*=e,t[11]*=e,t[15]*=e,this}determinant(){let e=this.elements,t=e[0],n=e[4],s=e[8],r=e[12],a=e[1],o=e[5],c=e[9],l=e[13],h=e[2],u=e[6],f=e[10],p=e[14],x=e[3],_=e[7],m=e[11],d=e[15];return x*(+r*c*u-s*l*u-r*o*f+n*l*f+s*o*p-n*c*p)+_*(+t*c*p-t*l*f+r*a*f-s*a*p+s*l*h-r*c*h)+m*(+t*l*u-t*o*p-r*a*u+n*a*p+r*o*h-n*l*h)+d*(-s*o*h-t*c*u+t*o*f+s*a*u-n*a*f+n*c*h)}transpose(){let e=this.elements,t;return t=e[1],e[1]=e[4],e[4]=t,t=e[2],e[2]=e[8],e[8]=t,t=e[6],e[6]=e[9],e[9]=t,t=e[3],e[3]=e[12],e[12]=t,t=e[7],e[7]=e[13],e[13]=t,t=e[11],e[11]=e[14],e[14]=t,this}setPosition(e,t,n){let s=this.elements;return e.isVector3?(s[12]=e.x,s[13]=e.y,s[14]=e.z):(s[12]=e,s[13]=t,s[14]=n),this}invert(){let e=this.elements,t=e[0],n=e[1],s=e[2],r=e[3],a=e[4],o=e[5],c=e[6],l=e[7],h=e[8],u=e[9],f=e[10],p=e[11],x=e[12],_=e[13],m=e[14],d=e[15],w=u*m*l-_*f*l+_*c*p-o*m*p-u*c*d+o*f*d,T=x*f*l-h*m*l-x*c*p+a*m*p+h*c*d-a*f*d,A=h*_*l-x*u*l+x*o*p-a*_*p-h*o*d+a*u*d,R=x*u*c-h*_*c-x*o*f+a*_*f+h*o*m-a*u*m,S=t*w+n*T+s*A+r*R;if(S===0)return this.set(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);let I=1/S;return e[0]=w*I,e[1]=(_*f*r-u*m*r-_*s*p+n*m*p+u*s*d-n*f*d)*I,e[2]=(o*m*r-_*c*r+_*s*l-n*m*l-o*s*d+n*c*d)*I,e[3]=(u*c*r-o*f*r-u*s*l+n*f*l+o*s*p-n*c*p)*I,e[4]=T*I,e[5]=(h*m*r-x*f*r+x*s*p-t*m*p-h*s*d+t*f*d)*I,e[6]=(x*c*r-a*m*r-x*s*l+t*m*l+a*s*d-t*c*d)*I,e[7]=(a*f*r-h*c*r+h*s*l-t*f*l-a*s*p+t*c*p)*I,e[8]=A*I,e[9]=(x*u*r-h*_*r-x*n*p+t*_*p+h*n*d-t*u*d)*I,e[10]=(a*_*r-x*o*r+x*n*l-t*_*l-a*n*d+t*o*d)*I,e[11]=(h*o*r-a*u*r-h*n*l+t*u*l+a*n*p-t*o*p)*I,e[12]=R*I,e[13]=(h*_*s-x*u*s+x*n*f-t*_*f-h*n*m+t*u*m)*I,e[14]=(x*o*s-a*_*s-x*n*c+t*_*c+a*n*m-t*o*m)*I,e[15]=(a*u*s-h*o*s+h*n*c-t*u*c-a*n*f+t*o*f)*I,this}scale(e){let t=this.elements,n=e.x,s=e.y,r=e.z;return t[0]*=n,t[4]*=s,t[8]*=r,t[1]*=n,t[5]*=s,t[9]*=r,t[2]*=n,t[6]*=s,t[10]*=r,t[3]*=n,t[7]*=s,t[11]*=r,this}getMaxScaleOnAxis(){let e=this.elements,t=e[0]*e[0]+e[1]*e[1]+e[2]*e[2],n=e[4]*e[4]+e[5]*e[5]+e[6]*e[6],s=e[8]*e[8]+e[9]*e[9]+e[10]*e[10];return Math.sqrt(Math.max(t,n,s))}makeTranslation(e,t,n){return e.isVector3?this.set(1,0,0,e.x,0,1,0,e.y,0,0,1,e.z,0,0,0,1):this.set(1,0,0,e,0,1,0,t,0,0,1,n,0,0,0,1),this}makeRotationX(e){let t=Math.cos(e),n=Math.sin(e);return this.set(1,0,0,0,0,t,-n,0,0,n,t,0,0,0,0,1),this}makeRotationY(e){let t=Math.cos(e),n=Math.sin(e);return this.set(t,0,n,0,0,1,0,0,-n,0,t,0,0,0,0,1),this}makeRotationZ(e){let t=Math.cos(e),n=Math.sin(e);return this.set(t,-n,0,0,n,t,0,0,0,0,1,0,0,0,0,1),this}makeRotationAxis(e,t){let n=Math.cos(t),s=Math.sin(t),r=1-n,a=e.x,o=e.y,c=e.z,l=r*a,h=r*o;return this.set(l*a+n,l*o-s*c,l*c+s*o,0,l*o+s*c,h*o+n,h*c-s*a,0,l*c-s*o,h*c+s*a,r*c*c+n,0,0,0,0,1),this}makeScale(e,t,n){return this.set(e,0,0,0,0,t,0,0,0,0,n,0,0,0,0,1),this}makeShear(e,t,n,s,r,a){return this.set(1,n,r,0,e,1,a,0,t,s,1,0,0,0,0,1),this}compose(e,t,n){let s=this.elements,r=t._x,a=t._y,o=t._z,c=t._w,l=r+r,h=a+a,u=o+o,f=r*l,p=r*h,x=r*u,_=a*h,m=a*u,d=o*u,w=c*l,T=c*h,A=c*u,R=n.x,S=n.y,I=n.z;return s[0]=(1-(_+d))*R,s[1]=(p+A)*R,s[2]=(x-T)*R,s[3]=0,s[4]=(p-A)*S,s[5]=(1-(f+d))*S,s[6]=(m+w)*S,s[7]=0,s[8]=(x+T)*I,s[9]=(m-w)*I,s[10]=(1-(f+_))*I,s[11]=0,s[12]=e.x,s[13]=e.y,s[14]=e.z,s[15]=1,this}decompose(e,t,n){let s=this.elements,r=Ai.set(s[0],s[1],s[2]).length(),a=Ai.set(s[4],s[5],s[6]).length(),o=Ai.set(s[8],s[9],s[10]).length();this.determinant()<0&&(r=-r),e.x=s[12],e.y=s[13],e.z=s[14],Qt.copy(this);let l=1/r,h=1/a,u=1/o;return Qt.elements[0]*=l,Qt.elements[1]*=l,Qt.elements[2]*=l,Qt.elements[4]*=h,Qt.elements[5]*=h,Qt.elements[6]*=h,Qt.elements[8]*=u,Qt.elements[9]*=u,Qt.elements[10]*=u,t.setFromRotationMatrix(Qt),n.x=r,n.y=a,n.z=o,this}makePerspective(e,t,n,s,r,a,o=en,c=!1){let l=this.elements,h=2*r/(t-e),u=2*r/(n-s),f=(t+e)/(t-e),p=(n+s)/(n-s),x,_;if(c)x=r/(a-r),_=a*r/(a-r);else if(o===en)x=-(a+r)/(a-r),_=-2*a*r/(a-r);else if(o===hs)x=-a/(a-r),_=-a*r/(a-r);else throw new Error("THREE.Matrix4.makePerspective(): Invalid coordinate system: "+o);return l[0]=h,l[4]=0,l[8]=f,l[12]=0,l[1]=0,l[5]=u,l[9]=p,l[13]=0,l[2]=0,l[6]=0,l[10]=x,l[14]=_,l[3]=0,l[7]=0,l[11]=-1,l[15]=0,this}makeOrthographic(e,t,n,s,r,a,o=en,c=!1){let l=this.elements,h=2/(t-e),u=2/(n-s),f=-(t+e)/(t-e),p=-(n+s)/(n-s),x,_;if(c)x=1/(a-r),_=a/(a-r);else if(o===en)x=-2/(a-r),_=-(a+r)/(a-r);else if(o===hs)x=-1/(a-r),_=-r/(a-r);else throw new Error("THREE.Matrix4.makeOrthographic(): Invalid coordinate system: "+o);return l[0]=h,l[4]=0,l[8]=0,l[12]=f,l[1]=0,l[5]=u,l[9]=0,l[13]=p,l[2]=0,l[6]=0,l[10]=x,l[14]=_,l[3]=0,l[7]=0,l[11]=0,l[15]=1,this}equals(e){let t=this.elements,n=e.elements;for(let s=0;s<16;s++)if(t[s]!==n[s])return!1;return!0}fromArray(e,t=0){for(let n=0;n<16;n++)this.elements[n]=e[n+t];return this}toArray(e=[],t=0){let n=this.elements;return e[t]=n[0],e[t+1]=n[1],e[t+2]=n[2],e[t+3]=n[3],e[t+4]=n[4],e[t+5]=n[5],e[t+6]=n[6],e[t+7]=n[7],e[t+8]=n[8],e[t+9]=n[9],e[t+10]=n[10],e[t+11]=n[11],e[t+12]=n[12],e[t+13]=n[13],e[t+14]=n[14],e[t+15]=n[15],e}},Ai=new F,Qt=new ht,jl=new F(0,0,0),e0=new F(1,1,1),Bn=new F,Xs=new F,Vt=new F,y1=new ht,b1=new wn,ln=class i{constructor(e=0,t=0,n=0,s=i.DEFAULT_ORDER){this.isEuler=!0,this._x=e,this._y=t,this._z=n,this._order=s}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get order(){return this._order}set order(e){this._order=e,this._onChangeCallback()}set(e,t,n,s=this._order){return this._x=e,this._y=t,this._z=n,this._order=s,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._order)}copy(e){return this._x=e._x,this._y=e._y,this._z=e._z,this._order=e._order,this._onChangeCallback(),this}setFromRotationMatrix(e,t=this._order,n=!0){let s=e.elements,r=s[0],a=s[4],o=s[8],c=s[1],l=s[5],h=s[9],u=s[2],f=s[6],p=s[10];switch(t){case"XYZ":this._y=Math.asin(He(o,-1,1)),Math.abs(o)<.9999999?(this._x=Math.atan2(-h,p),this._z=Math.atan2(-a,r)):(this._x=Math.atan2(f,l),this._z=0);break;case"YXZ":this._x=Math.asin(-He(h,-1,1)),Math.abs(h)<.9999999?(this._y=Math.atan2(o,p),this._z=Math.atan2(c,l)):(this._y=Math.atan2(-u,r),this._z=0);break;case"ZXY":this._x=Math.asin(He(f,-1,1)),Math.abs(f)<.9999999?(this._y=Math.atan2(-u,p),this._z=Math.atan2(-a,l)):(this._y=0,this._z=Math.atan2(c,r));break;case"ZYX":this._y=Math.asin(-He(u,-1,1)),Math.abs(u)<.9999999?(this._x=Math.atan2(f,p),this._z=Math.atan2(c,r)):(this._x=0,this._z=Math.atan2(-a,l));break;case"YZX":this._z=Math.asin(He(c,-1,1)),Math.abs(c)<.9999999?(this._x=Math.atan2(-h,l),this._y=Math.atan2(-u,r)):(this._x=0,this._y=Math.atan2(o,p));break;case"XZY":this._z=Math.asin(-He(a,-1,1)),Math.abs(a)<.9999999?(this._x=Math.atan2(f,l),this._y=Math.atan2(o,r)):(this._x=Math.atan2(-h,p),this._y=0);break;default:Ie("Euler: .setFromRotationMatrix() encountered an unknown order: "+t)}return this._order=t,n===!0&&this._onChangeCallback(),this}setFromQuaternion(e,t,n){return y1.makeRotationFromQuaternion(e),this.setFromRotationMatrix(y1,t,n)}setFromVector3(e,t=this._order){return this.set(e.x,e.y,e.z,t)}reorder(e){return b1.setFromEuler(this),this.setFromQuaternion(b1,e)}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._order===this._order}fromArray(e){return this._x=e[0],this._y=e[1],this._z=e[2],e[3]!==void 0&&(this._order=e[3]),this._onChangeCallback(),this}toArray(e=[],t=0){return e[t]=this._x,e[t+1]=this._y,e[t+2]=this._z,e[t+3]=this._order,e}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._order}};ln.DEFAULT_ORDER="XYZ";var ds=class{constructor(){this.mask=1}set(e){this.mask=(1<<e|0)>>>0}enable(e){this.mask|=1<<e|0}enableAll(){this.mask=-1}toggle(e){this.mask^=1<<e|0}disable(e){this.mask&=~(1<<e|0)}disableAll(){this.mask=0}test(e){return(this.mask&e.mask)!==0}isEnabled(e){return(this.mask&(1<<e|0))!==0}},t0=0,M1=new F,Ei=new wn,vn=new ht,qs=new F,ss=new F,n0=new F,i0=new wn,S1=new F(1,0,0),T1=new F(0,1,0),w1=new F(0,0,1),A1={type:"added"},s0={type:"removed"},Ci={type:"childadded",child:null},Za={type:"childremoved",child:null},Zt=class i extends Tn{constructor(){super(),this.isObject3D=!0,Object.defineProperty(this,"id",{value:t0++}),this.uuid=$i(),this.name="",this.type="Object3D",this.parent=null,this.children=[],this.up=i.DEFAULT_UP.clone();let e=new F,t=new ln,n=new wn,s=new F(1,1,1);function r(){n.setFromEuler(t,!1)}function a(){t.setFromQuaternion(n,void 0,!1)}t._onChange(r),n._onChange(a),Object.defineProperties(this,{position:{configurable:!0,enumerable:!0,value:e},rotation:{configurable:!0,enumerable:!0,value:t},quaternion:{configurable:!0,enumerable:!0,value:n},scale:{configurable:!0,enumerable:!0,value:s},modelViewMatrix:{value:new ht},normalMatrix:{value:new Ue}}),this.matrix=new ht,this.matrixWorld=new ht,this.matrixAutoUpdate=i.DEFAULT_MATRIX_AUTO_UPDATE,this.matrixWorldAutoUpdate=i.DEFAULT_MATRIX_WORLD_AUTO_UPDATE,this.matrixWorldNeedsUpdate=!1,this.layers=new ds,this.visible=!0,this.castShadow=!1,this.receiveShadow=!1,this.frustumCulled=!0,this.renderOrder=0,this.animations=[],this.customDepthMaterial=void 0,this.customDistanceMaterial=void 0,this.userData={}}onBeforeShadow(){}onAfterShadow(){}onBeforeRender(){}onAfterRender(){}applyMatrix4(e){this.matrixAutoUpdate&&this.updateMatrix(),this.matrix.premultiply(e),this.matrix.decompose(this.position,this.quaternion,this.scale)}applyQuaternion(e){return this.quaternion.premultiply(e),this}setRotationFromAxisAngle(e,t){this.quaternion.setFromAxisAngle(e,t)}setRotationFromEuler(e){this.quaternion.setFromEuler(e,!0)}setRotationFromMatrix(e){this.quaternion.setFromRotationMatrix(e)}setRotationFromQuaternion(e){this.quaternion.copy(e)}rotateOnAxis(e,t){return Ei.setFromAxisAngle(e,t),this.quaternion.multiply(Ei),this}rotateOnWorldAxis(e,t){return Ei.setFromAxisAngle(e,t),this.quaternion.premultiply(Ei),this}rotateX(e){return this.rotateOnAxis(S1,e)}rotateY(e){return this.rotateOnAxis(T1,e)}rotateZ(e){return this.rotateOnAxis(w1,e)}translateOnAxis(e,t){return M1.copy(e).applyQuaternion(this.quaternion),this.position.add(M1.multiplyScalar(t)),this}translateX(e){return this.translateOnAxis(S1,e)}translateY(e){return this.translateOnAxis(T1,e)}translateZ(e){return this.translateOnAxis(w1,e)}localToWorld(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(this.matrixWorld)}worldToLocal(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(vn.copy(this.matrixWorld).invert())}lookAt(e,t,n){e.isVector3?qs.copy(e):qs.set(e,t,n);let s=this.parent;this.updateWorldMatrix(!0,!1),ss.setFromMatrixPosition(this.matrixWorld),this.isCamera||this.isLight?vn.lookAt(ss,qs,this.up):vn.lookAt(qs,ss,this.up),this.quaternion.setFromRotationMatrix(vn),s&&(vn.extractRotation(s.matrixWorld),Ei.setFromRotationMatrix(vn),this.quaternion.premultiply(Ei.invert()))}add(e){if(arguments.length>1){for(let t=0;t<arguments.length;t++)this.add(arguments[t]);return this}return e===this?(Be("Object3D.add: object can't be added as a child of itself.",e),this):(e&&e.isObject3D?(e.removeFromParent(),e.parent=this,this.children.push(e),e.dispatchEvent(A1),Ci.child=e,this.dispatchEvent(Ci),Ci.child=null):Be("Object3D.add: object not an instance of THREE.Object3D.",e),this)}remove(e){if(arguments.length>1){for(let n=0;n<arguments.length;n++)this.remove(arguments[n]);return this}let t=this.children.indexOf(e);return t!==-1&&(e.parent=null,this.children.splice(t,1),e.dispatchEvent(s0),Za.child=e,this.dispatchEvent(Za),Za.child=null),this}removeFromParent(){let e=this.parent;return e!==null&&e.remove(this),this}clear(){return this.remove(...this.children)}attach(e){return this.updateWorldMatrix(!0,!1),vn.copy(this.matrixWorld).invert(),e.parent!==null&&(e.parent.updateWorldMatrix(!0,!1),vn.multiply(e.parent.matrixWorld)),e.applyMatrix4(vn),e.removeFromParent(),e.parent=this,this.children.push(e),e.updateWorldMatrix(!1,!0),e.dispatchEvent(A1),Ci.child=e,this.dispatchEvent(Ci),Ci.child=null,this}getObjectById(e){return this.getObjectByProperty("id",e)}getObjectByName(e){return this.getObjectByProperty("name",e)}getObjectByProperty(e,t){if(this[e]===t)return this;for(let n=0,s=this.children.length;n<s;n++){let a=this.children[n].getObjectByProperty(e,t);if(a!==void 0)return a}}getObjectsByProperty(e,t,n=[]){this[e]===t&&n.push(this);let s=this.children;for(let r=0,a=s.length;r<a;r++)s[r].getObjectsByProperty(e,t,n);return n}getWorldPosition(e){return this.updateWorldMatrix(!0,!1),e.setFromMatrixPosition(this.matrixWorld)}getWorldQuaternion(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(ss,e,n0),e}getWorldScale(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(ss,i0,e),e}getWorldDirection(e){this.updateWorldMatrix(!0,!1);let t=this.matrixWorld.elements;return e.set(t[8],t[9],t[10]).normalize()}raycast(){}traverse(e){e(this);let t=this.children;for(let n=0,s=t.length;n<s;n++)t[n].traverse(e)}traverseVisible(e){if(this.visible===!1)return;e(this);let t=this.children;for(let n=0,s=t.length;n<s;n++)t[n].traverseVisible(e)}traverseAncestors(e){let t=this.parent;t!==null&&(e(t),t.traverseAncestors(e))}updateMatrix(){this.matrix.compose(this.position,this.quaternion,this.scale),this.matrixWorldNeedsUpdate=!0}updateMatrixWorld(e){this.matrixAutoUpdate&&this.updateMatrix(),(this.matrixWorldNeedsUpdate||e)&&(this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),this.matrixWorldNeedsUpdate=!1,e=!0);let t=this.children;for(let n=0,s=t.length;n<s;n++)t[n].updateMatrixWorld(e)}updateWorldMatrix(e,t){let n=this.parent;if(e===!0&&n!==null&&n.updateWorldMatrix(!0,!1),this.matrixAutoUpdate&&this.updateMatrix(),this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),t===!0){let s=this.children;for(let r=0,a=s.length;r<a;r++)s[r].updateWorldMatrix(!1,!0)}}toJSON(e){let t=e===void 0||typeof e=="string",n={};t&&(e={geometries:{},materials:{},textures:{},images:{},shapes:{},skeletons:{},animations:{},nodes:{}},n.metadata={version:4.7,type:"Object",generator:"Object3D.toJSON"});let s={};s.uuid=this.uuid,s.type=this.type,this.name!==""&&(s.name=this.name),this.castShadow===!0&&(s.castShadow=!0),this.receiveShadow===!0&&(s.receiveShadow=!0),this.visible===!1&&(s.visible=!1),this.frustumCulled===!1&&(s.frustumCulled=!1),this.renderOrder!==0&&(s.renderOrder=this.renderOrder),Object.keys(this.userData).length>0&&(s.userData=this.userData),s.layers=this.layers.mask,s.matrix=this.matrix.toArray(),s.up=this.up.toArray(),this.matrixAutoUpdate===!1&&(s.matrixAutoUpdate=!1),this.isInstancedMesh&&(s.type="InstancedMesh",s.count=this.count,s.instanceMatrix=this.instanceMatrix.toJSON(),this.instanceColor!==null&&(s.instanceColor=this.instanceColor.toJSON())),this.isBatchedMesh&&(s.type="BatchedMesh",s.perObjectFrustumCulled=this.perObjectFrustumCulled,s.sortObjects=this.sortObjects,s.drawRanges=this._drawRanges,s.reservedRanges=this._reservedRanges,s.geometryInfo=this._geometryInfo.map(o=>({...o,boundingBox:o.boundingBox?o.boundingBox.toJSON():void 0,boundingSphere:o.boundingSphere?o.boundingSphere.toJSON():void 0})),s.instanceInfo=this._instanceInfo.map(o=>({...o})),s.availableInstanceIds=this._availableInstanceIds.slice(),s.availableGeometryIds=this._availableGeometryIds.slice(),s.nextIndexStart=this._nextIndexStart,s.nextVertexStart=this._nextVertexStart,s.geometryCount=this._geometryCount,s.maxInstanceCount=this._maxInstanceCount,s.maxVertexCount=this._maxVertexCount,s.maxIndexCount=this._maxIndexCount,s.geometryInitialized=this._geometryInitialized,s.matricesTexture=this._matricesTexture.toJSON(e),s.indirectTexture=this._indirectTexture.toJSON(e),this._colorsTexture!==null&&(s.colorsTexture=this._colorsTexture.toJSON(e)),this.boundingSphere!==null&&(s.boundingSphere=this.boundingSphere.toJSON()),this.boundingBox!==null&&(s.boundingBox=this.boundingBox.toJSON()));function r(o,c){return o[c.uuid]===void 0&&(o[c.uuid]=c.toJSON(e)),c.uuid}if(this.isScene)this.background&&(this.background.isColor?s.background=this.background.toJSON():this.background.isTexture&&(s.background=this.background.toJSON(e).uuid)),this.environment&&this.environment.isTexture&&this.environment.isRenderTargetTexture!==!0&&(s.environment=this.environment.toJSON(e).uuid);else if(this.isMesh||this.isLine||this.isPoints){s.geometry=r(e.geometries,this.geometry);let o=this.geometry.parameters;if(o!==void 0&&o.shapes!==void 0){let c=o.shapes;if(Array.isArray(c))for(let l=0,h=c.length;l<h;l++){let u=c[l];r(e.shapes,u)}else r(e.shapes,c)}}if(this.isSkinnedMesh&&(s.bindMode=this.bindMode,s.bindMatrix=this.bindMatrix.toArray(),this.skeleton!==void 0&&(r(e.skeletons,this.skeleton),s.skeleton=this.skeleton.uuid)),this.material!==void 0)if(Array.isArray(this.material)){let o=[];for(let c=0,l=this.material.length;c<l;c++)o.push(r(e.materials,this.material[c]));s.material=o}else s.material=r(e.materials,this.material);if(this.children.length>0){s.children=[];for(let o=0;o<this.children.length;o++)s.children.push(this.children[o].toJSON(e).object)}if(this.animations.length>0){s.animations=[];for(let o=0;o<this.animations.length;o++){let c=this.animations[o];s.animations.push(r(e.animations,c))}}if(t){let o=a(e.geometries),c=a(e.materials),l=a(e.textures),h=a(e.images),u=a(e.shapes),f=a(e.skeletons),p=a(e.animations),x=a(e.nodes);o.length>0&&(n.geometries=o),c.length>0&&(n.materials=c),l.length>0&&(n.textures=l),h.length>0&&(n.images=h),u.length>0&&(n.shapes=u),f.length>0&&(n.skeletons=f),p.length>0&&(n.animations=p),x.length>0&&(n.nodes=x)}return n.object=s,n;function a(o){let c=[];for(let l in o){let h=o[l];delete h.metadata,c.push(h)}return c}}clone(e){return new this.constructor().copy(this,e)}copy(e,t=!0){if(this.name=e.name,this.up.copy(e.up),this.position.copy(e.position),this.rotation.order=e.rotation.order,this.quaternion.copy(e.quaternion),this.scale.copy(e.scale),this.matrix.copy(e.matrix),this.matrixWorld.copy(e.matrixWorld),this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrixWorldAutoUpdate=e.matrixWorldAutoUpdate,this.matrixWorldNeedsUpdate=e.matrixWorldNeedsUpdate,this.layers.mask=e.layers.mask,this.visible=e.visible,this.castShadow=e.castShadow,this.receiveShadow=e.receiveShadow,this.frustumCulled=e.frustumCulled,this.renderOrder=e.renderOrder,this.animations=e.animations.slice(),this.userData=JSON.parse(JSON.stringify(e.userData)),t===!0)for(let n=0;n<e.children.length;n++){let s=e.children[n];this.add(s.clone())}return this}};Zt.DEFAULT_UP=new F(0,1,0);Zt.DEFAULT_MATRIX_AUTO_UPDATE=!0;Zt.DEFAULT_MATRIX_WORLD_AUTO_UPDATE=!0;var jt=new F,yn=new F,Ja=new F,bn=new F,Ri=new F,Ii=new F,E1=new F,$a=new F,Ka=new F,Qa=new F,ja=new it,eo=new it,to=new it,kn=class i{constructor(e=new F,t=new F,n=new F){this.a=e,this.b=t,this.c=n}static getNormal(e,t,n,s){s.subVectors(n,t),jt.subVectors(e,t),s.cross(jt);let r=s.lengthSq();return r>0?s.multiplyScalar(1/Math.sqrt(r)):s.set(0,0,0)}static getBarycoord(e,t,n,s,r){jt.subVectors(s,t),yn.subVectors(n,t),Ja.subVectors(e,t);let a=jt.dot(jt),o=jt.dot(yn),c=jt.dot(Ja),l=yn.dot(yn),h=yn.dot(Ja),u=a*l-o*o;if(u===0)return r.set(0,0,0),null;let f=1/u,p=(l*c-o*h)*f,x=(a*h-o*c)*f;return r.set(1-p-x,x,p)}static containsPoint(e,t,n,s){return this.getBarycoord(e,t,n,s,bn)===null?!1:bn.x>=0&&bn.y>=0&&bn.x+bn.y<=1}static getInterpolation(e,t,n,s,r,a,o,c){return this.getBarycoord(e,t,n,s,bn)===null?(c.x=0,c.y=0,"z"in c&&(c.z=0),"w"in c&&(c.w=0),null):(c.setScalar(0),c.addScaledVector(r,bn.x),c.addScaledVector(a,bn.y),c.addScaledVector(o,bn.z),c)}static getInterpolatedAttribute(e,t,n,s,r,a){return ja.setScalar(0),eo.setScalar(0),to.setScalar(0),ja.fromBufferAttribute(e,t),eo.fromBufferAttribute(e,n),to.fromBufferAttribute(e,s),a.setScalar(0),a.addScaledVector(ja,r.x),a.addScaledVector(eo,r.y),a.addScaledVector(to,r.z),a}static isFrontFacing(e,t,n,s){return jt.subVectors(n,t),yn.subVectors(e,t),jt.cross(yn).dot(s)<0}set(e,t,n){return this.a.copy(e),this.b.copy(t),this.c.copy(n),this}setFromPointsAndIndices(e,t,n,s){return this.a.copy(e[t]),this.b.copy(e[n]),this.c.copy(e[s]),this}setFromAttributeAndIndices(e,t,n,s){return this.a.fromBufferAttribute(e,t),this.b.fromBufferAttribute(e,n),this.c.fromBufferAttribute(e,s),this}clone(){return new this.constructor().copy(this)}copy(e){return this.a.copy(e.a),this.b.copy(e.b),this.c.copy(e.c),this}getArea(){return jt.subVectors(this.c,this.b),yn.subVectors(this.a,this.b),jt.cross(yn).length()*.5}getMidpoint(e){return e.addVectors(this.a,this.b).add(this.c).multiplyScalar(1/3)}getNormal(e){return i.getNormal(this.a,this.b,this.c,e)}getPlane(e){return e.setFromCoplanarPoints(this.a,this.b,this.c)}getBarycoord(e,t){return i.getBarycoord(e,this.a,this.b,this.c,t)}getInterpolation(e,t,n,s,r){return i.getInterpolation(e,this.a,this.b,this.c,t,n,s,r)}containsPoint(e){return i.containsPoint(e,this.a,this.b,this.c)}isFrontFacing(e){return i.isFrontFacing(this.a,this.b,this.c,e)}intersectsBox(e){return e.intersectsTriangle(this)}closestPointToPoint(e,t){let n=this.a,s=this.b,r=this.c,a,o;Ri.subVectors(s,n),Ii.subVectors(r,n),$a.subVectors(e,n);let c=Ri.dot($a),l=Ii.dot($a);if(c<=0&&l<=0)return t.copy(n);Ka.subVectors(e,s);let h=Ri.dot(Ka),u=Ii.dot(Ka);if(h>=0&&u<=h)return t.copy(s);let f=c*u-h*l;if(f<=0&&c>=0&&h<=0)return a=c/(c-h),t.copy(n).addScaledVector(Ri,a);Qa.subVectors(e,r);let p=Ri.dot(Qa),x=Ii.dot(Qa);if(x>=0&&p<=x)return t.copy(r);let _=p*l-c*x;if(_<=0&&l>=0&&x<=0)return o=l/(l-x),t.copy(n).addScaledVector(Ii,o);let m=h*x-p*u;if(m<=0&&u-h>=0&&p-x>=0)return E1.subVectors(r,s),o=(u-h)/(u-h+(p-x)),t.copy(s).addScaledVector(E1,o);let d=1/(m+_+f);return a=_*d,o=f*d,t.copy(n).addScaledVector(Ri,a).addScaledVector(Ii,o)}equals(e){return e.a.equals(this.a)&&e.b.equals(this.b)&&e.c.equals(this.c)}},Sc={aliceblue:15792383,antiquewhite:16444375,aqua:65535,aquamarine:8388564,azure:15794175,beige:16119260,bisque:16770244,black:0,blanchedalmond:16772045,blue:255,blueviolet:9055202,brown:10824234,burlywood:14596231,cadetblue:6266528,chartreuse:8388352,chocolate:13789470,coral:16744272,cornflowerblue:6591981,cornsilk:16775388,crimson:14423100,cyan:65535,darkblue:139,darkcyan:35723,darkgoldenrod:12092939,darkgray:11119017,darkgreen:25600,darkgrey:11119017,darkkhaki:12433259,darkmagenta:9109643,darkolivegreen:5597999,darkorange:16747520,darkorchid:10040012,darkred:9109504,darksalmon:15308410,darkseagreen:9419919,darkslateblue:4734347,darkslategray:3100495,darkslategrey:3100495,darkturquoise:52945,darkviolet:9699539,deeppink:16716947,deepskyblue:49151,dimgray:6908265,dimgrey:6908265,dodgerblue:2003199,firebrick:11674146,floralwhite:16775920,forestgreen:2263842,fuchsia:16711935,gainsboro:14474460,ghostwhite:16316671,gold:16766720,goldenrod:14329120,gray:8421504,green:32768,greenyellow:11403055,grey:8421504,honeydew:15794160,hotpink:16738740,indianred:13458524,indigo:4915330,ivory:16777200,khaki:15787660,lavender:15132410,lavenderblush:16773365,lawngreen:8190976,lemonchiffon:16775885,lightblue:11393254,lightcoral:15761536,lightcyan:14745599,lightgoldenrodyellow:16448210,lightgray:13882323,lightgreen:9498256,lightgrey:13882323,lightpink:16758465,lightsalmon:16752762,lightseagreen:2142890,lightskyblue:8900346,lightslategray:7833753,lightslategrey:7833753,lightsteelblue:11584734,lightyellow:16777184,lime:65280,limegreen:3329330,linen:16445670,magenta:16711935,maroon:8388608,mediumaquamarine:6737322,mediumblue:205,mediumorchid:12211667,mediumpurple:9662683,mediumseagreen:3978097,mediumslateblue:8087790,mediumspringgreen:64154,mediumturquoise:4772300,mediumvioletred:13047173,midnightblue:1644912,mintcream:16121850,mistyrose:16770273,moccasin:16770229,navajowhite:16768685,navy:128,oldlace:16643558,olive:8421376,olivedrab:7048739,orange:16753920,orangered:16729344,orchid:14315734,palegoldenrod:15657130,palegreen:10025880,paleturquoise:11529966,palevioletred:14381203,papayawhip:16773077,peachpuff:16767673,peru:13468991,pink:16761035,plum:14524637,powderblue:11591910,purple:8388736,rebeccapurple:6697881,red:16711680,rosybrown:12357519,royalblue:4286945,saddlebrown:9127187,salmon:16416882,sandybrown:16032864,seagreen:3050327,seashell:16774638,sienna:10506797,silver:12632256,skyblue:8900331,slateblue:6970061,slategray:7372944,slategrey:7372944,snow:16775930,springgreen:65407,steelblue:4620980,tan:13808780,teal:32896,thistle:14204888,tomato:16737095,turquoise:4251856,violet:15631086,wheat:16113331,white:16777215,whitesmoke:16119285,yellow:16776960,yellowgreen:10145074},zn={h:0,s:0,l:0},Ys={h:0,s:0,l:0};function no(i,e,t){return t<0&&(t+=1),t>1&&(t-=1),t<1/6?i+(e-i)*6*t:t<1/2?e:t<2/3?i+(e-i)*6*(2/3-t):i}var Ze=class{constructor(e,t,n){return this.isColor=!0,this.r=1,this.g=1,this.b=1,this.set(e,t,n)}set(e,t,n){if(t===void 0&&n===void 0){let s=e;s&&s.isColor?this.copy(s):typeof s=="number"?this.setHex(s):typeof s=="string"&&this.setStyle(s)}else this.setRGB(e,t,n);return this}setScalar(e){return this.r=e,this.g=e,this.b=e,this}setHex(e,t=Rt){return e=Math.floor(e),this.r=(e>>16&255)/255,this.g=(e>>8&255)/255,this.b=(e&255)/255,Xe.colorSpaceToWorking(this,t),this}setRGB(e,t,n,s=Xe.workingColorSpace){return this.r=e,this.g=t,this.b=n,Xe.colorSpaceToWorking(this,s),this}setHSL(e,t,n,s=Xe.workingColorSpace){if(e=Po(e,1),t=He(t,0,1),n=He(n,0,1),t===0)this.r=this.g=this.b=n;else{let r=n<=.5?n*(1+t):n+t-n*t,a=2*n-r;this.r=no(a,r,e+1/3),this.g=no(a,r,e),this.b=no(a,r,e-1/3)}return Xe.colorSpaceToWorking(this,s),this}setStyle(e,t=Rt){function n(r){r!==void 0&&parseFloat(r)<1&&Ie("Color: Alpha component of "+e+" will be ignored.")}let s;if(s=/^(\w+)\(([^\)]*)\)/.exec(e)){let r,a=s[1],o=s[2];switch(a){case"rgb":case"rgba":if(r=/^\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(o))return n(r[4]),this.setRGB(Math.min(255,parseInt(r[1],10))/255,Math.min(255,parseInt(r[2],10))/255,Math.min(255,parseInt(r[3],10))/255,t);if(r=/^\s*(\d+)\%\s*,\s*(\d+)\%\s*,\s*(\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(o))return n(r[4]),this.setRGB(Math.min(100,parseInt(r[1],10))/100,Math.min(100,parseInt(r[2],10))/100,Math.min(100,parseInt(r[3],10))/100,t);break;case"hsl":case"hsla":if(r=/^\s*(\d*\.?\d+)\s*,\s*(\d*\.?\d+)\%\s*,\s*(\d*\.?\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(o))return n(r[4]),this.setHSL(parseFloat(r[1])/360,parseFloat(r[2])/100,parseFloat(r[3])/100,t);break;default:Ie("Color: Unknown color model "+e)}}else if(s=/^\#([A-Fa-f\d]+)$/.exec(e)){let r=s[1],a=r.length;if(a===3)return this.setRGB(parseInt(r.charAt(0),16)/15,parseInt(r.charAt(1),16)/15,parseInt(r.charAt(2),16)/15,t);if(a===6)return this.setHex(parseInt(r,16),t);Ie("Color: Invalid hex color "+e)}else if(e&&e.length>0)return this.setColorName(e,t);return this}setColorName(e,t=Rt){let n=Sc[e.toLowerCase()];return n!==void 0?this.setHex(n,t):Ie("Color: Unknown color "+e),this}clone(){return new this.constructor(this.r,this.g,this.b)}copy(e){return this.r=e.r,this.g=e.g,this.b=e.b,this}copySRGBToLinear(e){return this.r=Mn(e.r),this.g=Mn(e.g),this.b=Mn(e.b),this}copyLinearToSRGB(e){return this.r=Fi(e.r),this.g=Fi(e.g),this.b=Fi(e.b),this}convertSRGBToLinear(){return this.copySRGBToLinear(this),this}convertLinearToSRGB(){return this.copyLinearToSRGB(this),this}getHex(e=Rt){return Xe.workingToColorSpace(Mt.copy(this),e),Math.round(He(Mt.r*255,0,255))*65536+Math.round(He(Mt.g*255,0,255))*256+Math.round(He(Mt.b*255,0,255))}getHexString(e=Rt){return("000000"+this.getHex(e).toString(16)).slice(-6)}getHSL(e,t=Xe.workingColorSpace){Xe.workingToColorSpace(Mt.copy(this),t);let n=Mt.r,s=Mt.g,r=Mt.b,a=Math.max(n,s,r),o=Math.min(n,s,r),c,l,h=(o+a)/2;if(o===a)c=0,l=0;else{let u=a-o;switch(l=h<=.5?u/(a+o):u/(2-a-o),a){case n:c=(s-r)/u+(s<r?6:0);break;case s:c=(r-n)/u+2;break;case r:c=(n-s)/u+4;break}c/=6}return e.h=c,e.s=l,e.l=h,e}getRGB(e,t=Xe.workingColorSpace){return Xe.workingToColorSpace(Mt.copy(this),t),e.r=Mt.r,e.g=Mt.g,e.b=Mt.b,e}getStyle(e=Rt){Xe.workingToColorSpace(Mt.copy(this),e);let t=Mt.r,n=Mt.g,s=Mt.b;return e!==Rt?`color(${e} ${t.toFixed(3)} ${n.toFixed(3)} ${s.toFixed(3)})`:`rgb(${Math.round(t*255)},${Math.round(n*255)},${Math.round(s*255)})`}offsetHSL(e,t,n){return this.getHSL(zn),this.setHSL(zn.h+e,zn.s+t,zn.l+n)}add(e){return this.r+=e.r,this.g+=e.g,this.b+=e.b,this}addColors(e,t){return this.r=e.r+t.r,this.g=e.g+t.g,this.b=e.b+t.b,this}addScalar(e){return this.r+=e,this.g+=e,this.b+=e,this}sub(e){return this.r=Math.max(0,this.r-e.r),this.g=Math.max(0,this.g-e.g),this.b=Math.max(0,this.b-e.b),this}multiply(e){return this.r*=e.r,this.g*=e.g,this.b*=e.b,this}multiplyScalar(e){return this.r*=e,this.g*=e,this.b*=e,this}lerp(e,t){return this.r+=(e.r-this.r)*t,this.g+=(e.g-this.g)*t,this.b+=(e.b-this.b)*t,this}lerpColors(e,t,n){return this.r=e.r+(t.r-e.r)*n,this.g=e.g+(t.g-e.g)*n,this.b=e.b+(t.b-e.b)*n,this}lerpHSL(e,t){this.getHSL(zn),e.getHSL(Ys);let n=os(zn.h,Ys.h,t),s=os(zn.s,Ys.s,t),r=os(zn.l,Ys.l,t);return this.setHSL(n,s,r),this}setFromVector3(e){return this.r=e.x,this.g=e.y,this.b=e.z,this}applyMatrix3(e){let t=this.r,n=this.g,s=this.b,r=e.elements;return this.r=r[0]*t+r[3]*n+r[6]*s,this.g=r[1]*t+r[4]*n+r[7]*s,this.b=r[2]*t+r[5]*n+r[8]*s,this}equals(e){return e.r===this.r&&e.g===this.g&&e.b===this.b}fromArray(e,t=0){return this.r=e[t],this.g=e[t+1],this.b=e[t+2],this}toArray(e=[],t=0){return e[t]=this.r,e[t+1]=this.g,e[t+2]=this.b,e}fromBufferAttribute(e,t){return this.r=e.getX(t),this.g=e.getY(t),this.b=e.getZ(t),this}toJSON(){return this.getHex()}*[Symbol.iterator](){yield this.r,yield this.g,yield this.b}},Mt=new Ze;Ze.NAMES=Sc;var r0=0,ai=class extends Tn{constructor(){super(),this.isMaterial=!0,Object.defineProperty(this,"id",{value:r0++}),this.uuid=$i(),this.name="",this.type="Material",this.blending=ii,this.side=Sn,this.vertexColors=!1,this.opacity=1,this.transparent=!1,this.alphaHash=!1,this.blendSrc=ar,this.blendDst=or,this.blendEquation=Gn,this.blendSrcAlpha=null,this.blendDstAlpha=null,this.blendEquationAlpha=null,this.blendColor=new Ze(0,0,0),this.blendAlpha=0,this.depthFunc=si,this.depthTest=!0,this.depthWrite=!0,this.stencilWriteMask=255,this.stencilFunc=lo,this.stencilRef=0,this.stencilFuncMask=255,this.stencilFail=ti,this.stencilZFail=ti,this.stencilZPass=ti,this.stencilWrite=!1,this.clippingPlanes=null,this.clipIntersection=!1,this.clipShadows=!1,this.shadowSide=null,this.colorWrite=!0,this.precision=null,this.polygonOffset=!1,this.polygonOffsetFactor=0,this.polygonOffsetUnits=0,this.dithering=!1,this.alphaToCoverage=!1,this.premultipliedAlpha=!1,this.forceSinglePass=!1,this.allowOverride=!0,this.visible=!0,this.toneMapped=!0,this.userData={},this.version=0,this._alphaTest=0}get alphaTest(){return this._alphaTest}set alphaTest(e){this._alphaTest>0!=e>0&&this.version++,this._alphaTest=e}onBeforeRender(){}onBeforeCompile(){}customProgramCacheKey(){return this.onBeforeCompile.toString()}setValues(e){if(e!==void 0)for(let t in e){let n=e[t];if(n===void 0){Ie(`Material: parameter '${t}' has value of undefined.`);continue}let s=this[t];if(s===void 0){Ie(`Material: '${t}' is not a property of THREE.${this.type}.`);continue}s&&s.isColor?s.set(n):s&&s.isVector3&&n&&n.isVector3?s.copy(n):this[t]=n}}toJSON(e){let t=e===void 0||typeof e=="string";t&&(e={textures:{},images:{}});let n={metadata:{version:4.7,type:"Material",generator:"Material.toJSON"}};n.uuid=this.uuid,n.type=this.type,this.name!==""&&(n.name=this.name),this.color&&this.color.isColor&&(n.color=this.color.getHex()),this.roughness!==void 0&&(n.roughness=this.roughness),this.metalness!==void 0&&(n.metalness=this.metalness),this.sheen!==void 0&&(n.sheen=this.sheen),this.sheenColor&&this.sheenColor.isColor&&(n.sheenColor=this.sheenColor.getHex()),this.sheenRoughness!==void 0&&(n.sheenRoughness=this.sheenRoughness),this.emissive&&this.emissive.isColor&&(n.emissive=this.emissive.getHex()),this.emissiveIntensity!==void 0&&this.emissiveIntensity!==1&&(n.emissiveIntensity=this.emissiveIntensity),this.specular&&this.specular.isColor&&(n.specular=this.specular.getHex()),this.specularIntensity!==void 0&&(n.specularIntensity=this.specularIntensity),this.specularColor&&this.specularColor.isColor&&(n.specularColor=this.specularColor.getHex()),this.shininess!==void 0&&(n.shininess=this.shininess),this.clearcoat!==void 0&&(n.clearcoat=this.clearcoat),this.clearcoatRoughness!==void 0&&(n.clearcoatRoughness=this.clearcoatRoughness),this.clearcoatMap&&this.clearcoatMap.isTexture&&(n.clearcoatMap=this.clearcoatMap.toJSON(e).uuid),this.clearcoatRoughnessMap&&this.clearcoatRoughnessMap.isTexture&&(n.clearcoatRoughnessMap=this.clearcoatRoughnessMap.toJSON(e).uuid),this.clearcoatNormalMap&&this.clearcoatNormalMap.isTexture&&(n.clearcoatNormalMap=this.clearcoatNormalMap.toJSON(e).uuid,n.clearcoatNormalScale=this.clearcoatNormalScale.toArray()),this.sheenColorMap&&this.sheenColorMap.isTexture&&(n.sheenColorMap=this.sheenColorMap.toJSON(e).uuid),this.sheenRoughnessMap&&this.sheenRoughnessMap.isTexture&&(n.sheenRoughnessMap=this.sheenRoughnessMap.toJSON(e).uuid),this.dispersion!==void 0&&(n.dispersion=this.dispersion),this.iridescence!==void 0&&(n.iridescence=this.iridescence),this.iridescenceIOR!==void 0&&(n.iridescenceIOR=this.iridescenceIOR),this.iridescenceThicknessRange!==void 0&&(n.iridescenceThicknessRange=this.iridescenceThicknessRange),this.iridescenceMap&&this.iridescenceMap.isTexture&&(n.iridescenceMap=this.iridescenceMap.toJSON(e).uuid),this.iridescenceThicknessMap&&this.iridescenceThicknessMap.isTexture&&(n.iridescenceThicknessMap=this.iridescenceThicknessMap.toJSON(e).uuid),this.anisotropy!==void 0&&(n.anisotropy=this.anisotropy),this.anisotropyRotation!==void 0&&(n.anisotropyRotation=this.anisotropyRotation),this.anisotropyMap&&this.anisotropyMap.isTexture&&(n.anisotropyMap=this.anisotropyMap.toJSON(e).uuid),this.map&&this.map.isTexture&&(n.map=this.map.toJSON(e).uuid),this.matcap&&this.matcap.isTexture&&(n.matcap=this.matcap.toJSON(e).uuid),this.alphaMap&&this.alphaMap.isTexture&&(n.alphaMap=this.alphaMap.toJSON(e).uuid),this.lightMap&&this.lightMap.isTexture&&(n.lightMap=this.lightMap.toJSON(e).uuid,n.lightMapIntensity=this.lightMapIntensity),this.aoMap&&this.aoMap.isTexture&&(n.aoMap=this.aoMap.toJSON(e).uuid,n.aoMapIntensity=this.aoMapIntensity),this.bumpMap&&this.bumpMap.isTexture&&(n.bumpMap=this.bumpMap.toJSON(e).uuid,n.bumpScale=this.bumpScale),this.normalMap&&this.normalMap.isTexture&&(n.normalMap=this.normalMap.toJSON(e).uuid,n.normalMapType=this.normalMapType,n.normalScale=this.normalScale.toArray()),this.displacementMap&&this.displacementMap.isTexture&&(n.displacementMap=this.displacementMap.toJSON(e).uuid,n.displacementScale=this.displacementScale,n.displacementBias=this.displacementBias),this.roughnessMap&&this.roughnessMap.isTexture&&(n.roughnessMap=this.roughnessMap.toJSON(e).uuid),this.metalnessMap&&this.metalnessMap.isTexture&&(n.metalnessMap=this.metalnessMap.toJSON(e).uuid),this.emissiveMap&&this.emissiveMap.isTexture&&(n.emissiveMap=this.emissiveMap.toJSON(e).uuid),this.specularMap&&this.specularMap.isTexture&&(n.specularMap=this.specularMap.toJSON(e).uuid),this.specularIntensityMap&&this.specularIntensityMap.isTexture&&(n.specularIntensityMap=this.specularIntensityMap.toJSON(e).uuid),this.specularColorMap&&this.specularColorMap.isTexture&&(n.specularColorMap=this.specularColorMap.toJSON(e).uuid),this.envMap&&this.envMap.isTexture&&(n.envMap=this.envMap.toJSON(e).uuid,this.combine!==void 0&&(n.combine=this.combine)),this.envMapRotation!==void 0&&(n.envMapRotation=this.envMapRotation.toArray()),this.envMapIntensity!==void 0&&(n.envMapIntensity=this.envMapIntensity),this.reflectivity!==void 0&&(n.reflectivity=this.reflectivity),this.refractionRatio!==void 0&&(n.refractionRatio=this.refractionRatio),this.gradientMap&&this.gradientMap.isTexture&&(n.gradientMap=this.gradientMap.toJSON(e).uuid),this.transmission!==void 0&&(n.transmission=this.transmission),this.transmissionMap&&this.transmissionMap.isTexture&&(n.transmissionMap=this.transmissionMap.toJSON(e).uuid),this.thickness!==void 0&&(n.thickness=this.thickness),this.thicknessMap&&this.thicknessMap.isTexture&&(n.thicknessMap=this.thicknessMap.toJSON(e).uuid),this.attenuationDistance!==void 0&&this.attenuationDistance!==1/0&&(n.attenuationDistance=this.attenuationDistance),this.attenuationColor!==void 0&&(n.attenuationColor=this.attenuationColor.getHex()),this.size!==void 0&&(n.size=this.size),this.shadowSide!==null&&(n.shadowSide=this.shadowSide),this.sizeAttenuation!==void 0&&(n.sizeAttenuation=this.sizeAttenuation),this.blending!==ii&&(n.blending=this.blending),this.side!==Sn&&(n.side=this.side),this.vertexColors===!0&&(n.vertexColors=!0),this.opacity<1&&(n.opacity=this.opacity),this.transparent===!0&&(n.transparent=!0),this.blendSrc!==ar&&(n.blendSrc=this.blendSrc),this.blendDst!==or&&(n.blendDst=this.blendDst),this.blendEquation!==Gn&&(n.blendEquation=this.blendEquation),this.blendSrcAlpha!==null&&(n.blendSrcAlpha=this.blendSrcAlpha),this.blendDstAlpha!==null&&(n.blendDstAlpha=this.blendDstAlpha),this.blendEquationAlpha!==null&&(n.blendEquationAlpha=this.blendEquationAlpha),this.blendColor&&this.blendColor.isColor&&(n.blendColor=this.blendColor.getHex()),this.blendAlpha!==0&&(n.blendAlpha=this.blendAlpha),this.depthFunc!==si&&(n.depthFunc=this.depthFunc),this.depthTest===!1&&(n.depthTest=this.depthTest),this.depthWrite===!1&&(n.depthWrite=this.depthWrite),this.colorWrite===!1&&(n.colorWrite=this.colorWrite),this.stencilWriteMask!==255&&(n.stencilWriteMask=this.stencilWriteMask),this.stencilFunc!==lo&&(n.stencilFunc=this.stencilFunc),this.stencilRef!==0&&(n.stencilRef=this.stencilRef),this.stencilFuncMask!==255&&(n.stencilFuncMask=this.stencilFuncMask),this.stencilFail!==ti&&(n.stencilFail=this.stencilFail),this.stencilZFail!==ti&&(n.stencilZFail=this.stencilZFail),this.stencilZPass!==ti&&(n.stencilZPass=this.stencilZPass),this.stencilWrite===!0&&(n.stencilWrite=this.stencilWrite),this.rotation!==void 0&&this.rotation!==0&&(n.rotation=this.rotation),this.polygonOffset===!0&&(n.polygonOffset=!0),this.polygonOffsetFactor!==0&&(n.polygonOffsetFactor=this.polygonOffsetFactor),this.polygonOffsetUnits!==0&&(n.polygonOffsetUnits=this.polygonOffsetUnits),this.linewidth!==void 0&&this.linewidth!==1&&(n.linewidth=this.linewidth),this.dashSize!==void 0&&(n.dashSize=this.dashSize),this.gapSize!==void 0&&(n.gapSize=this.gapSize),this.scale!==void 0&&(n.scale=this.scale),this.dithering===!0&&(n.dithering=!0),this.alphaTest>0&&(n.alphaTest=this.alphaTest),this.alphaHash===!0&&(n.alphaHash=!0),this.alphaToCoverage===!0&&(n.alphaToCoverage=!0),this.premultipliedAlpha===!0&&(n.premultipliedAlpha=!0),this.forceSinglePass===!0&&(n.forceSinglePass=!0),this.wireframe===!0&&(n.wireframe=!0),this.wireframeLinewidth>1&&(n.wireframeLinewidth=this.wireframeLinewidth),this.wireframeLinecap!=="round"&&(n.wireframeLinecap=this.wireframeLinecap),this.wireframeLinejoin!=="round"&&(n.wireframeLinejoin=this.wireframeLinejoin),this.flatShading===!0&&(n.flatShading=!0),this.visible===!1&&(n.visible=!1),this.toneMapped===!1&&(n.toneMapped=!1),this.fog===!1&&(n.fog=!1),Object.keys(this.userData).length>0&&(n.userData=this.userData);function s(r){let a=[];for(let o in r){let c=r[o];delete c.metadata,a.push(c)}return a}if(t){let r=s(e.textures),a=s(e.images);r.length>0&&(n.textures=r),a.length>0&&(n.images=a)}return n}clone(){return new this.constructor().copy(this)}copy(e){this.name=e.name,this.blending=e.blending,this.side=e.side,this.vertexColors=e.vertexColors,this.opacity=e.opacity,this.transparent=e.transparent,this.blendSrc=e.blendSrc,this.blendDst=e.blendDst,this.blendEquation=e.blendEquation,this.blendSrcAlpha=e.blendSrcAlpha,this.blendDstAlpha=e.blendDstAlpha,this.blendEquationAlpha=e.blendEquationAlpha,this.blendColor.copy(e.blendColor),this.blendAlpha=e.blendAlpha,this.depthFunc=e.depthFunc,this.depthTest=e.depthTest,this.depthWrite=e.depthWrite,this.stencilWriteMask=e.stencilWriteMask,this.stencilFunc=e.stencilFunc,this.stencilRef=e.stencilRef,this.stencilFuncMask=e.stencilFuncMask,this.stencilFail=e.stencilFail,this.stencilZFail=e.stencilZFail,this.stencilZPass=e.stencilZPass,this.stencilWrite=e.stencilWrite;let t=e.clippingPlanes,n=null;if(t!==null){let s=t.length;n=new Array(s);for(let r=0;r!==s;++r)n[r]=t[r].clone()}return this.clippingPlanes=n,this.clipIntersection=e.clipIntersection,this.clipShadows=e.clipShadows,this.shadowSide=e.shadowSide,this.colorWrite=e.colorWrite,this.precision=e.precision,this.polygonOffset=e.polygonOffset,this.polygonOffsetFactor=e.polygonOffsetFactor,this.polygonOffsetUnits=e.polygonOffsetUnits,this.dithering=e.dithering,this.alphaTest=e.alphaTest,this.alphaHash=e.alphaHash,this.alphaToCoverage=e.alphaToCoverage,this.premultipliedAlpha=e.premultipliedAlpha,this.forceSinglePass=e.forceSinglePass,this.visible=e.visible,this.toneMapped=e.toneMapped,this.userData=JSON.parse(JSON.stringify(e.userData)),this}dispose(){this.dispatchEvent({type:"dispose"})}set needsUpdate(e){e===!0&&this.version++}},fs=class extends ai{constructor(e){super(),this.isMeshBasicMaterial=!0,this.type="MeshBasicMaterial",this.color=new Ze(16777215),this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.specularMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new ln,this.combine=_o,this.reflectivity=1,this.refractionRatio=.98,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap="round",this.wireframeLinejoin="round",this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.lightMap=e.lightMap,this.lightMapIntensity=e.lightMapIntensity,this.aoMap=e.aoMap,this.aoMapIntensity=e.aoMapIntensity,this.specularMap=e.specularMap,this.alphaMap=e.alphaMap,this.envMap=e.envMap,this.envMapRotation.copy(e.envMapRotation),this.combine=e.combine,this.reflectivity=e.reflectivity,this.refractionRatio=e.refractionRatio,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.wireframeLinecap=e.wireframeLinecap,this.wireframeLinejoin=e.wireframeLinejoin,this.fog=e.fog,this}};var pt=new F,Zs=new Ye,a0=0,ft=class{constructor(e,t,n=!1){if(Array.isArray(e))throw new TypeError("THREE.BufferAttribute: array should be a Typed Array.");this.isBufferAttribute=!0,Object.defineProperty(this,"id",{value:a0++}),this.name="",this.array=e,this.itemSize=t,this.count=e!==void 0?e.length/t:0,this.normalized=n,this.usage=ho,this.updateRanges=[],this.gpuType=Ot,this.version=0}onUploadCallback(){}set needsUpdate(e){e===!0&&this.version++}setUsage(e){return this.usage=e,this}addUpdateRange(e,t){this.updateRanges.push({start:e,count:t})}clearUpdateRanges(){this.updateRanges.length=0}copy(e){return this.name=e.name,this.array=new e.array.constructor(e.array),this.itemSize=e.itemSize,this.count=e.count,this.normalized=e.normalized,this.usage=e.usage,this.gpuType=e.gpuType,this}copyAt(e,t,n){e*=this.itemSize,n*=t.itemSize;for(let s=0,r=this.itemSize;s<r;s++)this.array[e+s]=t.array[n+s];return this}copyArray(e){return this.array.set(e),this}applyMatrix3(e){if(this.itemSize===2)for(let t=0,n=this.count;t<n;t++)Zs.fromBufferAttribute(this,t),Zs.applyMatrix3(e),this.setXY(t,Zs.x,Zs.y);else if(this.itemSize===3)for(let t=0,n=this.count;t<n;t++)pt.fromBufferAttribute(this,t),pt.applyMatrix3(e),this.setXYZ(t,pt.x,pt.y,pt.z);return this}applyMatrix4(e){for(let t=0,n=this.count;t<n;t++)pt.fromBufferAttribute(this,t),pt.applyMatrix4(e),this.setXYZ(t,pt.x,pt.y,pt.z);return this}applyNormalMatrix(e){for(let t=0,n=this.count;t<n;t++)pt.fromBufferAttribute(this,t),pt.applyNormalMatrix(e),this.setXYZ(t,pt.x,pt.y,pt.z);return this}transformDirection(e){for(let t=0,n=this.count;t<n;t++)pt.fromBufferAttribute(this,t),pt.transformDirection(e),this.setXYZ(t,pt.x,pt.y,pt.z);return this}set(e,t=0){return this.array.set(e,t),this}getComponent(e,t){let n=this.array[e*this.itemSize+t];return this.normalized&&(n=Ni(n,this.array)),n}setComponent(e,t,n){return this.normalized&&(n=Ct(n,this.array)),this.array[e*this.itemSize+t]=n,this}getX(e){let t=this.array[e*this.itemSize];return this.normalized&&(t=Ni(t,this.array)),t}setX(e,t){return this.normalized&&(t=Ct(t,this.array)),this.array[e*this.itemSize]=t,this}getY(e){let t=this.array[e*this.itemSize+1];return this.normalized&&(t=Ni(t,this.array)),t}setY(e,t){return this.normalized&&(t=Ct(t,this.array)),this.array[e*this.itemSize+1]=t,this}getZ(e){let t=this.array[e*this.itemSize+2];return this.normalized&&(t=Ni(t,this.array)),t}setZ(e,t){return this.normalized&&(t=Ct(t,this.array)),this.array[e*this.itemSize+2]=t,this}getW(e){let t=this.array[e*this.itemSize+3];return this.normalized&&(t=Ni(t,this.array)),t}setW(e,t){return this.normalized&&(t=Ct(t,this.array)),this.array[e*this.itemSize+3]=t,this}setXY(e,t,n){return e*=this.itemSize,this.normalized&&(t=Ct(t,this.array),n=Ct(n,this.array)),this.array[e+0]=t,this.array[e+1]=n,this}setXYZ(e,t,n,s){return e*=this.itemSize,this.normalized&&(t=Ct(t,this.array),n=Ct(n,this.array),s=Ct(s,this.array)),this.array[e+0]=t,this.array[e+1]=n,this.array[e+2]=s,this}setXYZW(e,t,n,s,r){return e*=this.itemSize,this.normalized&&(t=Ct(t,this.array),n=Ct(n,this.array),s=Ct(s,this.array),r=Ct(r,this.array)),this.array[e+0]=t,this.array[e+1]=n,this.array[e+2]=s,this.array[e+3]=r,this}onUpload(e){return this.onUploadCallback=e,this}clone(){return new this.constructor(this.array,this.itemSize).copy(this)}toJSON(){let e={itemSize:this.itemSize,type:this.array.constructor.name,array:Array.from(this.array),normalized:this.normalized};return this.name!==""&&(e.name=this.name),this.usage!==ho&&(e.usage=this.usage),e}};var ps=class extends ft{constructor(e,t,n){super(new Uint16Array(e),t,n)}};var ms=class extends ft{constructor(e,t,n){super(new Uint32Array(e),t,n)}};var an=class extends ft{constructor(e,t,n){super(new Float32Array(e),t,n)}},o0=0,Yt=new ht,io=new Zt,Pi=new F,kt=new Hn,rs=new Hn,gt=new F,Gt=class i extends Tn{constructor(){super(),this.isBufferGeometry=!0,Object.defineProperty(this,"id",{value:o0++}),this.uuid=$i(),this.name="",this.type="BufferGeometry",this.index=null,this.indirect=null,this.attributes={},this.morphAttributes={},this.morphTargetsRelative=!1,this.groups=[],this.boundingBox=null,this.boundingSphere=null,this.drawRange={start:0,count:1/0},this.userData={}}getIndex(){return this.index}setIndex(e){return Array.isArray(e)?this.index=new(Ro(e)?ms:ps)(e,1):this.index=e,this}setIndirect(e){return this.indirect=e,this}getIndirect(){return this.indirect}getAttribute(e){return this.attributes[e]}setAttribute(e,t){return this.attributes[e]=t,this}deleteAttribute(e){return delete this.attributes[e],this}hasAttribute(e){return this.attributes[e]!==void 0}addGroup(e,t,n=0){this.groups.push({start:e,count:t,materialIndex:n})}clearGroups(){this.groups=[]}setDrawRange(e,t){this.drawRange.start=e,this.drawRange.count=t}applyMatrix4(e){let t=this.attributes.position;t!==void 0&&(t.applyMatrix4(e),t.needsUpdate=!0);let n=this.attributes.normal;if(n!==void 0){let r=new Ue().getNormalMatrix(e);n.applyNormalMatrix(r),n.needsUpdate=!0}let s=this.attributes.tangent;return s!==void 0&&(s.transformDirection(e),s.needsUpdate=!0),this.boundingBox!==null&&this.computeBoundingBox(),this.boundingSphere!==null&&this.computeBoundingSphere(),this}applyQuaternion(e){return Yt.makeRotationFromQuaternion(e),this.applyMatrix4(Yt),this}rotateX(e){return Yt.makeRotationX(e),this.applyMatrix4(Yt),this}rotateY(e){return Yt.makeRotationY(e),this.applyMatrix4(Yt),this}rotateZ(e){return Yt.makeRotationZ(e),this.applyMatrix4(Yt),this}translate(e,t,n){return Yt.makeTranslation(e,t,n),this.applyMatrix4(Yt),this}scale(e,t,n){return Yt.makeScale(e,t,n),this.applyMatrix4(Yt),this}lookAt(e){return io.lookAt(e),io.updateMatrix(),this.applyMatrix4(io.matrix),this}center(){return this.computeBoundingBox(),this.boundingBox.getCenter(Pi).negate(),this.translate(Pi.x,Pi.y,Pi.z),this}setFromPoints(e){let t=this.getAttribute("position");if(t===void 0){let n=[];for(let s=0,r=e.length;s<r;s++){let a=e[s];n.push(a.x,a.y,a.z||0)}this.setAttribute("position",new an(n,3))}else{let n=Math.min(e.length,t.count);for(let s=0;s<n;s++){let r=e[s];t.setXYZ(s,r.x,r.y,r.z||0)}e.length>t.count&&Ie("BufferGeometry: Buffer size too small for points data. Use .dispose() and create a new geometry."),t.needsUpdate=!0}return this}computeBoundingBox(){this.boundingBox===null&&(this.boundingBox=new Hn);let e=this.attributes.position,t=this.morphAttributes.position;if(e&&e.isGLBufferAttribute){Be("BufferGeometry.computeBoundingBox(): GLBufferAttribute requires a manual bounding box.",this),this.boundingBox.set(new F(-1/0,-1/0,-1/0),new F(1/0,1/0,1/0));return}if(e!==void 0){if(this.boundingBox.setFromBufferAttribute(e),t)for(let n=0,s=t.length;n<s;n++){let r=t[n];kt.setFromBufferAttribute(r),this.morphTargetsRelative?(gt.addVectors(this.boundingBox.min,kt.min),this.boundingBox.expandByPoint(gt),gt.addVectors(this.boundingBox.max,kt.max),this.boundingBox.expandByPoint(gt)):(this.boundingBox.expandByPoint(kt.min),this.boundingBox.expandByPoint(kt.max))}}else this.boundingBox.makeEmpty();(isNaN(this.boundingBox.min.x)||isNaN(this.boundingBox.min.y)||isNaN(this.boundingBox.min.z))&&Be('BufferGeometry.computeBoundingBox(): Computed min/max have NaN values. The "position" attribute is likely to have NaN values.',this)}computeBoundingSphere(){this.boundingSphere===null&&(this.boundingSphere=new cn);let e=this.attributes.position,t=this.morphAttributes.position;if(e&&e.isGLBufferAttribute){Be("BufferGeometry.computeBoundingSphere(): GLBufferAttribute requires a manual bounding sphere.",this),this.boundingSphere.set(new F,1/0);return}if(e){let n=this.boundingSphere.center;if(kt.setFromBufferAttribute(e),t)for(let r=0,a=t.length;r<a;r++){let o=t[r];rs.setFromBufferAttribute(o),this.morphTargetsRelative?(gt.addVectors(kt.min,rs.min),kt.expandByPoint(gt),gt.addVectors(kt.max,rs.max),kt.expandByPoint(gt)):(kt.expandByPoint(rs.min),kt.expandByPoint(rs.max))}kt.getCenter(n);let s=0;for(let r=0,a=e.count;r<a;r++)gt.fromBufferAttribute(e,r),s=Math.max(s,n.distanceToSquared(gt));if(t)for(let r=0,a=t.length;r<a;r++){let o=t[r],c=this.morphTargetsRelative;for(let l=0,h=o.count;l<h;l++)gt.fromBufferAttribute(o,l),c&&(Pi.fromBufferAttribute(e,l),gt.add(Pi)),s=Math.max(s,n.distanceToSquared(gt))}this.boundingSphere.radius=Math.sqrt(s),isNaN(this.boundingSphere.radius)&&Be('BufferGeometry.computeBoundingSphere(): Computed radius is NaN. The "position" attribute is likely to have NaN values.',this)}}computeTangents(){let e=this.index,t=this.attributes;if(e===null||t.position===void 0||t.normal===void 0||t.uv===void 0){Be("BufferGeometry: .computeTangents() failed. Missing required attributes (index, position, normal or uv)");return}let n=t.position,s=t.normal,r=t.uv;this.hasAttribute("tangent")===!1&&this.setAttribute("tangent",new ft(new Float32Array(4*n.count),4));let a=this.getAttribute("tangent"),o=[],c=[];for(let B=0;B<n.count;B++)o[B]=new F,c[B]=new F;let l=new F,h=new F,u=new F,f=new Ye,p=new Ye,x=new Ye,_=new F,m=new F;function d(B,b,y){l.fromBufferAttribute(n,B),h.fromBufferAttribute(n,b),u.fromBufferAttribute(n,y),f.fromBufferAttribute(r,B),p.fromBufferAttribute(r,b),x.fromBufferAttribute(r,y),h.sub(l),u.sub(l),p.sub(f),x.sub(f);let P=1/(p.x*x.y-x.x*p.y);isFinite(P)&&(_.copy(h).multiplyScalar(x.y).addScaledVector(u,-p.y).multiplyScalar(P),m.copy(u).multiplyScalar(p.x).addScaledVector(h,-x.x).multiplyScalar(P),o[B].add(_),o[b].add(_),o[y].add(_),c[B].add(m),c[b].add(m),c[y].add(m))}let w=this.groups;w.length===0&&(w=[{start:0,count:e.count}]);for(let B=0,b=w.length;B<b;++B){let y=w[B],P=y.start,z=y.count;for(let k=P,H=P+z;k<H;k+=3)d(e.getX(k+0),e.getX(k+1),e.getX(k+2))}let T=new F,A=new F,R=new F,S=new F;function I(B){R.fromBufferAttribute(s,B),S.copy(R);let b=o[B];T.copy(b),T.sub(R.multiplyScalar(R.dot(b))).normalize(),A.crossVectors(S,b);let P=A.dot(c[B])<0?-1:1;a.setXYZW(B,T.x,T.y,T.z,P)}for(let B=0,b=w.length;B<b;++B){let y=w[B],P=y.start,z=y.count;for(let k=P,H=P+z;k<H;k+=3)I(e.getX(k+0)),I(e.getX(k+1)),I(e.getX(k+2))}}computeVertexNormals(){let e=this.index,t=this.getAttribute("position");if(t!==void 0){let n=this.getAttribute("normal");if(n===void 0)n=new ft(new Float32Array(t.count*3),3),this.setAttribute("normal",n);else for(let f=0,p=n.count;f<p;f++)n.setXYZ(f,0,0,0);let s=new F,r=new F,a=new F,o=new F,c=new F,l=new F,h=new F,u=new F;if(e)for(let f=0,p=e.count;f<p;f+=3){let x=e.getX(f+0),_=e.getX(f+1),m=e.getX(f+2);s.fromBufferAttribute(t,x),r.fromBufferAttribute(t,_),a.fromBufferAttribute(t,m),h.subVectors(a,r),u.subVectors(s,r),h.cross(u),o.fromBufferAttribute(n,x),c.fromBufferAttribute(n,_),l.fromBufferAttribute(n,m),o.add(h),c.add(h),l.add(h),n.setXYZ(x,o.x,o.y,o.z),n.setXYZ(_,c.x,c.y,c.z),n.setXYZ(m,l.x,l.y,l.z)}else for(let f=0,p=t.count;f<p;f+=3)s.fromBufferAttribute(t,f+0),r.fromBufferAttribute(t,f+1),a.fromBufferAttribute(t,f+2),h.subVectors(a,r),u.subVectors(s,r),h.cross(u),n.setXYZ(f+0,h.x,h.y,h.z),n.setXYZ(f+1,h.x,h.y,h.z),n.setXYZ(f+2,h.x,h.y,h.z);this.normalizeNormals(),n.needsUpdate=!0}}normalizeNormals(){let e=this.attributes.normal;for(let t=0,n=e.count;t<n;t++)gt.fromBufferAttribute(e,t),gt.normalize(),e.setXYZ(t,gt.x,gt.y,gt.z)}toNonIndexed(){function e(o,c){let l=o.array,h=o.itemSize,u=o.normalized,f=new l.constructor(c.length*h),p=0,x=0;for(let _=0,m=c.length;_<m;_++){o.isInterleavedBufferAttribute?p=c[_]*o.data.stride+o.offset:p=c[_]*h;for(let d=0;d<h;d++)f[x++]=l[p++]}return new ft(f,h,u)}if(this.index===null)return Ie("BufferGeometry.toNonIndexed(): BufferGeometry is already non-indexed."),this;let t=new i,n=this.index.array,s=this.attributes;for(let o in s){let c=s[o],l=e(c,n);t.setAttribute(o,l)}let r=this.morphAttributes;for(let o in r){let c=[],l=r[o];for(let h=0,u=l.length;h<u;h++){let f=l[h],p=e(f,n);c.push(p)}t.morphAttributes[o]=c}t.morphTargetsRelative=this.morphTargetsRelative;let a=this.groups;for(let o=0,c=a.length;o<c;o++){let l=a[o];t.addGroup(l.start,l.count,l.materialIndex)}return t}toJSON(){let e={metadata:{version:4.7,type:"BufferGeometry",generator:"BufferGeometry.toJSON"}};if(e.uuid=this.uuid,e.type=this.type,this.name!==""&&(e.name=this.name),Object.keys(this.userData).length>0&&(e.userData=this.userData),this.parameters!==void 0){let c=this.parameters;for(let l in c)c[l]!==void 0&&(e[l]=c[l]);return e}e.data={attributes:{}};let t=this.index;t!==null&&(e.data.index={type:t.array.constructor.name,array:Array.prototype.slice.call(t.array)});let n=this.attributes;for(let c in n){let l=n[c];e.data.attributes[c]=l.toJSON(e.data)}let s={},r=!1;for(let c in this.morphAttributes){let l=this.morphAttributes[c],h=[];for(let u=0,f=l.length;u<f;u++){let p=l[u];h.push(p.toJSON(e.data))}h.length>0&&(s[c]=h,r=!0)}r&&(e.data.morphAttributes=s,e.data.morphTargetsRelative=this.morphTargetsRelative);let a=this.groups;a.length>0&&(e.data.groups=JSON.parse(JSON.stringify(a)));let o=this.boundingSphere;return o!==null&&(e.data.boundingSphere=o.toJSON()),e}clone(){return new this.constructor().copy(this)}copy(e){this.index=null,this.attributes={},this.morphAttributes={},this.groups=[],this.boundingBox=null,this.boundingSphere=null;let t={};this.name=e.name;let n=e.index;n!==null&&this.setIndex(n.clone());let s=e.attributes;for(let l in s){let h=s[l];this.setAttribute(l,h.clone(t))}let r=e.morphAttributes;for(let l in r){let h=[],u=r[l];for(let f=0,p=u.length;f<p;f++)h.push(u[f].clone(t));this.morphAttributes[l]=h}this.morphTargetsRelative=e.morphTargetsRelative;let a=e.groups;for(let l=0,h=a.length;l<h;l++){let u=a[l];this.addGroup(u.start,u.count,u.materialIndex)}let o=e.boundingBox;o!==null&&(this.boundingBox=o.clone());let c=e.boundingSphere;return c!==null&&(this.boundingSphere=c.clone()),this.drawRange.start=e.drawRange.start,this.drawRange.count=e.drawRange.count,this.userData=e.userData,this}dispose(){this.dispatchEvent({type:"dispose"})}},C1=new ht,jn=new pr,Js=new cn,R1=new F,$s=new F,Ks=new F,Qs=new F,so=new F,js=new F,I1=new F,er=new F,yt=class extends Zt{constructor(e=new Gt,t=new fs){super(),this.isMesh=!0,this.type="Mesh",this.geometry=e,this.material=t,this.morphTargetDictionary=void 0,this.morphTargetInfluences=void 0,this.count=1,this.updateMorphTargets()}copy(e,t){return super.copy(e,t),e.morphTargetInfluences!==void 0&&(this.morphTargetInfluences=e.morphTargetInfluences.slice()),e.morphTargetDictionary!==void 0&&(this.morphTargetDictionary=Object.assign({},e.morphTargetDictionary)),this.material=Array.isArray(e.material)?e.material.slice():e.material,this.geometry=e.geometry,this}updateMorphTargets(){let t=this.geometry.morphAttributes,n=Object.keys(t);if(n.length>0){let s=t[n[0]];if(s!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let r=0,a=s.length;r<a;r++){let o=s[r].name||String(r);this.morphTargetInfluences.push(0),this.morphTargetDictionary[o]=r}}}}getVertexPosition(e,t){let n=this.geometry,s=n.attributes.position,r=n.morphAttributes.position,a=n.morphTargetsRelative;t.fromBufferAttribute(s,e);let o=this.morphTargetInfluences;if(r&&o){js.set(0,0,0);for(let c=0,l=r.length;c<l;c++){let h=o[c],u=r[c];h!==0&&(so.fromBufferAttribute(u,e),a?js.addScaledVector(so,h):js.addScaledVector(so.sub(t),h))}t.add(js)}return t}raycast(e,t){let n=this.geometry,s=this.material,r=this.matrixWorld;s!==void 0&&(n.boundingSphere===null&&n.computeBoundingSphere(),Js.copy(n.boundingSphere),Js.applyMatrix4(r),jn.copy(e.ray).recast(e.near),!(Js.containsPoint(jn.origin)===!1&&(jn.intersectSphere(Js,R1)===null||jn.origin.distanceToSquared(R1)>(e.far-e.near)**2))&&(C1.copy(r).invert(),jn.copy(e.ray).applyMatrix4(C1),!(n.boundingBox!==null&&jn.intersectsBox(n.boundingBox)===!1)&&this._computeIntersections(e,t,jn)))}_computeIntersections(e,t,n){let s,r=this.geometry,a=this.material,o=r.index,c=r.attributes.position,l=r.attributes.uv,h=r.attributes.uv1,u=r.attributes.normal,f=r.groups,p=r.drawRange;if(o!==null)if(Array.isArray(a))for(let x=0,_=f.length;x<_;x++){let m=f[x],d=a[m.materialIndex],w=Math.max(m.start,p.start),T=Math.min(o.count,Math.min(m.start+m.count,p.start+p.count));for(let A=w,R=T;A<R;A+=3){let S=o.getX(A),I=o.getX(A+1),B=o.getX(A+2);s=tr(this,d,e,n,l,h,u,S,I,B),s&&(s.faceIndex=Math.floor(A/3),s.face.materialIndex=m.materialIndex,t.push(s))}}else{let x=Math.max(0,p.start),_=Math.min(o.count,p.start+p.count);for(let m=x,d=_;m<d;m+=3){let w=o.getX(m),T=o.getX(m+1),A=o.getX(m+2);s=tr(this,a,e,n,l,h,u,w,T,A),s&&(s.faceIndex=Math.floor(m/3),t.push(s))}}else if(c!==void 0)if(Array.isArray(a))for(let x=0,_=f.length;x<_;x++){let m=f[x],d=a[m.materialIndex],w=Math.max(m.start,p.start),T=Math.min(c.count,Math.min(m.start+m.count,p.start+p.count));for(let A=w,R=T;A<R;A+=3){let S=A,I=A+1,B=A+2;s=tr(this,d,e,n,l,h,u,S,I,B),s&&(s.faceIndex=Math.floor(A/3),s.face.materialIndex=m.materialIndex,t.push(s))}}else{let x=Math.max(0,p.start),_=Math.min(c.count,p.start+p.count);for(let m=x,d=_;m<d;m+=3){let w=m,T=m+1,A=m+2;s=tr(this,a,e,n,l,h,u,w,T,A),s&&(s.faceIndex=Math.floor(m/3),t.push(s))}}}};function c0(i,e,t,n,s,r,a,o){let c;if(e.side===Lt?c=n.intersectTriangle(a,r,s,!0,o):c=n.intersectTriangle(s,r,a,e.side===Sn,o),c===null)return null;er.copy(o),er.applyMatrix4(i.matrixWorld);let l=t.ray.origin.distanceTo(er);return l<t.near||l>t.far?null:{distance:l,point:er.clone(),object:i}}function tr(i,e,t,n,s,r,a,o,c,l){i.getVertexPosition(o,$s),i.getVertexPosition(c,Ks),i.getVertexPosition(l,Qs);let h=c0(i,e,t,n,$s,Ks,Qs,I1);if(h){let u=new F;kn.getBarycoord(I1,$s,Ks,Qs,u),s&&(h.uv=kn.getInterpolatedAttribute(s,o,c,l,u,new Ye)),r&&(h.uv1=kn.getInterpolatedAttribute(r,o,c,l,u,new Ye)),a&&(h.normal=kn.getInterpolatedAttribute(a,o,c,l,u,new F),h.normal.dot(n.direction)>0&&h.normal.multiplyScalar(-1));let f={a:o,b:c,c:l,normal:new F,materialIndex:0};kn.getNormal($s,Ks,Qs,f.normal),h.face=f,h.barycoord=u}return h}var Hi=class i extends Gt{constructor(e=1,t=1,n=1,s=1,r=1,a=1){super(),this.type="BoxGeometry",this.parameters={width:e,height:t,depth:n,widthSegments:s,heightSegments:r,depthSegments:a};let o=this;s=Math.floor(s),r=Math.floor(r),a=Math.floor(a);let c=[],l=[],h=[],u=[],f=0,p=0;x("z","y","x",-1,-1,n,t,e,a,r,0),x("z","y","x",1,-1,n,t,-e,a,r,1),x("x","z","y",1,1,e,n,t,s,a,2),x("x","z","y",1,-1,e,n,-t,s,a,3),x("x","y","z",1,-1,e,t,n,s,r,4),x("x","y","z",-1,-1,e,t,-n,s,r,5),this.setIndex(c),this.setAttribute("position",new an(l,3)),this.setAttribute("normal",new an(h,3)),this.setAttribute("uv",new an(u,2));function x(_,m,d,w,T,A,R,S,I,B,b){let y=A/I,P=R/B,z=A/2,k=R/2,H=S/2,Z=I+1,q=B+1,ne=0,G=0,te=new F;for(let re=0;re<q;re++){let Me=re*P-k;for(let We=0;We<Z;We++){let $e=We*y-z;te[_]=$e*w,te[m]=Me*T,te[d]=H,l.push(te.x,te.y,te.z),te[_]=0,te[m]=0,te[d]=S>0?1:-1,h.push(te.x,te.y,te.z),u.push(We/I),u.push(1-re/B),ne+=1}}for(let re=0;re<B;re++)for(let Me=0;Me<I;Me++){let We=f+Me+Z*re,$e=f+Me+Z*(re+1),et=f+(Me+1)+Z*(re+1),tt=f+(Me+1)+Z*re;c.push(We,$e,tt),c.push($e,et,tt),G+=6}o.addGroup(p,G,b),p+=G,f+=ne}}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new i(e.width,e.height,e.depth,e.widthSegments,e.heightSegments,e.depthSegments)}};function di(i){let e={};for(let t in i){e[t]={};for(let n in i[t]){let s=i[t][n];s&&(s.isColor||s.isMatrix3||s.isMatrix4||s.isVector2||s.isVector3||s.isVector4||s.isTexture||s.isQuaternion)?s.isRenderTargetTexture?(Ie("UniformsUtils: Textures of render targets cannot be cloned via cloneUniforms() or mergeUniforms()."),e[t][n]=null):e[t][n]=s.clone():Array.isArray(s)?e[t][n]=s.slice():e[t][n]=s}}return e}function wt(i){let e={};for(let t=0;t<i.length;t++){let n=di(i[t]);for(let s in n)e[s]=n[s]}return e}function l0(i){let e=[];for(let t=0;t<i.length;t++)e.push(i[t].clone());return e}function Lo(i){let e=i.getRenderTarget();return e===null?i.outputColorSpace:e.isXRRenderTarget===!0?e.texture.colorSpace:Xe.workingColorSpace}var Tc={clone:di,merge:wt},h0=`void main() {
	gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
}`,u0=`void main() {
	gl_FragColor = vec4( 1.0, 0.0, 0.0, 1.0 );
}`,_t=class extends ai{constructor(e){super(),this.isShaderMaterial=!0,this.type="ShaderMaterial",this.defines={},this.uniforms={},this.uniformsGroups=[],this.vertexShader=h0,this.fragmentShader=u0,this.linewidth=1,this.wireframe=!1,this.wireframeLinewidth=1,this.fog=!1,this.lights=!1,this.clipping=!1,this.forceSinglePass=!0,this.extensions={clipCullDistance:!1,multiDraw:!1},this.defaultAttributeValues={color:[1,1,1],uv:[0,0],uv1:[0,0]},this.index0AttributeName=void 0,this.uniformsNeedUpdate=!1,this.glslVersion=null,e!==void 0&&this.setValues(e)}copy(e){return super.copy(e),this.fragmentShader=e.fragmentShader,this.vertexShader=e.vertexShader,this.uniforms=di(e.uniforms),this.uniformsGroups=l0(e.uniformsGroups),this.defines=Object.assign({},e.defines),this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.fog=e.fog,this.lights=e.lights,this.clipping=e.clipping,this.extensions=Object.assign({},e.extensions),this.glslVersion=e.glslVersion,this}toJSON(e){let t=super.toJSON(e);t.glslVersion=this.glslVersion,t.uniforms={};for(let s in this.uniforms){let a=this.uniforms[s].value;a&&a.isTexture?t.uniforms[s]={type:"t",value:a.toJSON(e).uuid}:a&&a.isColor?t.uniforms[s]={type:"c",value:a.getHex()}:a&&a.isVector2?t.uniforms[s]={type:"v2",value:a.toArray()}:a&&a.isVector3?t.uniforms[s]={type:"v3",value:a.toArray()}:a&&a.isVector4?t.uniforms[s]={type:"v4",value:a.toArray()}:a&&a.isMatrix3?t.uniforms[s]={type:"m3",value:a.toArray()}:a&&a.isMatrix4?t.uniforms[s]={type:"m4",value:a.toArray()}:t.uniforms[s]={value:a}}Object.keys(this.defines).length>0&&(t.defines=this.defines),t.vertexShader=this.vertexShader,t.fragmentShader=this.fragmentShader,t.lights=this.lights,t.clipping=this.clipping;let n={};for(let s in this.extensions)this.extensions[s]===!0&&(n[s]=!0);return Object.keys(n).length>0&&(t.extensions=n),t}},xs=class extends Zt{constructor(){super(),this.isCamera=!0,this.type="Camera",this.matrixWorldInverse=new ht,this.projectionMatrix=new ht,this.projectionMatrixInverse=new ht,this.coordinateSystem=en,this._reversedDepth=!1}get reversedDepth(){return this._reversedDepth}copy(e,t){return super.copy(e,t),this.matrixWorldInverse.copy(e.matrixWorldInverse),this.projectionMatrix.copy(e.projectionMatrix),this.projectionMatrixInverse.copy(e.projectionMatrixInverse),this.coordinateSystem=e.coordinateSystem,this}getWorldDirection(e){return super.getWorldDirection(e).negate()}updateMatrixWorld(e){super.updateMatrixWorld(e),this.matrixWorldInverse.copy(this.matrixWorld).invert()}updateWorldMatrix(e,t){super.updateWorldMatrix(e,t),this.matrixWorldInverse.copy(this.matrixWorld).invert()}clone(){return new this.constructor().copy(this)}},Vn=new F,P1=new Ye,L1=new Ye,Nt=class extends xs{constructor(e=50,t=1,n=.1,s=2e3){super(),this.isPerspectiveCamera=!0,this.type="PerspectiveCamera",this.fov=e,this.zoom=1,this.near=n,this.far=s,this.focus=10,this.aspect=t,this.view=null,this.filmGauge=35,this.filmOffset=0,this.updateProjectionMatrix()}copy(e,t){return super.copy(e,t),this.fov=e.fov,this.zoom=e.zoom,this.near=e.near,this.far=e.far,this.focus=e.focus,this.aspect=e.aspect,this.view=e.view===null?null:Object.assign({},e.view),this.filmGauge=e.filmGauge,this.filmOffset=e.filmOffset,this}setFocalLength(e){let t=.5*this.getFilmHeight()/e;this.fov=ki*2*Math.atan(t),this.updateProjectionMatrix()}getFocalLength(){let e=Math.tan(as*.5*this.fov);return .5*this.getFilmHeight()/e}getEffectiveFOV(){return ki*2*Math.atan(Math.tan(as*.5*this.fov)/this.zoom)}getFilmWidth(){return this.filmGauge*Math.min(this.aspect,1)}getFilmHeight(){return this.filmGauge/Math.max(this.aspect,1)}getViewBounds(e,t,n){Vn.set(-1,-1,.5).applyMatrix4(this.projectionMatrixInverse),t.set(Vn.x,Vn.y).multiplyScalar(-e/Vn.z),Vn.set(1,1,.5).applyMatrix4(this.projectionMatrixInverse),n.set(Vn.x,Vn.y).multiplyScalar(-e/Vn.z)}getViewSize(e,t){return this.getViewBounds(e,P1,L1),t.subVectors(L1,P1)}setViewOffset(e,t,n,s,r,a){this.aspect=e/t,this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=t,this.view.offsetX=n,this.view.offsetY=s,this.view.width=r,this.view.height=a,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){let e=this.near,t=e*Math.tan(as*.5*this.fov)/this.zoom,n=2*t,s=this.aspect*n,r=-.5*s,a=this.view;if(this.view!==null&&this.view.enabled){let c=a.fullWidth,l=a.fullHeight;r+=a.offsetX*s/c,t-=a.offsetY*n/l,s*=a.width/c,n*=a.height/l}let o=this.filmOffset;o!==0&&(r+=e*o/this.getFilmWidth()),this.projectionMatrix.makePerspective(r,r+s,t,t-n,e,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){let t=super.toJSON(e);return t.object.fov=this.fov,t.object.zoom=this.zoom,t.object.near=this.near,t.object.far=this.far,t.object.focus=this.focus,t.object.aspect=this.aspect,this.view!==null&&(t.object.view=Object.assign({},this.view)),t.object.filmGauge=this.filmGauge,t.object.filmOffset=this.filmOffset,t}},Li=-90,Di=1,mr=class extends Zt{constructor(e,t,n){super(),this.type="CubeCamera",this.renderTarget=n,this.coordinateSystem=null,this.activeMipmapLevel=0;let s=new Nt(Li,Di,e,t);s.layers=this.layers,this.add(s);let r=new Nt(Li,Di,e,t);r.layers=this.layers,this.add(r);let a=new Nt(Li,Di,e,t);a.layers=this.layers,this.add(a);let o=new Nt(Li,Di,e,t);o.layers=this.layers,this.add(o);let c=new Nt(Li,Di,e,t);c.layers=this.layers,this.add(c);let l=new Nt(Li,Di,e,t);l.layers=this.layers,this.add(l)}updateCoordinateSystem(){let e=this.coordinateSystem,t=this.children.concat(),[n,s,r,a,o,c]=t;for(let l of t)this.remove(l);if(e===en)n.up.set(0,1,0),n.lookAt(1,0,0),s.up.set(0,1,0),s.lookAt(-1,0,0),r.up.set(0,0,-1),r.lookAt(0,1,0),a.up.set(0,0,1),a.lookAt(0,-1,0),o.up.set(0,1,0),o.lookAt(0,0,1),c.up.set(0,1,0),c.lookAt(0,0,-1);else if(e===hs)n.up.set(0,-1,0),n.lookAt(-1,0,0),s.up.set(0,-1,0),s.lookAt(1,0,0),r.up.set(0,0,1),r.lookAt(0,1,0),a.up.set(0,0,-1),a.lookAt(0,-1,0),o.up.set(0,-1,0),o.lookAt(0,0,1),c.up.set(0,-1,0),c.lookAt(0,0,-1);else throw new Error("THREE.CubeCamera.updateCoordinateSystem(): Invalid coordinate system: "+e);for(let l of t)this.add(l),l.updateMatrixWorld()}update(e,t){this.parent===null&&this.updateMatrixWorld();let{renderTarget:n,activeMipmapLevel:s}=this;this.coordinateSystem!==e.coordinateSystem&&(this.coordinateSystem=e.coordinateSystem,this.updateCoordinateSystem());let[r,a,o,c,l,h]=this.children,u=e.getRenderTarget(),f=e.getActiveCubeFace(),p=e.getActiveMipmapLevel(),x=e.xr.enabled;e.xr.enabled=!1;let _=n.texture.generateMipmaps;n.texture.generateMipmaps=!1,e.setRenderTarget(n,0,s),e.render(t,r),e.setRenderTarget(n,1,s),e.render(t,a),e.setRenderTarget(n,2,s),e.render(t,o),e.setRenderTarget(n,3,s),e.render(t,c),e.setRenderTarget(n,4,s),e.render(t,l),n.texture.generateMipmaps=_,e.setRenderTarget(n,5,s),e.render(t,h),e.setRenderTarget(u,f,p),e.xr.enabled=x,n.texture.needsPMREMUpdate=!0}},gs=class extends Pt{constructor(e=[],t=li,n,s,r,a,o,c,l,h){super(e,t,n,s,r,a,o,c,l,h),this.isCubeTexture=!0,this.flipY=!1}get images(){return this.image}set images(e){this.image=e}},xr=class extends on{constructor(e=1,t={}){super(e,e,t),this.isWebGLCubeRenderTarget=!0;let n={width:e,height:e,depth:1},s=[n,n,n,n,n,n];this.texture=new gs(s),this._setTextureOptions(t),this.texture.isRenderTargetTexture=!0}fromEquirectangularTexture(e,t){this.texture.type=t.type,this.texture.colorSpace=t.colorSpace,this.texture.generateMipmaps=t.generateMipmaps,this.texture.minFilter=t.minFilter,this.texture.magFilter=t.magFilter;let n={uniforms:{tEquirect:{value:null}},vertexShader:`

				varying vec3 vWorldDirection;

				vec3 transformDirection( in vec3 dir, in mat4 matrix ) {

					return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );

				}

				void main() {

					vWorldDirection = transformDirection( position, modelMatrix );

					#include <begin_vertex>
					#include <project_vertex>

				}
			`,fragmentShader:`

				uniform sampler2D tEquirect;

				varying vec3 vWorldDirection;

				#include <common>

				void main() {

					vec3 direction = normalize( vWorldDirection );

					vec2 sampleUV = equirectUv( direction );

					gl_FragColor = texture2D( tEquirect, sampleUV );

				}
			`},s=new Hi(5,5,5),r=new _t({name:"CubemapFromEquirect",uniforms:di(n.uniforms),vertexShader:n.vertexShader,fragmentShader:n.fragmentShader,side:Lt,blending:un});r.uniforms.tEquirect.value=t;let a=new yt(s,r),o=t.minFilter;return t.minFilter===dn&&(t.minFilter=It),new mr(1,10,this).update(e,a),t.minFilter=o,a.geometry.dispose(),a.material.dispose(),this}clear(e,t=!0,n=!0,s=!0){let r=e.getRenderTarget();for(let a=0;a<6;a++)e.setRenderTarget(this,a),e.clear(t,n,s);e.setRenderTarget(r)}},ni=class extends Zt{constructor(){super(),this.isGroup=!0,this.type="Group"}},d0={type:"move"},Wi=class{constructor(){this._targetRay=null,this._grip=null,this._hand=null}getHandSpace(){return this._hand===null&&(this._hand=new ni,this._hand.matrixAutoUpdate=!1,this._hand.visible=!1,this._hand.joints={},this._hand.inputState={pinching:!1}),this._hand}getTargetRaySpace(){return this._targetRay===null&&(this._targetRay=new ni,this._targetRay.matrixAutoUpdate=!1,this._targetRay.visible=!1,this._targetRay.hasLinearVelocity=!1,this._targetRay.linearVelocity=new F,this._targetRay.hasAngularVelocity=!1,this._targetRay.angularVelocity=new F),this._targetRay}getGripSpace(){return this._grip===null&&(this._grip=new ni,this._grip.matrixAutoUpdate=!1,this._grip.visible=!1,this._grip.hasLinearVelocity=!1,this._grip.linearVelocity=new F,this._grip.hasAngularVelocity=!1,this._grip.angularVelocity=new F),this._grip}dispatchEvent(e){return this._targetRay!==null&&this._targetRay.dispatchEvent(e),this._grip!==null&&this._grip.dispatchEvent(e),this._hand!==null&&this._hand.dispatchEvent(e),this}connect(e){if(e&&e.hand){let t=this._hand;if(t)for(let n of e.hand.values())this._getHandJoint(t,n)}return this.dispatchEvent({type:"connected",data:e}),this}disconnect(e){return this.dispatchEvent({type:"disconnected",data:e}),this._targetRay!==null&&(this._targetRay.visible=!1),this._grip!==null&&(this._grip.visible=!1),this._hand!==null&&(this._hand.visible=!1),this}update(e,t,n){let s=null,r=null,a=null,o=this._targetRay,c=this._grip,l=this._hand;if(e&&t.session.visibilityState!=="visible-blurred"){if(l&&e.hand){a=!0;for(let _ of e.hand.values()){let m=t.getJointPose(_,n),d=this._getHandJoint(l,_);m!==null&&(d.matrix.fromArray(m.transform.matrix),d.matrix.decompose(d.position,d.rotation,d.scale),d.matrixWorldNeedsUpdate=!0,d.jointRadius=m.radius),d.visible=m!==null}let h=l.joints["index-finger-tip"],u=l.joints["thumb-tip"],f=h.position.distanceTo(u.position),p=.02,x=.005;l.inputState.pinching&&f>p+x?(l.inputState.pinching=!1,this.dispatchEvent({type:"pinchend",handedness:e.handedness,target:this})):!l.inputState.pinching&&f<=p-x&&(l.inputState.pinching=!0,this.dispatchEvent({type:"pinchstart",handedness:e.handedness,target:this}))}else c!==null&&e.gripSpace&&(r=t.getPose(e.gripSpace,n),r!==null&&(c.matrix.fromArray(r.transform.matrix),c.matrix.decompose(c.position,c.rotation,c.scale),c.matrixWorldNeedsUpdate=!0,r.linearVelocity?(c.hasLinearVelocity=!0,c.linearVelocity.copy(r.linearVelocity)):c.hasLinearVelocity=!1,r.angularVelocity?(c.hasAngularVelocity=!0,c.angularVelocity.copy(r.angularVelocity)):c.hasAngularVelocity=!1));o!==null&&(s=t.getPose(e.targetRaySpace,n),s===null&&r!==null&&(s=r),s!==null&&(o.matrix.fromArray(s.transform.matrix),o.matrix.decompose(o.position,o.rotation,o.scale),o.matrixWorldNeedsUpdate=!0,s.linearVelocity?(o.hasLinearVelocity=!0,o.linearVelocity.copy(s.linearVelocity)):o.hasLinearVelocity=!1,s.angularVelocity?(o.hasAngularVelocity=!0,o.angularVelocity.copy(s.angularVelocity)):o.hasAngularVelocity=!1,this.dispatchEvent(d0)))}return o!==null&&(o.visible=s!==null),c!==null&&(c.visible=r!==null),l!==null&&(l.visible=a!==null),this}_getHandJoint(e,t){if(e.joints[t.jointName]===void 0){let n=new ni;n.matrixAutoUpdate=!1,n.visible=!1,e.joints[t.jointName]=n,e.add(n)}return e.joints[t.jointName]}};var oi=class extends Zt{constructor(){super(),this.isScene=!0,this.type="Scene",this.background=null,this.environment=null,this.fog=null,this.backgroundBlurriness=0,this.backgroundIntensity=1,this.backgroundRotation=new ln,this.environmentIntensity=1,this.environmentRotation=new ln,this.overrideMaterial=null,typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}copy(e,t){return super.copy(e,t),e.background!==null&&(this.background=e.background.clone()),e.environment!==null&&(this.environment=e.environment.clone()),e.fog!==null&&(this.fog=e.fog.clone()),this.backgroundBlurriness=e.backgroundBlurriness,this.backgroundIntensity=e.backgroundIntensity,this.backgroundRotation.copy(e.backgroundRotation),this.environmentIntensity=e.environmentIntensity,this.environmentRotation.copy(e.environmentRotation),e.overrideMaterial!==null&&(this.overrideMaterial=e.overrideMaterial.clone()),this.matrixAutoUpdate=e.matrixAutoUpdate,this}toJSON(e){let t=super.toJSON(e);return this.fog!==null&&(t.object.fog=this.fog.toJSON()),this.backgroundBlurriness>0&&(t.object.backgroundBlurriness=this.backgroundBlurriness),this.backgroundIntensity!==1&&(t.object.backgroundIntensity=this.backgroundIntensity),t.object.backgroundRotation=this.backgroundRotation.toArray(),this.environmentIntensity!==1&&(t.object.environmentIntensity=this.environmentIntensity),t.object.environmentRotation=this.environmentRotation.toArray(),t}};var Wn=class extends Pt{constructor(e=null,t=1,n=1,s,r,a,o,c,l=Ft,h=Ft,u,f){super(null,a,o,c,l,h,s,r,u,f),this.isDataTexture=!0,this.image={data:e,width:t,height:n},this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}};var ro=new F,f0=new F,p0=new Ue,sn=class{constructor(e=new F(1,0,0),t=0){this.isPlane=!0,this.normal=e,this.constant=t}set(e,t){return this.normal.copy(e),this.constant=t,this}setComponents(e,t,n,s){return this.normal.set(e,t,n),this.constant=s,this}setFromNormalAndCoplanarPoint(e,t){return this.normal.copy(e),this.constant=-t.dot(this.normal),this}setFromCoplanarPoints(e,t,n){let s=ro.subVectors(n,t).cross(f0.subVectors(e,t)).normalize();return this.setFromNormalAndCoplanarPoint(s,e),this}copy(e){return this.normal.copy(e.normal),this.constant=e.constant,this}normalize(){let e=1/this.normal.length();return this.normal.multiplyScalar(e),this.constant*=e,this}negate(){return this.constant*=-1,this.normal.negate(),this}distanceToPoint(e){return this.normal.dot(e)+this.constant}distanceToSphere(e){return this.distanceToPoint(e.center)-e.radius}projectPoint(e,t){return t.copy(e).addScaledVector(this.normal,-this.distanceToPoint(e))}intersectLine(e,t){let n=e.delta(ro),s=this.normal.dot(n);if(s===0)return this.distanceToPoint(e.start)===0?t.copy(e.start):null;let r=-(e.start.dot(this.normal)+this.constant)/s;return r<0||r>1?null:t.copy(e.start).addScaledVector(n,r)}intersectsLine(e){let t=this.distanceToPoint(e.start),n=this.distanceToPoint(e.end);return t<0&&n>0||n<0&&t>0}intersectsBox(e){return e.intersectsPlane(this)}intersectsSphere(e){return e.intersectsPlane(this)}coplanarPoint(e){return e.copy(this.normal).multiplyScalar(-this.constant)}applyMatrix4(e,t){let n=t||p0.getNormalMatrix(e),s=this.coplanarPoint(ro).applyMatrix4(e),r=this.normal.applyMatrix3(n).normalize();return this.constant=-s.dot(r),this}translate(e){return this.constant-=e.dot(this.normal),this}equals(e){return e.normal.equals(this.normal)&&e.constant===this.constant}clone(){return new this.constructor().copy(this)}},ei=new cn,m0=new Ye(.5,.5),nr=new F,_s=class{constructor(e=new sn,t=new sn,n=new sn,s=new sn,r=new sn,a=new sn){this.planes=[e,t,n,s,r,a]}set(e,t,n,s,r,a){let o=this.planes;return o[0].copy(e),o[1].copy(t),o[2].copy(n),o[3].copy(s),o[4].copy(r),o[5].copy(a),this}copy(e){let t=this.planes;for(let n=0;n<6;n++)t[n].copy(e.planes[n]);return this}setFromProjectionMatrix(e,t=en,n=!1){let s=this.planes,r=e.elements,a=r[0],o=r[1],c=r[2],l=r[3],h=r[4],u=r[5],f=r[6],p=r[7],x=r[8],_=r[9],m=r[10],d=r[11],w=r[12],T=r[13],A=r[14],R=r[15];if(s[0].setComponents(l-a,p-h,d-x,R-w).normalize(),s[1].setComponents(l+a,p+h,d+x,R+w).normalize(),s[2].setComponents(l+o,p+u,d+_,R+T).normalize(),s[3].setComponents(l-o,p-u,d-_,R-T).normalize(),n)s[4].setComponents(c,f,m,A).normalize(),s[5].setComponents(l-c,p-f,d-m,R-A).normalize();else if(s[4].setComponents(l-c,p-f,d-m,R-A).normalize(),t===en)s[5].setComponents(l+c,p+f,d+m,R+A).normalize();else if(t===hs)s[5].setComponents(c,f,m,A).normalize();else throw new Error("THREE.Frustum.setFromProjectionMatrix(): Invalid coordinate system: "+t);return this}intersectsObject(e){if(e.boundingSphere!==void 0)e.boundingSphere===null&&e.computeBoundingSphere(),ei.copy(e.boundingSphere).applyMatrix4(e.matrixWorld);else{let t=e.geometry;t.boundingSphere===null&&t.computeBoundingSphere(),ei.copy(t.boundingSphere).applyMatrix4(e.matrixWorld)}return this.intersectsSphere(ei)}intersectsSprite(e){ei.center.set(0,0,0);let t=m0.distanceTo(e.center);return ei.radius=.7071067811865476+t,ei.applyMatrix4(e.matrixWorld),this.intersectsSphere(ei)}intersectsSphere(e){let t=this.planes,n=e.center,s=-e.radius;for(let r=0;r<6;r++)if(t[r].distanceToPoint(n)<s)return!1;return!0}intersectsBox(e){let t=this.planes;for(let n=0;n<6;n++){let s=t[n];if(nr.x=s.normal.x>0?e.max.x:e.min.x,nr.y=s.normal.y>0?e.max.y:e.min.y,nr.z=s.normal.z>0?e.max.z:e.min.z,s.distanceToPoint(nr)<0)return!1}return!0}containsPoint(e){let t=this.planes;for(let n=0;n<6;n++)if(t[n].distanceToPoint(e)<0)return!1;return!0}clone(){return new this.constructor().copy(this)}};var vs=class extends Pt{constructor(e,t,n=Yn,s,r,a,o=Ft,c=Ft,l,h=Oi,u=1){if(h!==Oi&&h!==Ji)throw new Error("DepthTexture format must be either THREE.DepthFormat or THREE.DepthStencilFormat");let f={width:e,height:t,depth:u};super(f,s,r,a,o,c,h,n,l),this.isDepthTexture=!0,this.flipY=!1,this.generateMipmaps=!1,this.compareFunction=null}copy(e){return super.copy(e),this.source=new Gi(Object.assign({},e.image)),this.compareFunction=e.compareFunction,this}toJSON(e){let t=super.toJSON(e);return this.compareFunction!==null&&(t.compareFunction=this.compareFunction),t}},ys=class extends Pt{constructor(e=null){super(),this.sourceTexture=e,this.isExternalTexture=!0}copy(e){return super.copy(e),this.sourceTexture=e.sourceTexture,this}};var An=class i extends Gt{constructor(e=1,t=1,n=1,s=1){super(),this.type="PlaneGeometry",this.parameters={width:e,height:t,widthSegments:n,heightSegments:s};let r=e/2,a=t/2,o=Math.floor(n),c=Math.floor(s),l=o+1,h=c+1,u=e/o,f=t/c,p=[],x=[],_=[],m=[];for(let d=0;d<h;d++){let w=d*f-a;for(let T=0;T<l;T++){let A=T*u-r;x.push(A,-w,0),_.push(0,0,1),m.push(T/o),m.push(1-d/c)}}for(let d=0;d<c;d++)for(let w=0;w<o;w++){let T=w+l*d,A=w+l*(d+1),R=w+1+l*(d+1),S=w+1+l*d;p.push(T,A,S),p.push(A,R,S)}this.setIndex(p),this.setAttribute("position",new an(x,3)),this.setAttribute("normal",new an(_,3)),this.setAttribute("uv",new an(m,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new i(e.width,e.height,e.widthSegments,e.heightSegments)}};var gr=class extends ai{constructor(e){super(),this.isMeshDepthMaterial=!0,this.type="MeshDepthMaterial",this.depthPacking=hc,this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.wireframe=!1,this.wireframeLinewidth=1,this.setValues(e)}copy(e){return super.copy(e),this.depthPacking=e.depthPacking,this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this}},_r=class extends ai{constructor(e){super(),this.isMeshDistanceMaterial=!0,this.type="MeshDistanceMaterial",this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.setValues(e)}copy(e){return super.copy(e),this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this}};function ir(i,e){return!i||i.constructor===e?i:typeof e.BYTES_PER_ELEMENT=="number"?new e(i):Array.prototype.slice.call(i)}function x0(i){return ArrayBuffer.isView(i)&&!(i instanceof DataView)}var ci=class{constructor(e,t,n,s){this.parameterPositions=e,this._cachedIndex=0,this.resultBuffer=s!==void 0?s:new t.constructor(n),this.sampleValues=t,this.valueSize=n,this.settings=null,this.DefaultSettings_={}}evaluate(e){let t=this.parameterPositions,n=this._cachedIndex,s=t[n],r=t[n-1];n:{e:{let a;t:{i:if(!(e<s)){for(let o=n+2;;){if(s===void 0){if(e<r)break i;return n=t.length,this._cachedIndex=n,this.copySampleValue_(n-1)}if(n===o)break;if(r=s,s=t[++n],e<s)break e}a=t.length;break t}if(!(e>=r)){let o=t[1];e<o&&(n=2,r=o);for(let c=n-2;;){if(r===void 0)return this._cachedIndex=0,this.copySampleValue_(0);if(n===c)break;if(s=r,r=t[--n-1],e>=r)break e}a=n,n=0;break t}break n}for(;n<a;){let o=n+a>>>1;e<t[o]?a=o:n=o+1}if(s=t[n],r=t[n-1],r===void 0)return this._cachedIndex=0,this.copySampleValue_(0);if(s===void 0)return n=t.length,this._cachedIndex=n,this.copySampleValue_(n-1)}this._cachedIndex=n,this.intervalChanged_(n,r,s)}return this.interpolate_(n,r,e,s)}getSettings_(){return this.settings||this.DefaultSettings_}copySampleValue_(e){let t=this.resultBuffer,n=this.sampleValues,s=this.valueSize,r=e*s;for(let a=0;a!==s;++a)t[a]=n[r+a];return t}interpolate_(){throw new Error("call to abstract method")}intervalChanged_(){}},vr=class extends ci{constructor(e,t,n,s){super(e,t,n,s),this._weightPrev=-0,this._offsetPrev=-0,this._weightNext=-0,this._offsetNext=-0,this.DefaultSettings_={endingStart:ao,endingEnd:ao}}intervalChanged_(e,t,n){let s=this.parameterPositions,r=e-2,a=e+1,o=s[r],c=s[a];if(o===void 0)switch(this.getSettings_().endingStart){case oo:r=e,o=2*t-n;break;case co:r=s.length-2,o=t+s[r]-s[r+1];break;default:r=e,o=n}if(c===void 0)switch(this.getSettings_().endingEnd){case oo:a=e,c=2*n-t;break;case co:a=1,c=n+s[1]-s[0];break;default:a=e-1,c=t}let l=(n-t)*.5,h=this.valueSize;this._weightPrev=l/(t-o),this._weightNext=l/(c-n),this._offsetPrev=r*h,this._offsetNext=a*h}interpolate_(e,t,n,s){let r=this.resultBuffer,a=this.sampleValues,o=this.valueSize,c=e*o,l=c-o,h=this._offsetPrev,u=this._offsetNext,f=this._weightPrev,p=this._weightNext,x=(n-t)/(s-t),_=x*x,m=_*x,d=-f*m+2*f*_-f*x,w=(1+f)*m+(-1.5-2*f)*_+(-.5+f)*x+1,T=(-1-p)*m+(1.5+p)*_+.5*x,A=p*m-p*_;for(let R=0;R!==o;++R)r[R]=d*a[h+R]+w*a[l+R]+T*a[c+R]+A*a[u+R];return r}},yr=class extends ci{constructor(e,t,n,s){super(e,t,n,s)}interpolate_(e,t,n,s){let r=this.resultBuffer,a=this.sampleValues,o=this.valueSize,c=e*o,l=c-o,h=(n-t)/(s-t),u=1-h;for(let f=0;f!==o;++f)r[f]=a[l+f]*u+a[c+f]*h;return r}},br=class extends ci{constructor(e,t,n,s){super(e,t,n,s)}interpolate_(e){return this.copySampleValue_(e-1)}},Ht=class{constructor(e,t,n,s){if(e===void 0)throw new Error("THREE.KeyframeTrack: track name is undefined");if(t===void 0||t.length===0)throw new Error("THREE.KeyframeTrack: no keyframes in track named "+e);this.name=e,this.times=ir(t,this.TimeBufferType),this.values=ir(n,this.ValueBufferType),this.setInterpolation(s||this.DefaultInterpolation)}static toJSON(e){let t=e.constructor,n;if(t.toJSON!==this.toJSON)n=t.toJSON(e);else{n={name:e.name,times:ir(e.times,Array),values:ir(e.values,Array)};let s=e.getInterpolation();s!==e.DefaultInterpolation&&(n.interpolation=s)}return n.type=e.ValueTypeName,n}InterpolantFactoryMethodDiscrete(e){return new br(this.times,this.values,this.getValueSize(),e)}InterpolantFactoryMethodLinear(e){return new yr(this.times,this.values,this.getValueSize(),e)}InterpolantFactoryMethodSmooth(e){return new vr(this.times,this.values,this.getValueSize(),e)}setInterpolation(e){let t;switch(e){case cs:t=this.InterpolantFactoryMethodDiscrete;break;case hr:t=this.InterpolantFactoryMethodLinear;break;case sr:t=this.InterpolantFactoryMethodSmooth;break}if(t===void 0){let n="unsupported interpolation for "+this.ValueTypeName+" keyframe track named "+this.name;if(this.createInterpolant===void 0)if(e!==this.DefaultInterpolation)this.setInterpolation(this.DefaultInterpolation);else throw new Error(n);return Ie("KeyframeTrack:",n),this}return this.createInterpolant=t,this}getInterpolation(){switch(this.createInterpolant){case this.InterpolantFactoryMethodDiscrete:return cs;case this.InterpolantFactoryMethodLinear:return hr;case this.InterpolantFactoryMethodSmooth:return sr}}getValueSize(){return this.values.length/this.times.length}shift(e){if(e!==0){let t=this.times;for(let n=0,s=t.length;n!==s;++n)t[n]+=e}return this}scale(e){if(e!==1){let t=this.times;for(let n=0,s=t.length;n!==s;++n)t[n]*=e}return this}trim(e,t){let n=this.times,s=n.length,r=0,a=s-1;for(;r!==s&&n[r]<e;)++r;for(;a!==-1&&n[a]>t;)--a;if(++a,r!==0||a!==s){r>=a&&(a=Math.max(a,1),r=a-1);let o=this.getValueSize();this.times=n.slice(r,a),this.values=this.values.slice(r*o,a*o)}return this}validate(){let e=!0,t=this.getValueSize();t-Math.floor(t)!==0&&(Be("KeyframeTrack: Invalid value size in track.",this),e=!1);let n=this.times,s=this.values,r=n.length;r===0&&(Be("KeyframeTrack: Track is empty.",this),e=!1);let a=null;for(let o=0;o!==r;o++){let c=n[o];if(typeof c=="number"&&isNaN(c)){Be("KeyframeTrack: Time is not a valid number.",this,o,c),e=!1;break}if(a!==null&&a>c){Be("KeyframeTrack: Out of order keys.",this,o,c,a),e=!1;break}a=c}if(s!==void 0&&x0(s))for(let o=0,c=s.length;o!==c;++o){let l=s[o];if(isNaN(l)){Be("KeyframeTrack: Value is not a valid number.",this,o,l),e=!1;break}}return e}optimize(){let e=this.times.slice(),t=this.values.slice(),n=this.getValueSize(),s=this.getInterpolation()===sr,r=e.length-1,a=1;for(let o=1;o<r;++o){let c=!1,l=e[o],h=e[o+1];if(l!==h&&(o!==1||l!==e[0]))if(s)c=!0;else{let u=o*n,f=u-n,p=u+n;for(let x=0;x!==n;++x){let _=t[u+x];if(_!==t[f+x]||_!==t[p+x]){c=!0;break}}}if(c){if(o!==a){e[a]=e[o];let u=o*n,f=a*n;for(let p=0;p!==n;++p)t[f+p]=t[u+p]}++a}}if(r>0){e[a]=e[r];for(let o=r*n,c=a*n,l=0;l!==n;++l)t[c+l]=t[o+l];++a}return a!==e.length?(this.times=e.slice(0,a),this.values=t.slice(0,a*n)):(this.times=e,this.values=t),this}clone(){let e=this.times.slice(),t=this.values.slice(),n=this.constructor,s=new n(this.name,e,t);return s.createInterpolant=this.createInterpolant,s}};Ht.prototype.ValueTypeName="";Ht.prototype.TimeBufferType=Float32Array;Ht.prototype.ValueBufferType=Float32Array;Ht.prototype.DefaultInterpolation=hr;var Xn=class extends Ht{constructor(e,t,n){super(e,t,n)}};Xn.prototype.ValueTypeName="bool";Xn.prototype.ValueBufferType=Array;Xn.prototype.DefaultInterpolation=cs;Xn.prototype.InterpolantFactoryMethodLinear=void 0;Xn.prototype.InterpolantFactoryMethodSmooth=void 0;var Mr=class extends Ht{constructor(e,t,n,s){super(e,t,n,s)}};Mr.prototype.ValueTypeName="color";var Sr=class extends Ht{constructor(e,t,n,s){super(e,t,n,s)}};Sr.prototype.ValueTypeName="number";var Tr=class extends ci{constructor(e,t,n,s){super(e,t,n,s)}interpolate_(e,t,n,s){let r=this.resultBuffer,a=this.sampleValues,o=this.valueSize,c=(n-t)/(s-t),l=e*o;for(let h=l+o;l!==h;l+=4)wn.slerpFlat(r,0,a,l-o,a,l,c);return r}},bs=class extends Ht{constructor(e,t,n,s){super(e,t,n,s)}InterpolantFactoryMethodLinear(e){return new Tr(this.times,this.values,this.getValueSize(),e)}};bs.prototype.ValueTypeName="quaternion";bs.prototype.InterpolantFactoryMethodSmooth=void 0;var qn=class extends Ht{constructor(e,t,n){super(e,t,n)}};qn.prototype.ValueTypeName="string";qn.prototype.ValueBufferType=Array;qn.prototype.DefaultInterpolation=cs;qn.prototype.InterpolantFactoryMethodLinear=void 0;qn.prototype.InterpolantFactoryMethodSmooth=void 0;var wr=class extends Ht{constructor(e,t,n,s){super(e,t,n,s)}};wr.prototype.ValueTypeName="vector";var rr={enabled:!1,files:{},add:function(i,e){this.enabled!==!1&&(this.files[i]=e)},get:function(i){if(this.enabled!==!1)return this.files[i]},remove:function(i){delete this.files[i]},clear:function(){this.files={}}},Ar=class{constructor(e,t,n){let s=this,r=!1,a=0,o=0,c,l=[];this.onStart=void 0,this.onLoad=e,this.onProgress=t,this.onError=n,this._abortController=null,this.itemStart=function(h){o++,r===!1&&s.onStart!==void 0&&s.onStart(h,a,o),r=!0},this.itemEnd=function(h){a++,s.onProgress!==void 0&&s.onProgress(h,a,o),a===o&&(r=!1,s.onLoad!==void 0&&s.onLoad())},this.itemError=function(h){s.onError!==void 0&&s.onError(h)},this.resolveURL=function(h){return c?c(h):h},this.setURLModifier=function(h){return c=h,this},this.addHandler=function(h,u){return l.push(h,u),this},this.removeHandler=function(h){let u=l.indexOf(h);return u!==-1&&l.splice(u,2),this},this.getHandler=function(h){for(let u=0,f=l.length;u<f;u+=2){let p=l[u],x=l[u+1];if(p.global&&(p.lastIndex=0),p.test(h))return x}return null},this.abort=function(){return this.abortController.abort(),this._abortController=null,this}}get abortController(){return this._abortController||(this._abortController=new AbortController),this._abortController}},wc=new Ar,Xi=class{constructor(e){this.manager=e!==void 0?e:wc,this.crossOrigin="anonymous",this.withCredentials=!1,this.path="",this.resourcePath="",this.requestHeader={}}load(){}loadAsync(e,t){let n=this;return new Promise(function(s,r){n.load(e,s,t,r)})}parse(){}setCrossOrigin(e){return this.crossOrigin=e,this}setWithCredentials(e){return this.withCredentials=e,this}setPath(e){return this.path=e,this}setResourcePath(e){return this.resourcePath=e,this}setRequestHeader(e){return this.requestHeader=e,this}abort(){return this}};Xi.DEFAULT_MATERIAL_NAME="__DEFAULT";var Ui=new WeakMap,Er=class extends Xi{constructor(e){super(e)}load(e,t,n,s){this.path!==void 0&&(e=this.path+e),e=this.manager.resolveURL(e);let r=this,a=rr.get(`image:${e}`);if(a!==void 0){if(a.complete===!0)r.manager.itemStart(e),setTimeout(function(){t&&t(a),r.manager.itemEnd(e)},0);else{let u=Ui.get(a);u===void 0&&(u=[],Ui.set(a,u)),u.push({onLoad:t,onError:s})}return a}let o=Bi("img");function c(){h(),t&&t(this);let u=Ui.get(this)||[];for(let f=0;f<u.length;f++){let p=u[f];p.onLoad&&p.onLoad(this)}Ui.delete(this),r.manager.itemEnd(e)}function l(u){h(),s&&s(u),rr.remove(`image:${e}`);let f=Ui.get(this)||[];for(let p=0;p<f.length;p++){let x=f[p];x.onError&&x.onError(u)}Ui.delete(this),r.manager.itemError(e),r.manager.itemEnd(e)}function h(){o.removeEventListener("load",c,!1),o.removeEventListener("error",l,!1)}return o.addEventListener("load",c,!1),o.addEventListener("error",l,!1),e.slice(0,5)!=="data:"&&this.crossOrigin!==void 0&&(o.crossOrigin=this.crossOrigin),rr.add(`image:${e}`,o),r.manager.itemStart(e),o.src=e,o}};var Ms=class extends Xi{constructor(e){super(e)}load(e,t,n,s){let r=new Pt,a=new Er(this.manager);return a.setCrossOrigin(this.crossOrigin),a.setPath(this.path),a.load(e,function(o){r.image=o,r.needsUpdate=!0,t!==void 0&&t(r)},n,s),r}};var qi=class extends xs{constructor(e=-1,t=1,n=1,s=-1,r=.1,a=2e3){super(),this.isOrthographicCamera=!0,this.type="OrthographicCamera",this.zoom=1,this.view=null,this.left=e,this.right=t,this.top=n,this.bottom=s,this.near=r,this.far=a,this.updateProjectionMatrix()}copy(e,t){return super.copy(e,t),this.left=e.left,this.right=e.right,this.top=e.top,this.bottom=e.bottom,this.near=e.near,this.far=e.far,this.zoom=e.zoom,this.view=e.view===null?null:Object.assign({},e.view),this}setViewOffset(e,t,n,s,r,a){this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=t,this.view.offsetX=n,this.view.offsetY=s,this.view.width=r,this.view.height=a,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){let e=(this.right-this.left)/(2*this.zoom),t=(this.top-this.bottom)/(2*this.zoom),n=(this.right+this.left)/2,s=(this.top+this.bottom)/2,r=n-e,a=n+e,o=s+t,c=s-t;if(this.view!==null&&this.view.enabled){let l=(this.right-this.left)/this.view.fullWidth/this.zoom,h=(this.top-this.bottom)/this.view.fullHeight/this.zoom;r+=l*this.view.offsetX,a=r+l*this.view.width,o-=h*this.view.offsetY,c=o-h*this.view.height}this.projectionMatrix.makeOrthographic(r,a,o,c,this.near,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){let t=super.toJSON(e);return t.object.zoom=this.zoom,t.object.left=this.left,t.object.right=this.right,t.object.top=this.top,t.object.bottom=this.bottom,t.object.near=this.near,t.object.far=this.far,this.view!==null&&(t.object.view=Object.assign({},this.view)),t}};var Cr=class extends Nt{constructor(e=[]){super(),this.isArrayCamera=!0,this.isMultiViewCamera=!1,this.cameras=e}};var Do="\\[\\]\\.:\\/",g0=new RegExp("["+Do+"]","g"),Uo="[^"+Do+"]",_0="[^"+Do.replace("\\.","")+"]",v0=/((?:WC+[\/:])*)/.source.replace("WC",Uo),y0=/(WCOD+)?/.source.replace("WCOD",_0),b0=/(?:\.(WC+)(?:\[(.+)\])?)?/.source.replace("WC",Uo),M0=/\.(WC+)(?:\[(.+)\])?/.source.replace("WC",Uo),S0=new RegExp("^"+v0+y0+b0+M0+"$"),T0=["material","materials","bones","map"],uo=class{constructor(e,t,n){let s=n||rt.parseTrackName(t);this._targetGroup=e,this._bindings=e.subscribe_(t,s)}getValue(e,t){this.bind();let n=this._targetGroup.nCachedObjects_,s=this._bindings[n];s!==void 0&&s.getValue(e,t)}setValue(e,t){let n=this._bindings;for(let s=this._targetGroup.nCachedObjects_,r=n.length;s!==r;++s)n[s].setValue(e,t)}bind(){let e=this._bindings;for(let t=this._targetGroup.nCachedObjects_,n=e.length;t!==n;++t)e[t].bind()}unbind(){let e=this._bindings;for(let t=this._targetGroup.nCachedObjects_,n=e.length;t!==n;++t)e[t].unbind()}},rt=class i{constructor(e,t,n){this.path=t,this.parsedPath=n||i.parseTrackName(t),this.node=i.findNode(e,this.parsedPath.nodeName),this.rootNode=e,this.getValue=this._getValue_unbound,this.setValue=this._setValue_unbound}static create(e,t,n){return e&&e.isAnimationObjectGroup?new i.Composite(e,t,n):new i(e,t,n)}static sanitizeNodeName(e){return e.replace(/\s/g,"_").replace(g0,"")}static parseTrackName(e){let t=S0.exec(e);if(t===null)throw new Error("PropertyBinding: Cannot parse trackName: "+e);let n={nodeName:t[2],objectName:t[3],objectIndex:t[4],propertyName:t[5],propertyIndex:t[6]},s=n.nodeName&&n.nodeName.lastIndexOf(".");if(s!==void 0&&s!==-1){let r=n.nodeName.substring(s+1);T0.indexOf(r)!==-1&&(n.nodeName=n.nodeName.substring(0,s),n.objectName=r)}if(n.propertyName===null||n.propertyName.length===0)throw new Error("PropertyBinding: can not parse propertyName from trackName: "+e);return n}static findNode(e,t){if(t===void 0||t===""||t==="."||t===-1||t===e.name||t===e.uuid)return e;if(e.skeleton){let n=e.skeleton.getBoneByName(t);if(n!==void 0)return n}if(e.children){let n=function(r){for(let a=0;a<r.length;a++){let o=r[a];if(o.name===t||o.uuid===t)return o;let c=n(o.children);if(c)return c}return null},s=n(e.children);if(s)return s}return null}_getValue_unavailable(){}_setValue_unavailable(){}_getValue_direct(e,t){e[t]=this.targetObject[this.propertyName]}_getValue_array(e,t){let n=this.resolvedProperty;for(let s=0,r=n.length;s!==r;++s)e[t++]=n[s]}_getValue_arrayElement(e,t){e[t]=this.resolvedProperty[this.propertyIndex]}_getValue_toArray(e,t){this.resolvedProperty.toArray(e,t)}_setValue_direct(e,t){this.targetObject[this.propertyName]=e[t]}_setValue_direct_setNeedsUpdate(e,t){this.targetObject[this.propertyName]=e[t],this.targetObject.needsUpdate=!0}_setValue_direct_setMatrixWorldNeedsUpdate(e,t){this.targetObject[this.propertyName]=e[t],this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_array(e,t){let n=this.resolvedProperty;for(let s=0,r=n.length;s!==r;++s)n[s]=e[t++]}_setValue_array_setNeedsUpdate(e,t){let n=this.resolvedProperty;for(let s=0,r=n.length;s!==r;++s)n[s]=e[t++];this.targetObject.needsUpdate=!0}_setValue_array_setMatrixWorldNeedsUpdate(e,t){let n=this.resolvedProperty;for(let s=0,r=n.length;s!==r;++s)n[s]=e[t++];this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_arrayElement(e,t){this.resolvedProperty[this.propertyIndex]=e[t]}_setValue_arrayElement_setNeedsUpdate(e,t){this.resolvedProperty[this.propertyIndex]=e[t],this.targetObject.needsUpdate=!0}_setValue_arrayElement_setMatrixWorldNeedsUpdate(e,t){this.resolvedProperty[this.propertyIndex]=e[t],this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_fromArray(e,t){this.resolvedProperty.fromArray(e,t)}_setValue_fromArray_setNeedsUpdate(e,t){this.resolvedProperty.fromArray(e,t),this.targetObject.needsUpdate=!0}_setValue_fromArray_setMatrixWorldNeedsUpdate(e,t){this.resolvedProperty.fromArray(e,t),this.targetObject.matrixWorldNeedsUpdate=!0}_getValue_unbound(e,t){this.bind(),this.getValue(e,t)}_setValue_unbound(e,t){this.bind(),this.setValue(e,t)}bind(){let e=this.node,t=this.parsedPath,n=t.objectName,s=t.propertyName,r=t.propertyIndex;if(e||(e=i.findNode(this.rootNode,t.nodeName),this.node=e),this.getValue=this._getValue_unavailable,this.setValue=this._setValue_unavailable,!e){Ie("PropertyBinding: No target node found for track: "+this.path+".");return}if(n){let l=t.objectIndex;switch(n){case"materials":if(!e.material){Be("PropertyBinding: Can not bind to material as node does not have a material.",this);return}if(!e.material.materials){Be("PropertyBinding: Can not bind to material.materials as node.material does not have a materials array.",this);return}e=e.material.materials;break;case"bones":if(!e.skeleton){Be("PropertyBinding: Can not bind to bones as node does not have a skeleton.",this);return}e=e.skeleton.bones;for(let h=0;h<e.length;h++)if(e[h].name===l){l=h;break}break;case"map":if("map"in e){e=e.map;break}if(!e.material){Be("PropertyBinding: Can not bind to material as node does not have a material.",this);return}if(!e.material.map){Be("PropertyBinding: Can not bind to material.map as node.material does not have a map.",this);return}e=e.material.map;break;default:if(e[n]===void 0){Be("PropertyBinding: Can not bind to objectName of node undefined.",this);return}e=e[n]}if(l!==void 0){if(e[l]===void 0){Be("PropertyBinding: Trying to bind to objectIndex of objectName, but is undefined.",this,e);return}e=e[l]}}let a=e[s];if(a===void 0){let l=t.nodeName;Be("PropertyBinding: Trying to update property for track: "+l+"."+s+" but it wasn't found.",e);return}let o=this.Versioning.None;this.targetObject=e,e.isMaterial===!0?o=this.Versioning.NeedsUpdate:e.isObject3D===!0&&(o=this.Versioning.MatrixWorldNeedsUpdate);let c=this.BindingType.Direct;if(r!==void 0){if(s==="morphTargetInfluences"){if(!e.geometry){Be("PropertyBinding: Can not bind to morphTargetInfluences because node does not have a geometry.",this);return}if(!e.geometry.morphAttributes){Be("PropertyBinding: Can not bind to morphTargetInfluences because node does not have a geometry.morphAttributes.",this);return}e.morphTargetDictionary[r]!==void 0&&(r=e.morphTargetDictionary[r])}c=this.BindingType.ArrayElement,this.resolvedProperty=a,this.propertyIndex=r}else a.fromArray!==void 0&&a.toArray!==void 0?(c=this.BindingType.HasFromToArray,this.resolvedProperty=a):Array.isArray(a)?(c=this.BindingType.EntireArray,this.resolvedProperty=a):this.propertyName=s;this.getValue=this.GetterByBindingType[c],this.setValue=this.SetterByBindingTypeAndVersioning[c][o]}unbind(){this.node=null,this.getValue=this._getValue_unbound,this.setValue=this._setValue_unbound}};rt.Composite=uo;rt.prototype.BindingType={Direct:0,EntireArray:1,ArrayElement:2,HasFromToArray:3};rt.prototype.Versioning={None:0,NeedsUpdate:1,MatrixWorldNeedsUpdate:2};rt.prototype.GetterByBindingType=[rt.prototype._getValue_direct,rt.prototype._getValue_array,rt.prototype._getValue_arrayElement,rt.prototype._getValue_toArray];rt.prototype.SetterByBindingTypeAndVersioning=[[rt.prototype._setValue_direct,rt.prototype._setValue_direct_setNeedsUpdate,rt.prototype._setValue_direct_setMatrixWorldNeedsUpdate],[rt.prototype._setValue_array,rt.prototype._setValue_array_setNeedsUpdate,rt.prototype._setValue_array_setMatrixWorldNeedsUpdate],[rt.prototype._setValue_arrayElement,rt.prototype._setValue_arrayElement_setNeedsUpdate,rt.prototype._setValue_arrayElement_setMatrixWorldNeedsUpdate],[rt.prototype._setValue_fromArray,rt.prototype._setValue_fromArray_setNeedsUpdate,rt.prototype._setValue_fromArray_setMatrixWorldNeedsUpdate]];var Lf=new Float32Array(1);function No(i,e,t,n){let s=w0(n);switch(t){case To:return i*e;case Ao:return i*e/s.components*s.byteLength;case Gr:return i*e/s.components*s.byteLength;case Hr:return i*e*2/s.components*s.byteLength;case Wr:return i*e*2/s.components*s.byteLength;case wo:return i*e*3/s.components*s.byteLength;case Tt:return i*e*4/s.components*s.byteLength;case Xr:return i*e*4/s.components*s.byteLength;case ws:case As:return Math.floor((i+3)/4)*Math.floor((e+3)/4)*8;case Es:case Cs:return Math.floor((i+3)/4)*Math.floor((e+3)/4)*16;case Yr:case Jr:return Math.max(i,16)*Math.max(e,8)/4;case qr:case Zr:return Math.max(i,8)*Math.max(e,8)/2;case $r:case Kr:return Math.floor((i+3)/4)*Math.floor((e+3)/4)*8;case Qr:return Math.floor((i+3)/4)*Math.floor((e+3)/4)*16;case jr:return Math.floor((i+3)/4)*Math.floor((e+3)/4)*16;case ea:return Math.floor((i+4)/5)*Math.floor((e+3)/4)*16;case ta:return Math.floor((i+4)/5)*Math.floor((e+4)/5)*16;case na:return Math.floor((i+5)/6)*Math.floor((e+4)/5)*16;case ia:return Math.floor((i+5)/6)*Math.floor((e+5)/6)*16;case sa:return Math.floor((i+7)/8)*Math.floor((e+4)/5)*16;case ra:return Math.floor((i+7)/8)*Math.floor((e+5)/6)*16;case aa:return Math.floor((i+7)/8)*Math.floor((e+7)/8)*16;case oa:return Math.floor((i+9)/10)*Math.floor((e+4)/5)*16;case ca:return Math.floor((i+9)/10)*Math.floor((e+5)/6)*16;case la:return Math.floor((i+9)/10)*Math.floor((e+7)/8)*16;case ha:return Math.floor((i+9)/10)*Math.floor((e+9)/10)*16;case ua:return Math.floor((i+11)/12)*Math.floor((e+9)/10)*16;case da:return Math.floor((i+11)/12)*Math.floor((e+11)/12)*16;case fa:case pa:case ma:return Math.ceil(i/4)*Math.ceil(e/4)*16;case xa:case ga:return Math.ceil(i/4)*Math.ceil(e/4)*8;case _a:case va:return Math.ceil(i/4)*Math.ceil(e/4)*16}throw new Error(`Unable to determine texture byte length for ${t} format.`)}function w0(i){switch(i){case fn:case yo:return{byteLength:1,components:1};case Yi:case bo:case ui:return{byteLength:2,components:1};case Vr:case kr:return{byteLength:2,components:4};case Yn:case zr:case Ot:return{byteLength:4,components:1};case Mo:case So:return{byteLength:4,components:3}}throw new Error(`Unknown texture type ${i}.`)}typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("register",{detail:{revision:"181"}}));typeof window<"u"&&(window.__THREE__?Ie("WARNING: Multiple instances of Three.js being imported."):window.__THREE__="181");function Zc(){let i=null,e=!1,t=null,n=null;function s(r,a){t(r,a),n=i.requestAnimationFrame(s)}return{start:function(){e!==!0&&t!==null&&(n=i.requestAnimationFrame(s),e=!0)},stop:function(){i.cancelAnimationFrame(n),e=!1},setAnimationLoop:function(r){t=r},setContext:function(r){i=r}}}function E0(i){let e=new WeakMap;function t(o,c){let l=o.array,h=o.usage,u=l.byteLength,f=i.createBuffer();i.bindBuffer(c,f),i.bufferData(c,l,h),o.onUploadCallback();let p;if(l instanceof Float32Array)p=i.FLOAT;else if(typeof Float16Array<"u"&&l instanceof Float16Array)p=i.HALF_FLOAT;else if(l instanceof Uint16Array)o.isFloat16BufferAttribute?p=i.HALF_FLOAT:p=i.UNSIGNED_SHORT;else if(l instanceof Int16Array)p=i.SHORT;else if(l instanceof Uint32Array)p=i.UNSIGNED_INT;else if(l instanceof Int32Array)p=i.INT;else if(l instanceof Int8Array)p=i.BYTE;else if(l instanceof Uint8Array)p=i.UNSIGNED_BYTE;else if(l instanceof Uint8ClampedArray)p=i.UNSIGNED_BYTE;else throw new Error("THREE.WebGLAttributes: Unsupported buffer data format: "+l);return{buffer:f,type:p,bytesPerElement:l.BYTES_PER_ELEMENT,version:o.version,size:u}}function n(o,c,l){let h=c.array,u=c.updateRanges;if(i.bindBuffer(l,o),u.length===0)i.bufferSubData(l,0,h);else{u.sort((p,x)=>p.start-x.start);let f=0;for(let p=1;p<u.length;p++){let x=u[f],_=u[p];_.start<=x.start+x.count+1?x.count=Math.max(x.count,_.start+_.count-x.start):(++f,u[f]=_)}u.length=f+1;for(let p=0,x=u.length;p<x;p++){let _=u[p];i.bufferSubData(l,_.start*h.BYTES_PER_ELEMENT,h,_.start,_.count)}c.clearUpdateRanges()}c.onUploadCallback()}function s(o){return o.isInterleavedBufferAttribute&&(o=o.data),e.get(o)}function r(o){o.isInterleavedBufferAttribute&&(o=o.data);let c=e.get(o);c&&(i.deleteBuffer(c.buffer),e.delete(o))}function a(o,c){if(o.isInterleavedBufferAttribute&&(o=o.data),o.isGLBufferAttribute){let h=e.get(o);(!h||h.version<o.version)&&e.set(o,{buffer:o.buffer,type:o.type,bytesPerElement:o.elementSize,version:o.version});return}let l=e.get(o);if(l===void 0)e.set(o,t(o,c));else if(l.version<o.version){if(l.size!==o.array.byteLength)throw new Error("THREE.WebGLAttributes: The size of the buffer attribute's array buffer does not match the original size. Resizing buffer attributes is not supported.");n(l.buffer,o,c),l.version=o.version}}return{get:s,remove:r,update:a}}var C0=`#ifdef USE_ALPHAHASH
	if ( diffuseColor.a < getAlphaHashThreshold( vPosition ) ) discard;
#endif`,R0=`#ifdef USE_ALPHAHASH
	const float ALPHA_HASH_SCALE = 0.05;
	float hash2D( vec2 value ) {
		return fract( 1.0e4 * sin( 17.0 * value.x + 0.1 * value.y ) * ( 0.1 + abs( sin( 13.0 * value.y + value.x ) ) ) );
	}
	float hash3D( vec3 value ) {
		return hash2D( vec2( hash2D( value.xy ), value.z ) );
	}
	float getAlphaHashThreshold( vec3 position ) {
		float maxDeriv = max(
			length( dFdx( position.xyz ) ),
			length( dFdy( position.xyz ) )
		);
		float pixScale = 1.0 / ( ALPHA_HASH_SCALE * maxDeriv );
		vec2 pixScales = vec2(
			exp2( floor( log2( pixScale ) ) ),
			exp2( ceil( log2( pixScale ) ) )
		);
		vec2 alpha = vec2(
			hash3D( floor( pixScales.x * position.xyz ) ),
			hash3D( floor( pixScales.y * position.xyz ) )
		);
		float lerpFactor = fract( log2( pixScale ) );
		float x = ( 1.0 - lerpFactor ) * alpha.x + lerpFactor * alpha.y;
		float a = min( lerpFactor, 1.0 - lerpFactor );
		vec3 cases = vec3(
			x * x / ( 2.0 * a * ( 1.0 - a ) ),
			( x - 0.5 * a ) / ( 1.0 - a ),
			1.0 - ( ( 1.0 - x ) * ( 1.0 - x ) / ( 2.0 * a * ( 1.0 - a ) ) )
		);
		float threshold = ( x < ( 1.0 - a ) )
			? ( ( x < a ) ? cases.x : cases.y )
			: cases.z;
		return clamp( threshold , 1.0e-6, 1.0 );
	}
#endif`,I0=`#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, vAlphaMapUv ).g;
#endif`,P0=`#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,L0=`#ifdef USE_ALPHATEST
	#ifdef ALPHA_TO_COVERAGE
	diffuseColor.a = smoothstep( alphaTest, alphaTest + fwidth( diffuseColor.a ), diffuseColor.a );
	if ( diffuseColor.a == 0.0 ) discard;
	#else
	if ( diffuseColor.a < alphaTest ) discard;
	#endif
#endif`,D0=`#ifdef USE_ALPHATEST
	uniform float alphaTest;
#endif`,U0=`#ifdef USE_AOMAP
	float ambientOcclusion = ( texture2D( aoMap, vAoMapUv ).r - 1.0 ) * aoMapIntensity + 1.0;
	reflectedLight.indirectDiffuse *= ambientOcclusion;
	#if defined( USE_CLEARCOAT ) 
		clearcoatSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_SHEEN ) 
		sheenSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD )
		float dotNV = saturate( dot( geometryNormal, geometryViewDir ) );
		reflectedLight.indirectSpecular *= computeSpecularOcclusion( dotNV, ambientOcclusion, material.roughness );
	#endif
#endif`,N0=`#ifdef USE_AOMAP
	uniform sampler2D aoMap;
	uniform float aoMapIntensity;
#endif`,F0=`#ifdef USE_BATCHING
	#if ! defined( GL_ANGLE_multi_draw )
	#define gl_DrawID _gl_DrawID
	uniform int _gl_DrawID;
	#endif
	uniform highp sampler2D batchingTexture;
	uniform highp usampler2D batchingIdTexture;
	mat4 getBatchingMatrix( const in float i ) {
		int size = textureSize( batchingTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( batchingTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( batchingTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( batchingTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( batchingTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
	float getIndirectIndex( const in int i ) {
		int size = textureSize( batchingIdTexture, 0 ).x;
		int x = i % size;
		int y = i / size;
		return float( texelFetch( batchingIdTexture, ivec2( x, y ), 0 ).r );
	}
#endif
#ifdef USE_BATCHING_COLOR
	uniform sampler2D batchingColorTexture;
	vec3 getBatchingColor( const in float i ) {
		int size = textureSize( batchingColorTexture, 0 ).x;
		int j = int( i );
		int x = j % size;
		int y = j / size;
		return texelFetch( batchingColorTexture, ivec2( x, y ), 0 ).rgb;
	}
#endif`,O0=`#ifdef USE_BATCHING
	mat4 batchingMatrix = getBatchingMatrix( getIndirectIndex( gl_DrawID ) );
#endif`,B0=`vec3 transformed = vec3( position );
#ifdef USE_ALPHAHASH
	vPosition = vec3( position );
#endif`,z0=`vec3 objectNormal = vec3( normal );
#ifdef USE_TANGENT
	vec3 objectTangent = vec3( tangent.xyz );
#endif`,V0=`float G_BlinnPhong_Implicit( ) {
	return 0.25;
}
float D_BlinnPhong( const in float shininess, const in float dotNH ) {
	return RECIPROCAL_PI * ( shininess * 0.5 + 1.0 ) * pow( dotNH, shininess );
}
vec3 BRDF_BlinnPhong( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in vec3 specularColor, const in float shininess ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( specularColor, 1.0, dotVH );
	float G = G_BlinnPhong_Implicit( );
	float D = D_BlinnPhong( shininess, dotNH );
	return F * ( G * D );
} // validated`,k0=`#ifdef USE_IRIDESCENCE
	const mat3 XYZ_TO_REC709 = mat3(
		 3.2404542, -0.9692660,  0.0556434,
		-1.5371385,  1.8760108, -0.2040259,
		-0.4985314,  0.0415560,  1.0572252
	);
	vec3 Fresnel0ToIor( vec3 fresnel0 ) {
		vec3 sqrtF0 = sqrt( fresnel0 );
		return ( vec3( 1.0 ) + sqrtF0 ) / ( vec3( 1.0 ) - sqrtF0 );
	}
	vec3 IorToFresnel0( vec3 transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - vec3( incidentIor ) ) / ( transmittedIor + vec3( incidentIor ) ) );
	}
	float IorToFresnel0( float transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - incidentIor ) / ( transmittedIor + incidentIor ));
	}
	vec3 evalSensitivity( float OPD, vec3 shift ) {
		float phase = 2.0 * PI * OPD * 1.0e-9;
		vec3 val = vec3( 5.4856e-13, 4.4201e-13, 5.2481e-13 );
		vec3 pos = vec3( 1.6810e+06, 1.7953e+06, 2.2084e+06 );
		vec3 var = vec3( 4.3278e+09, 9.3046e+09, 6.6121e+09 );
		vec3 xyz = val * sqrt( 2.0 * PI * var ) * cos( pos * phase + shift ) * exp( - pow2( phase ) * var );
		xyz.x += 9.7470e-14 * sqrt( 2.0 * PI * 4.5282e+09 ) * cos( 2.2399e+06 * phase + shift[ 0 ] ) * exp( - 4.5282e+09 * pow2( phase ) );
		xyz /= 1.0685e-7;
		vec3 rgb = XYZ_TO_REC709 * xyz;
		return rgb;
	}
	vec3 evalIridescence( float outsideIOR, float eta2, float cosTheta1, float thinFilmThickness, vec3 baseF0 ) {
		vec3 I;
		float iridescenceIOR = mix( outsideIOR, eta2, smoothstep( 0.0, 0.03, thinFilmThickness ) );
		float sinTheta2Sq = pow2( outsideIOR / iridescenceIOR ) * ( 1.0 - pow2( cosTheta1 ) );
		float cosTheta2Sq = 1.0 - sinTheta2Sq;
		if ( cosTheta2Sq < 0.0 ) {
			return vec3( 1.0 );
		}
		float cosTheta2 = sqrt( cosTheta2Sq );
		float R0 = IorToFresnel0( iridescenceIOR, outsideIOR );
		float R12 = F_Schlick( R0, 1.0, cosTheta1 );
		float T121 = 1.0 - R12;
		float phi12 = 0.0;
		if ( iridescenceIOR < outsideIOR ) phi12 = PI;
		float phi21 = PI - phi12;
		vec3 baseIOR = Fresnel0ToIor( clamp( baseF0, 0.0, 0.9999 ) );		vec3 R1 = IorToFresnel0( baseIOR, iridescenceIOR );
		vec3 R23 = F_Schlick( R1, 1.0, cosTheta2 );
		vec3 phi23 = vec3( 0.0 );
		if ( baseIOR[ 0 ] < iridescenceIOR ) phi23[ 0 ] = PI;
		if ( baseIOR[ 1 ] < iridescenceIOR ) phi23[ 1 ] = PI;
		if ( baseIOR[ 2 ] < iridescenceIOR ) phi23[ 2 ] = PI;
		float OPD = 2.0 * iridescenceIOR * thinFilmThickness * cosTheta2;
		vec3 phi = vec3( phi21 ) + phi23;
		vec3 R123 = clamp( R12 * R23, 1e-5, 0.9999 );
		vec3 r123 = sqrt( R123 );
		vec3 Rs = pow2( T121 ) * R23 / ( vec3( 1.0 ) - R123 );
		vec3 C0 = R12 + Rs;
		I = C0;
		vec3 Cm = Rs - T121;
		for ( int m = 1; m <= 2; ++ m ) {
			Cm *= r123;
			vec3 Sm = 2.0 * evalSensitivity( float( m ) * OPD, float( m ) * phi );
			I += Cm * Sm;
		}
		return max( I, vec3( 0.0 ) );
	}
#endif`,G0=`#ifdef USE_BUMPMAP
	uniform sampler2D bumpMap;
	uniform float bumpScale;
	vec2 dHdxy_fwd() {
		vec2 dSTdx = dFdx( vBumpMapUv );
		vec2 dSTdy = dFdy( vBumpMapUv );
		float Hll = bumpScale * texture2D( bumpMap, vBumpMapUv ).x;
		float dBx = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdx ).x - Hll;
		float dBy = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdy ).x - Hll;
		return vec2( dBx, dBy );
	}
	vec3 perturbNormalArb( vec3 surf_pos, vec3 surf_norm, vec2 dHdxy, float faceDirection ) {
		vec3 vSigmaX = normalize( dFdx( surf_pos.xyz ) );
		vec3 vSigmaY = normalize( dFdy( surf_pos.xyz ) );
		vec3 vN = surf_norm;
		vec3 R1 = cross( vSigmaY, vN );
		vec3 R2 = cross( vN, vSigmaX );
		float fDet = dot( vSigmaX, R1 ) * faceDirection;
		vec3 vGrad = sign( fDet ) * ( dHdxy.x * R1 + dHdxy.y * R2 );
		return normalize( abs( fDet ) * surf_norm - vGrad );
	}
#endif`,H0=`#if NUM_CLIPPING_PLANES > 0
	vec4 plane;
	#ifdef ALPHA_TO_COVERAGE
		float distanceToPlane, distanceGradient;
		float clipOpacity = 1.0;
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
			distanceGradient = fwidth( distanceToPlane ) / 2.0;
			clipOpacity *= smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			if ( clipOpacity == 0.0 ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			float unionClipOpacity = 1.0;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
				distanceGradient = fwidth( distanceToPlane ) / 2.0;
				unionClipOpacity *= 1.0 - smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			}
			#pragma unroll_loop_end
			clipOpacity *= 1.0 - unionClipOpacity;
		#endif
		diffuseColor.a *= clipOpacity;
		if ( diffuseColor.a == 0.0 ) discard;
	#else
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			if ( dot( vClipPosition, plane.xyz ) > plane.w ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			bool clipped = true;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				clipped = ( dot( vClipPosition, plane.xyz ) > plane.w ) && clipped;
			}
			#pragma unroll_loop_end
			if ( clipped ) discard;
		#endif
	#endif
#endif`,W0=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
	uniform vec4 clippingPlanes[ NUM_CLIPPING_PLANES ];
#endif`,X0=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
#endif`,q0=`#if NUM_CLIPPING_PLANES > 0
	vClipPosition = - mvPosition.xyz;
#endif`,Y0=`#if defined( USE_COLOR_ALPHA )
	diffuseColor *= vColor;
#elif defined( USE_COLOR )
	diffuseColor.rgb *= vColor;
#endif`,Z0=`#if defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#elif defined( USE_COLOR )
	varying vec3 vColor;
#endif`,J0=`#if defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#elif defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	varying vec3 vColor;
#endif`,$0=`#if defined( USE_COLOR_ALPHA )
	vColor = vec4( 1.0 );
#elif defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	vColor = vec3( 1.0 );
#endif
#ifdef USE_COLOR
	vColor *= color;
#endif
#ifdef USE_INSTANCING_COLOR
	vColor.xyz *= instanceColor.xyz;
#endif
#ifdef USE_BATCHING_COLOR
	vec3 batchingColor = getBatchingColor( getIndirectIndex( gl_DrawID ) );
	vColor.xyz *= batchingColor.xyz;
#endif`,K0=`#define PI 3.141592653589793
#define PI2 6.283185307179586
#define PI_HALF 1.5707963267948966
#define RECIPROCAL_PI 0.3183098861837907
#define RECIPROCAL_PI2 0.15915494309189535
#define EPSILON 1e-6
#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
#define whiteComplement( a ) ( 1.0 - saturate( a ) )
float pow2( const in float x ) { return x*x; }
vec3 pow2( const in vec3 x ) { return x*x; }
float pow3( const in float x ) { return x*x*x; }
float pow4( const in float x ) { float x2 = x*x; return x2*x2; }
float max3( const in vec3 v ) { return max( max( v.x, v.y ), v.z ); }
float average( const in vec3 v ) { return dot( v, vec3( 0.3333333 ) ); }
highp float rand( const in vec2 uv ) {
	const highp float a = 12.9898, b = 78.233, c = 43758.5453;
	highp float dt = dot( uv.xy, vec2( a,b ) ), sn = mod( dt, PI );
	return fract( sin( sn ) * c );
}
#ifdef HIGH_PRECISION
	float precisionSafeLength( vec3 v ) { return length( v ); }
#else
	float precisionSafeLength( vec3 v ) {
		float maxComponent = max3( abs( v ) );
		return length( v / maxComponent ) * maxComponent;
	}
#endif
struct IncidentLight {
	vec3 color;
	vec3 direction;
	bool visible;
};
struct ReflectedLight {
	vec3 directDiffuse;
	vec3 directSpecular;
	vec3 indirectDiffuse;
	vec3 indirectSpecular;
};
#ifdef USE_ALPHAHASH
	varying vec3 vPosition;
#endif
vec3 transformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );
}
vec3 inverseTransformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( vec4( dir, 0.0 ) * matrix ).xyz );
}
bool isPerspectiveMatrix( mat4 m ) {
	return m[ 2 ][ 3 ] == - 1.0;
}
vec2 equirectUv( in vec3 dir ) {
	float u = atan( dir.z, dir.x ) * RECIPROCAL_PI2 + 0.5;
	float v = asin( clamp( dir.y, - 1.0, 1.0 ) ) * RECIPROCAL_PI + 0.5;
	return vec2( u, v );
}
vec3 BRDF_Lambert( const in vec3 diffuseColor ) {
	return RECIPROCAL_PI * diffuseColor;
}
vec3 F_Schlick( const in vec3 f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
}
float F_Schlick( const in float f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
} // validated`,Q0=`#ifdef ENVMAP_TYPE_CUBE_UV
	#define cubeUV_minMipLevel 4.0
	#define cubeUV_minTileSize 16.0
	float getFace( vec3 direction ) {
		vec3 absDirection = abs( direction );
		float face = - 1.0;
		if ( absDirection.x > absDirection.z ) {
			if ( absDirection.x > absDirection.y )
				face = direction.x > 0.0 ? 0.0 : 3.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		} else {
			if ( absDirection.z > absDirection.y )
				face = direction.z > 0.0 ? 2.0 : 5.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		}
		return face;
	}
	vec2 getUV( vec3 direction, float face ) {
		vec2 uv;
		if ( face == 0.0 ) {
			uv = vec2( direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 1.0 ) {
			uv = vec2( - direction.x, - direction.z ) / abs( direction.y );
		} else if ( face == 2.0 ) {
			uv = vec2( - direction.x, direction.y ) / abs( direction.z );
		} else if ( face == 3.0 ) {
			uv = vec2( - direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 4.0 ) {
			uv = vec2( - direction.x, direction.z ) / abs( direction.y );
		} else {
			uv = vec2( direction.x, direction.y ) / abs( direction.z );
		}
		return 0.5 * ( uv + 1.0 );
	}
	vec3 bilinearCubeUV( sampler2D envMap, vec3 direction, float mipInt ) {
		float face = getFace( direction );
		float filterInt = max( cubeUV_minMipLevel - mipInt, 0.0 );
		mipInt = max( mipInt, cubeUV_minMipLevel );
		float faceSize = exp2( mipInt );
		highp vec2 uv = getUV( direction, face ) * ( faceSize - 2.0 ) + 1.0;
		if ( face > 2.0 ) {
			uv.y += faceSize;
			face -= 3.0;
		}
		uv.x += face * faceSize;
		uv.x += filterInt * 3.0 * cubeUV_minTileSize;
		uv.y += 4.0 * ( exp2( CUBEUV_MAX_MIP ) - faceSize );
		uv.x *= CUBEUV_TEXEL_WIDTH;
		uv.y *= CUBEUV_TEXEL_HEIGHT;
		#ifdef texture2DGradEXT
			return texture2DGradEXT( envMap, uv, vec2( 0.0 ), vec2( 0.0 ) ).rgb;
		#else
			return texture2D( envMap, uv ).rgb;
		#endif
	}
	#define cubeUV_r0 1.0
	#define cubeUV_m0 - 2.0
	#define cubeUV_r1 0.8
	#define cubeUV_m1 - 1.0
	#define cubeUV_r4 0.4
	#define cubeUV_m4 2.0
	#define cubeUV_r5 0.305
	#define cubeUV_m5 3.0
	#define cubeUV_r6 0.21
	#define cubeUV_m6 4.0
	float roughnessToMip( float roughness ) {
		float mip = 0.0;
		if ( roughness >= cubeUV_r1 ) {
			mip = ( cubeUV_r0 - roughness ) * ( cubeUV_m1 - cubeUV_m0 ) / ( cubeUV_r0 - cubeUV_r1 ) + cubeUV_m0;
		} else if ( roughness >= cubeUV_r4 ) {
			mip = ( cubeUV_r1 - roughness ) * ( cubeUV_m4 - cubeUV_m1 ) / ( cubeUV_r1 - cubeUV_r4 ) + cubeUV_m1;
		} else if ( roughness >= cubeUV_r5 ) {
			mip = ( cubeUV_r4 - roughness ) * ( cubeUV_m5 - cubeUV_m4 ) / ( cubeUV_r4 - cubeUV_r5 ) + cubeUV_m4;
		} else if ( roughness >= cubeUV_r6 ) {
			mip = ( cubeUV_r5 - roughness ) * ( cubeUV_m6 - cubeUV_m5 ) / ( cubeUV_r5 - cubeUV_r6 ) + cubeUV_m5;
		} else {
			mip = - 2.0 * log2( 1.16 * roughness );		}
		return mip;
	}
	vec4 textureCubeUV( sampler2D envMap, vec3 sampleDir, float roughness ) {
		float mip = clamp( roughnessToMip( roughness ), cubeUV_m0, CUBEUV_MAX_MIP );
		float mipF = fract( mip );
		float mipInt = floor( mip );
		vec3 color0 = bilinearCubeUV( envMap, sampleDir, mipInt );
		if ( mipF == 0.0 ) {
			return vec4( color0, 1.0 );
		} else {
			vec3 color1 = bilinearCubeUV( envMap, sampleDir, mipInt + 1.0 );
			return vec4( mix( color0, color1, mipF ), 1.0 );
		}
	}
#endif`,j0=`vec3 transformedNormal = objectNormal;
#ifdef USE_TANGENT
	vec3 transformedTangent = objectTangent;
#endif
#ifdef USE_BATCHING
	mat3 bm = mat3( batchingMatrix );
	transformedNormal /= vec3( dot( bm[ 0 ], bm[ 0 ] ), dot( bm[ 1 ], bm[ 1 ] ), dot( bm[ 2 ], bm[ 2 ] ) );
	transformedNormal = bm * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = bm * transformedTangent;
	#endif
#endif
#ifdef USE_INSTANCING
	mat3 im = mat3( instanceMatrix );
	transformedNormal /= vec3( dot( im[ 0 ], im[ 0 ] ), dot( im[ 1 ], im[ 1 ] ), dot( im[ 2 ], im[ 2 ] ) );
	transformedNormal = im * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = im * transformedTangent;
	#endif
#endif
transformedNormal = normalMatrix * transformedNormal;
#ifdef FLIP_SIDED
	transformedNormal = - transformedNormal;
#endif
#ifdef USE_TANGENT
	transformedTangent = ( modelViewMatrix * vec4( transformedTangent, 0.0 ) ).xyz;
	#ifdef FLIP_SIDED
		transformedTangent = - transformedTangent;
	#endif
#endif`,eh=`#ifdef USE_DISPLACEMENTMAP
	uniform sampler2D displacementMap;
	uniform float displacementScale;
	uniform float displacementBias;
#endif`,th=`#ifdef USE_DISPLACEMENTMAP
	transformed += normalize( objectNormal ) * ( texture2D( displacementMap, vDisplacementMapUv ).x * displacementScale + displacementBias );
#endif`,nh=`#ifdef USE_EMISSIVEMAP
	vec4 emissiveColor = texture2D( emissiveMap, vEmissiveMapUv );
	#ifdef DECODE_VIDEO_TEXTURE_EMISSIVE
		emissiveColor = sRGBTransferEOTF( emissiveColor );
	#endif
	totalEmissiveRadiance *= emissiveColor.rgb;
#endif`,ih=`#ifdef USE_EMISSIVEMAP
	uniform sampler2D emissiveMap;
#endif`,sh="gl_FragColor = linearToOutputTexel( gl_FragColor );",rh=`vec4 LinearTransferOETF( in vec4 value ) {
	return value;
}
vec4 sRGBTransferEOTF( in vec4 value ) {
	return vec4( mix( pow( value.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), value.rgb * 0.0773993808, vec3( lessThanEqual( value.rgb, vec3( 0.04045 ) ) ) ), value.a );
}
vec4 sRGBTransferOETF( in vec4 value ) {
	return vec4( mix( pow( value.rgb, vec3( 0.41666 ) ) * 1.055 - vec3( 0.055 ), value.rgb * 12.92, vec3( lessThanEqual( value.rgb, vec3( 0.0031308 ) ) ) ), value.a );
}`,ah=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vec3 cameraToFrag;
		if ( isOrthographic ) {
			cameraToFrag = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToFrag = normalize( vWorldPosition - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vec3 reflectVec = reflect( cameraToFrag, worldNormal );
		#else
			vec3 reflectVec = refract( cameraToFrag, worldNormal, refractionRatio );
		#endif
	#else
		vec3 reflectVec = vReflect;
	#endif
	#ifdef ENVMAP_TYPE_CUBE
		vec4 envColor = textureCube( envMap, envMapRotation * vec3( flipEnvMap * reflectVec.x, reflectVec.yz ) );
	#else
		vec4 envColor = vec4( 0.0 );
	#endif
	#ifdef ENVMAP_BLENDING_MULTIPLY
		outgoingLight = mix( outgoingLight, outgoingLight * envColor.xyz, specularStrength * reflectivity );
	#elif defined( ENVMAP_BLENDING_MIX )
		outgoingLight = mix( outgoingLight, envColor.xyz, specularStrength * reflectivity );
	#elif defined( ENVMAP_BLENDING_ADD )
		outgoingLight += envColor.xyz * specularStrength * reflectivity;
	#endif
#endif`,oh=`#ifdef USE_ENVMAP
	uniform float envMapIntensity;
	uniform float flipEnvMap;
	uniform mat3 envMapRotation;
	#ifdef ENVMAP_TYPE_CUBE
		uniform samplerCube envMap;
	#else
		uniform sampler2D envMap;
	#endif
#endif`,ch=`#ifdef USE_ENVMAP
	uniform float reflectivity;
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		varying vec3 vWorldPosition;
		uniform float refractionRatio;
	#else
		varying vec3 vReflect;
	#endif
#endif`,lh=`#ifdef USE_ENVMAP
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		
		varying vec3 vWorldPosition;
	#else
		varying vec3 vReflect;
		uniform float refractionRatio;
	#endif
#endif`,hh=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vWorldPosition = worldPosition.xyz;
	#else
		vec3 cameraToVertex;
		if ( isOrthographic ) {
			cameraToVertex = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToVertex = normalize( worldPosition.xyz - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vReflect = reflect( cameraToVertex, worldNormal );
		#else
			vReflect = refract( cameraToVertex, worldNormal, refractionRatio );
		#endif
	#endif
#endif`,uh=`#ifdef USE_FOG
	vFogDepth = - mvPosition.z;
#endif`,dh=`#ifdef USE_FOG
	varying float vFogDepth;
#endif`,fh=`#ifdef USE_FOG
	#ifdef FOG_EXP2
		float fogFactor = 1.0 - exp( - fogDensity * fogDensity * vFogDepth * vFogDepth );
	#else
		float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );
	#endif
	gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );
#endif`,ph=`#ifdef USE_FOG
	uniform vec3 fogColor;
	varying float vFogDepth;
	#ifdef FOG_EXP2
		uniform float fogDensity;
	#else
		uniform float fogNear;
		uniform float fogFar;
	#endif
#endif`,mh=`#ifdef USE_GRADIENTMAP
	uniform sampler2D gradientMap;
#endif
vec3 getGradientIrradiance( vec3 normal, vec3 lightDirection ) {
	float dotNL = dot( normal, lightDirection );
	vec2 coord = vec2( dotNL * 0.5 + 0.5, 0.0 );
	#ifdef USE_GRADIENTMAP
		return vec3( texture2D( gradientMap, coord ).r );
	#else
		vec2 fw = fwidth( coord ) * 0.5;
		return mix( vec3( 0.7 ), vec3( 1.0 ), smoothstep( 0.7 - fw.x, 0.7 + fw.x, coord.x ) );
	#endif
}`,xh=`#ifdef USE_LIGHTMAP
	uniform sampler2D lightMap;
	uniform float lightMapIntensity;
#endif`,gh=`LambertMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularStrength = specularStrength;`,_h=`varying vec3 vViewPosition;
struct LambertMaterial {
	vec3 diffuseColor;
	float specularStrength;
};
void RE_Direct_Lambert( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Lambert( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Lambert
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Lambert`,vh=`uniform bool receiveShadow;
uniform vec3 ambientLightColor;
#if defined( USE_LIGHT_PROBES )
	uniform vec3 lightProbe[ 9 ];
#endif
vec3 shGetIrradianceAt( in vec3 normal, in vec3 shCoefficients[ 9 ] ) {
	float x = normal.x, y = normal.y, z = normal.z;
	vec3 result = shCoefficients[ 0 ] * 0.886227;
	result += shCoefficients[ 1 ] * 2.0 * 0.511664 * y;
	result += shCoefficients[ 2 ] * 2.0 * 0.511664 * z;
	result += shCoefficients[ 3 ] * 2.0 * 0.511664 * x;
	result += shCoefficients[ 4 ] * 2.0 * 0.429043 * x * y;
	result += shCoefficients[ 5 ] * 2.0 * 0.429043 * y * z;
	result += shCoefficients[ 6 ] * ( 0.743125 * z * z - 0.247708 );
	result += shCoefficients[ 7 ] * 2.0 * 0.429043 * x * z;
	result += shCoefficients[ 8 ] * 0.429043 * ( x * x - y * y );
	return result;
}
vec3 getLightProbeIrradiance( const in vec3 lightProbe[ 9 ], const in vec3 normal ) {
	vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
	vec3 irradiance = shGetIrradianceAt( worldNormal, lightProbe );
	return irradiance;
}
vec3 getAmbientLightIrradiance( const in vec3 ambientLightColor ) {
	vec3 irradiance = ambientLightColor;
	return irradiance;
}
float getDistanceAttenuation( const in float lightDistance, const in float cutoffDistance, const in float decayExponent ) {
	float distanceFalloff = 1.0 / max( pow( lightDistance, decayExponent ), 0.01 );
	if ( cutoffDistance > 0.0 ) {
		distanceFalloff *= pow2( saturate( 1.0 - pow4( lightDistance / cutoffDistance ) ) );
	}
	return distanceFalloff;
}
float getSpotAttenuation( const in float coneCosine, const in float penumbraCosine, const in float angleCosine ) {
	return smoothstep( coneCosine, penumbraCosine, angleCosine );
}
#if NUM_DIR_LIGHTS > 0
	struct DirectionalLight {
		vec3 direction;
		vec3 color;
	};
	uniform DirectionalLight directionalLights[ NUM_DIR_LIGHTS ];
	void getDirectionalLightInfo( const in DirectionalLight directionalLight, out IncidentLight light ) {
		light.color = directionalLight.color;
		light.direction = directionalLight.direction;
		light.visible = true;
	}
#endif
#if NUM_POINT_LIGHTS > 0
	struct PointLight {
		vec3 position;
		vec3 color;
		float distance;
		float decay;
	};
	uniform PointLight pointLights[ NUM_POINT_LIGHTS ];
	void getPointLightInfo( const in PointLight pointLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = pointLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float lightDistance = length( lVector );
		light.color = pointLight.color;
		light.color *= getDistanceAttenuation( lightDistance, pointLight.distance, pointLight.decay );
		light.visible = ( light.color != vec3( 0.0 ) );
	}
#endif
#if NUM_SPOT_LIGHTS > 0
	struct SpotLight {
		vec3 position;
		vec3 direction;
		vec3 color;
		float distance;
		float decay;
		float coneCos;
		float penumbraCos;
	};
	uniform SpotLight spotLights[ NUM_SPOT_LIGHTS ];
	void getSpotLightInfo( const in SpotLight spotLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = spotLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float angleCos = dot( light.direction, spotLight.direction );
		float spotAttenuation = getSpotAttenuation( spotLight.coneCos, spotLight.penumbraCos, angleCos );
		if ( spotAttenuation > 0.0 ) {
			float lightDistance = length( lVector );
			light.color = spotLight.color * spotAttenuation;
			light.color *= getDistanceAttenuation( lightDistance, spotLight.distance, spotLight.decay );
			light.visible = ( light.color != vec3( 0.0 ) );
		} else {
			light.color = vec3( 0.0 );
			light.visible = false;
		}
	}
#endif
#if NUM_RECT_AREA_LIGHTS > 0
	struct RectAreaLight {
		vec3 color;
		vec3 position;
		vec3 halfWidth;
		vec3 halfHeight;
	};
	uniform sampler2D ltc_1;	uniform sampler2D ltc_2;
	uniform RectAreaLight rectAreaLights[ NUM_RECT_AREA_LIGHTS ];
#endif
#if NUM_HEMI_LIGHTS > 0
	struct HemisphereLight {
		vec3 direction;
		vec3 skyColor;
		vec3 groundColor;
	};
	uniform HemisphereLight hemisphereLights[ NUM_HEMI_LIGHTS ];
	vec3 getHemisphereLightIrradiance( const in HemisphereLight hemiLight, const in vec3 normal ) {
		float dotNL = dot( normal, hemiLight.direction );
		float hemiDiffuseWeight = 0.5 * dotNL + 0.5;
		vec3 irradiance = mix( hemiLight.groundColor, hemiLight.skyColor, hemiDiffuseWeight );
		return irradiance;
	}
#endif`,yh=`#ifdef USE_ENVMAP
	vec3 getIBLIrradiance( const in vec3 normal ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * worldNormal, 1.0 );
			return PI * envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	vec3 getIBLRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 reflectVec = reflect( - viewDir, normal );
			reflectVec = normalize( mix( reflectVec, normal, pow4( roughness ) ) );
			reflectVec = inverseTransformDirection( reflectVec, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );
			return envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	#ifdef USE_ANISOTROPY
		vec3 getIBLAnisotropyRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
			#ifdef ENVMAP_TYPE_CUBE_UV
				vec3 bentNormal = cross( bitangent, viewDir );
				bentNormal = normalize( cross( bentNormal, bitangent ) );
				bentNormal = normalize( mix( bentNormal, normal, pow2( pow2( 1.0 - anisotropy * ( 1.0 - roughness ) ) ) ) );
				return getIBLRadiance( viewDir, bentNormal, roughness );
			#else
				return vec3( 0.0 );
			#endif
		}
	#endif
#endif`,bh=`ToonMaterial material;
material.diffuseColor = diffuseColor.rgb;`,Mh=`varying vec3 vViewPosition;
struct ToonMaterial {
	vec3 diffuseColor;
};
void RE_Direct_Toon( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 irradiance = getGradientIrradiance( geometryNormal, directLight.direction ) * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Toon( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Toon
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Toon`,Sh=`BlinnPhongMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularColor = specular;
material.specularShininess = shininess;
material.specularStrength = specularStrength;`,Th=`varying vec3 vViewPosition;
struct BlinnPhongMaterial {
	vec3 diffuseColor;
	vec3 specularColor;
	float specularShininess;
	float specularStrength;
};
void RE_Direct_BlinnPhong( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
	reflectedLight.directSpecular += irradiance * BRDF_BlinnPhong( directLight.direction, geometryViewDir, geometryNormal, material.specularColor, material.specularShininess ) * material.specularStrength;
}
void RE_IndirectDiffuse_BlinnPhong( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_BlinnPhong
#define RE_IndirectDiffuse		RE_IndirectDiffuse_BlinnPhong`,wh=`PhysicalMaterial material;
material.diffuseColor = diffuseColor.rgb * ( 1.0 - metalnessFactor );
vec3 dxy = max( abs( dFdx( nonPerturbedNormal ) ), abs( dFdy( nonPerturbedNormal ) ) );
float geometryRoughness = max( max( dxy.x, dxy.y ), dxy.z );
material.roughness = max( roughnessFactor, 0.0525 );material.roughness += geometryRoughness;
material.roughness = min( material.roughness, 1.0 );
#ifdef IOR
	material.ior = ior;
	#ifdef USE_SPECULAR
		float specularIntensityFactor = specularIntensity;
		vec3 specularColorFactor = specularColor;
		#ifdef USE_SPECULAR_COLORMAP
			specularColorFactor *= texture2D( specularColorMap, vSpecularColorMapUv ).rgb;
		#endif
		#ifdef USE_SPECULAR_INTENSITYMAP
			specularIntensityFactor *= texture2D( specularIntensityMap, vSpecularIntensityMapUv ).a;
		#endif
		material.specularF90 = mix( specularIntensityFactor, 1.0, metalnessFactor );
	#else
		float specularIntensityFactor = 1.0;
		vec3 specularColorFactor = vec3( 1.0 );
		material.specularF90 = 1.0;
	#endif
	material.specularColor = mix( min( pow2( ( material.ior - 1.0 ) / ( material.ior + 1.0 ) ) * specularColorFactor, vec3( 1.0 ) ) * specularIntensityFactor, diffuseColor.rgb, metalnessFactor );
#else
	material.specularColor = mix( vec3( 0.04 ), diffuseColor.rgb, metalnessFactor );
	material.specularF90 = 1.0;
#endif
#ifdef USE_CLEARCOAT
	material.clearcoat = clearcoat;
	material.clearcoatRoughness = clearcoatRoughness;
	material.clearcoatF0 = vec3( 0.04 );
	material.clearcoatF90 = 1.0;
	#ifdef USE_CLEARCOATMAP
		material.clearcoat *= texture2D( clearcoatMap, vClearcoatMapUv ).x;
	#endif
	#ifdef USE_CLEARCOAT_ROUGHNESSMAP
		material.clearcoatRoughness *= texture2D( clearcoatRoughnessMap, vClearcoatRoughnessMapUv ).y;
	#endif
	material.clearcoat = saturate( material.clearcoat );	material.clearcoatRoughness = max( material.clearcoatRoughness, 0.0525 );
	material.clearcoatRoughness += geometryRoughness;
	material.clearcoatRoughness = min( material.clearcoatRoughness, 1.0 );
#endif
#ifdef USE_DISPERSION
	material.dispersion = dispersion;
#endif
#ifdef USE_IRIDESCENCE
	material.iridescence = iridescence;
	material.iridescenceIOR = iridescenceIOR;
	#ifdef USE_IRIDESCENCEMAP
		material.iridescence *= texture2D( iridescenceMap, vIridescenceMapUv ).r;
	#endif
	#ifdef USE_IRIDESCENCE_THICKNESSMAP
		material.iridescenceThickness = (iridescenceThicknessMaximum - iridescenceThicknessMinimum) * texture2D( iridescenceThicknessMap, vIridescenceThicknessMapUv ).g + iridescenceThicknessMinimum;
	#else
		material.iridescenceThickness = iridescenceThicknessMaximum;
	#endif
#endif
#ifdef USE_SHEEN
	material.sheenColor = sheenColor;
	#ifdef USE_SHEEN_COLORMAP
		material.sheenColor *= texture2D( sheenColorMap, vSheenColorMapUv ).rgb;
	#endif
	material.sheenRoughness = clamp( sheenRoughness, 0.07, 1.0 );
	#ifdef USE_SHEEN_ROUGHNESSMAP
		material.sheenRoughness *= texture2D( sheenRoughnessMap, vSheenRoughnessMapUv ).a;
	#endif
#endif
#ifdef USE_ANISOTROPY
	#ifdef USE_ANISOTROPYMAP
		mat2 anisotropyMat = mat2( anisotropyVector.x, anisotropyVector.y, - anisotropyVector.y, anisotropyVector.x );
		vec3 anisotropyPolar = texture2D( anisotropyMap, vAnisotropyMapUv ).rgb;
		vec2 anisotropyV = anisotropyMat * normalize( 2.0 * anisotropyPolar.rg - vec2( 1.0 ) ) * anisotropyPolar.b;
	#else
		vec2 anisotropyV = anisotropyVector;
	#endif
	material.anisotropy = length( anisotropyV );
	if( material.anisotropy == 0.0 ) {
		anisotropyV = vec2( 1.0, 0.0 );
	} else {
		anisotropyV /= material.anisotropy;
		material.anisotropy = saturate( material.anisotropy );
	}
	material.alphaT = mix( pow2( material.roughness ), 1.0, pow2( material.anisotropy ) );
	material.anisotropyT = tbn[ 0 ] * anisotropyV.x + tbn[ 1 ] * anisotropyV.y;
	material.anisotropyB = tbn[ 1 ] * anisotropyV.x - tbn[ 0 ] * anisotropyV.y;
#endif`,Ah=`uniform sampler2D dfgLUT;
struct PhysicalMaterial {
	vec3 diffuseColor;
	float roughness;
	vec3 specularColor;
	float specularF90;
	float dispersion;
	#ifdef USE_CLEARCOAT
		float clearcoat;
		float clearcoatRoughness;
		vec3 clearcoatF0;
		float clearcoatF90;
	#endif
	#ifdef USE_IRIDESCENCE
		float iridescence;
		float iridescenceIOR;
		float iridescenceThickness;
		vec3 iridescenceFresnel;
		vec3 iridescenceF0;
	#endif
	#ifdef USE_SHEEN
		vec3 sheenColor;
		float sheenRoughness;
	#endif
	#ifdef IOR
		float ior;
	#endif
	#ifdef USE_TRANSMISSION
		float transmission;
		float transmissionAlpha;
		float thickness;
		float attenuationDistance;
		vec3 attenuationColor;
	#endif
	#ifdef USE_ANISOTROPY
		float anisotropy;
		float alphaT;
		vec3 anisotropyT;
		vec3 anisotropyB;
	#endif
};
vec3 clearcoatSpecularDirect = vec3( 0.0 );
vec3 clearcoatSpecularIndirect = vec3( 0.0 );
vec3 sheenSpecularDirect = vec3( 0.0 );
vec3 sheenSpecularIndirect = vec3(0.0 );
vec3 Schlick_to_F0( const in vec3 f, const in float f90, const in float dotVH ) {
    float x = clamp( 1.0 - dotVH, 0.0, 1.0 );
    float x2 = x * x;
    float x5 = clamp( x * x2 * x2, 0.0, 0.9999 );
    return ( f - vec3( f90 ) * x5 ) / ( 1.0 - x5 );
}
float V_GGX_SmithCorrelated( const in float alpha, const in float dotNL, const in float dotNV ) {
	float a2 = pow2( alpha );
	float gv = dotNL * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNV ) );
	float gl = dotNV * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNL ) );
	return 0.5 / max( gv + gl, EPSILON );
}
float D_GGX( const in float alpha, const in float dotNH ) {
	float a2 = pow2( alpha );
	float denom = pow2( dotNH ) * ( a2 - 1.0 ) + 1.0;
	return RECIPROCAL_PI * a2 / pow2( denom );
}
#ifdef USE_ANISOTROPY
	float V_GGX_SmithCorrelated_Anisotropic( const in float alphaT, const in float alphaB, const in float dotTV, const in float dotBV, const in float dotTL, const in float dotBL, const in float dotNV, const in float dotNL ) {
		float gv = dotNL * length( vec3( alphaT * dotTV, alphaB * dotBV, dotNV ) );
		float gl = dotNV * length( vec3( alphaT * dotTL, alphaB * dotBL, dotNL ) );
		float v = 0.5 / ( gv + gl );
		return saturate(v);
	}
	float D_GGX_Anisotropic( const in float alphaT, const in float alphaB, const in float dotNH, const in float dotTH, const in float dotBH ) {
		float a2 = alphaT * alphaB;
		highp vec3 v = vec3( alphaB * dotTH, alphaT * dotBH, a2 * dotNH );
		highp float v2 = dot( v, v );
		float w2 = a2 / v2;
		return RECIPROCAL_PI * a2 * pow2 ( w2 );
	}
#endif
#ifdef USE_CLEARCOAT
	vec3 BRDF_GGX_Clearcoat( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material) {
		vec3 f0 = material.clearcoatF0;
		float f90 = material.clearcoatF90;
		float roughness = material.clearcoatRoughness;
		float alpha = pow2( roughness );
		vec3 halfDir = normalize( lightDir + viewDir );
		float dotNL = saturate( dot( normal, lightDir ) );
		float dotNV = saturate( dot( normal, viewDir ) );
		float dotNH = saturate( dot( normal, halfDir ) );
		float dotVH = saturate( dot( viewDir, halfDir ) );
		vec3 F = F_Schlick( f0, f90, dotVH );
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
		return F * ( V * D );
	}
#endif
vec3 BRDF_GGX( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material ) {
	vec3 f0 = material.specularColor;
	float f90 = material.specularF90;
	float roughness = material.roughness;
	float alpha = pow2( roughness );
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( f0, f90, dotVH );
	#ifdef USE_IRIDESCENCE
		F = mix( F, material.iridescenceFresnel, material.iridescence );
	#endif
	#ifdef USE_ANISOTROPY
		float dotTL = dot( material.anisotropyT, lightDir );
		float dotTV = dot( material.anisotropyT, viewDir );
		float dotTH = dot( material.anisotropyT, halfDir );
		float dotBL = dot( material.anisotropyB, lightDir );
		float dotBV = dot( material.anisotropyB, viewDir );
		float dotBH = dot( material.anisotropyB, halfDir );
		float V = V_GGX_SmithCorrelated_Anisotropic( material.alphaT, alpha, dotTV, dotBV, dotTL, dotBL, dotNV, dotNL );
		float D = D_GGX_Anisotropic( material.alphaT, alpha, dotNH, dotTH, dotBH );
	#else
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
	#endif
	return F * ( V * D );
}
vec2 LTC_Uv( const in vec3 N, const in vec3 V, const in float roughness ) {
	const float LUT_SIZE = 64.0;
	const float LUT_SCALE = ( LUT_SIZE - 1.0 ) / LUT_SIZE;
	const float LUT_BIAS = 0.5 / LUT_SIZE;
	float dotNV = saturate( dot( N, V ) );
	vec2 uv = vec2( roughness, sqrt( 1.0 - dotNV ) );
	uv = uv * LUT_SCALE + LUT_BIAS;
	return uv;
}
float LTC_ClippedSphereFormFactor( const in vec3 f ) {
	float l = length( f );
	return max( ( l * l + f.z ) / ( l + 1.0 ), 0.0 );
}
vec3 LTC_EdgeVectorFormFactor( const in vec3 v1, const in vec3 v2 ) {
	float x = dot( v1, v2 );
	float y = abs( x );
	float a = 0.8543985 + ( 0.4965155 + 0.0145206 * y ) * y;
	float b = 3.4175940 + ( 4.1616724 + y ) * y;
	float v = a / b;
	float theta_sintheta = ( x > 0.0 ) ? v : 0.5 * inversesqrt( max( 1.0 - x * x, 1e-7 ) ) - v;
	return cross( v1, v2 ) * theta_sintheta;
}
vec3 LTC_Evaluate( const in vec3 N, const in vec3 V, const in vec3 P, const in mat3 mInv, const in vec3 rectCoords[ 4 ] ) {
	vec3 v1 = rectCoords[ 1 ] - rectCoords[ 0 ];
	vec3 v2 = rectCoords[ 3 ] - rectCoords[ 0 ];
	vec3 lightNormal = cross( v1, v2 );
	if( dot( lightNormal, P - rectCoords[ 0 ] ) < 0.0 ) return vec3( 0.0 );
	vec3 T1, T2;
	T1 = normalize( V - N * dot( V, N ) );
	T2 = - cross( N, T1 );
	mat3 mat = mInv * transpose( mat3( T1, T2, N ) );
	vec3 coords[ 4 ];
	coords[ 0 ] = mat * ( rectCoords[ 0 ] - P );
	coords[ 1 ] = mat * ( rectCoords[ 1 ] - P );
	coords[ 2 ] = mat * ( rectCoords[ 2 ] - P );
	coords[ 3 ] = mat * ( rectCoords[ 3 ] - P );
	coords[ 0 ] = normalize( coords[ 0 ] );
	coords[ 1 ] = normalize( coords[ 1 ] );
	coords[ 2 ] = normalize( coords[ 2 ] );
	coords[ 3 ] = normalize( coords[ 3 ] );
	vec3 vectorFormFactor = vec3( 0.0 );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 0 ], coords[ 1 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 1 ], coords[ 2 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 2 ], coords[ 3 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 3 ], coords[ 0 ] );
	float result = LTC_ClippedSphereFormFactor( vectorFormFactor );
	return vec3( result );
}
#if defined( USE_SHEEN )
float D_Charlie( float roughness, float dotNH ) {
	float alpha = pow2( roughness );
	float invAlpha = 1.0 / alpha;
	float cos2h = dotNH * dotNH;
	float sin2h = max( 1.0 - cos2h, 0.0078125 );
	return ( 2.0 + invAlpha ) * pow( sin2h, invAlpha * 0.5 ) / ( 2.0 * PI );
}
float V_Neubelt( float dotNV, float dotNL ) {
	return saturate( 1.0 / ( 4.0 * ( dotNL + dotNV - dotNL * dotNV ) ) );
}
vec3 BRDF_Sheen( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, vec3 sheenColor, const in float sheenRoughness ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float D = D_Charlie( sheenRoughness, dotNH );
	float V = V_Neubelt( dotNV, dotNL );
	return sheenColor * ( D * V );
}
#endif
float IBLSheenBRDF( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	float r2 = roughness * roughness;
	float a = roughness < 0.25 ? -339.2 * r2 + 161.4 * roughness - 25.9 : -8.48 * r2 + 14.3 * roughness - 9.95;
	float b = roughness < 0.25 ? 44.0 * r2 - 23.7 * roughness + 3.26 : 1.97 * r2 - 3.27 * roughness + 0.72;
	float DG = exp( a * dotNV + b ) + ( roughness < 0.25 ? 0.0 : 0.1 * ( roughness - 0.25 ) );
	return saturate( DG * RECIPROCAL_PI );
}
vec2 DFGApprox( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	vec2 uv = vec2( roughness, dotNV );
	return texture2D( dfgLUT, uv ).rg;
}
vec3 EnvironmentBRDF( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness ) {
	vec2 fab = DFGApprox( normal, viewDir, roughness );
	return specularColor * fab.x + specularF90 * fab.y;
}
#ifdef USE_IRIDESCENCE
void computeMultiscatteringIridescence( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float iridescence, const in vec3 iridescenceF0, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#else
void computeMultiscattering( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#endif
	vec2 fab = DFGApprox( normal, viewDir, roughness );
	#ifdef USE_IRIDESCENCE
		vec3 Fr = mix( specularColor, iridescenceF0, iridescence );
	#else
		vec3 Fr = specularColor;
	#endif
	vec3 FssEss = Fr * fab.x + specularF90 * fab.y;
	float Ess = fab.x + fab.y;
	float Ems = 1.0 - Ess;
	vec3 Favg = Fr + ( 1.0 - Fr ) * 0.047619;	vec3 Fms = FssEss * Favg / ( 1.0 - Ems * Favg );
	singleScatter += FssEss;
	multiScatter += Fms * Ems;
}
vec3 BRDF_GGX_Multiscatter( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material ) {
	vec3 singleScatter = BRDF_GGX( lightDir, viewDir, normal, material );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	vec2 dfgV = DFGApprox( vec3(0.0, 0.0, 1.0), vec3(sqrt(1.0 - dotNV * dotNV), 0.0, dotNV), material.roughness );
	vec2 dfgL = DFGApprox( vec3(0.0, 0.0, 1.0), vec3(sqrt(1.0 - dotNL * dotNL), 0.0, dotNL), material.roughness );
	vec3 FssEss_V = material.specularColor * dfgV.x + material.specularF90 * dfgV.y;
	vec3 FssEss_L = material.specularColor * dfgL.x + material.specularF90 * dfgL.y;
	float Ess_V = dfgV.x + dfgV.y;
	float Ess_L = dfgL.x + dfgL.y;
	float Ems_V = 1.0 - Ess_V;
	float Ems_L = 1.0 - Ess_L;
	vec3 Favg = material.specularColor + ( 1.0 - material.specularColor ) * 0.047619;
	vec3 Fms = FssEss_V * FssEss_L * Favg / ( 1.0 - Ems_V * Ems_L * Favg * Favg + EPSILON );
	float compensationFactor = Ems_V * Ems_L;
	vec3 multiScatter = Fms * compensationFactor;
	return singleScatter + multiScatter;
}
#if NUM_RECT_AREA_LIGHTS > 0
	void RE_Direct_RectArea_Physical( const in RectAreaLight rectAreaLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
		vec3 normal = geometryNormal;
		vec3 viewDir = geometryViewDir;
		vec3 position = geometryPosition;
		vec3 lightPos = rectAreaLight.position;
		vec3 halfWidth = rectAreaLight.halfWidth;
		vec3 halfHeight = rectAreaLight.halfHeight;
		vec3 lightColor = rectAreaLight.color;
		float roughness = material.roughness;
		vec3 rectCoords[ 4 ];
		rectCoords[ 0 ] = lightPos + halfWidth - halfHeight;		rectCoords[ 1 ] = lightPos - halfWidth - halfHeight;
		rectCoords[ 2 ] = lightPos - halfWidth + halfHeight;
		rectCoords[ 3 ] = lightPos + halfWidth + halfHeight;
		vec2 uv = LTC_Uv( normal, viewDir, roughness );
		vec4 t1 = texture2D( ltc_1, uv );
		vec4 t2 = texture2D( ltc_2, uv );
		mat3 mInv = mat3(
			vec3( t1.x, 0, t1.y ),
			vec3(    0, 1,    0 ),
			vec3( t1.z, 0, t1.w )
		);
		vec3 fresnel = ( material.specularColor * t2.x + ( vec3( 1.0 ) - material.specularColor ) * t2.y );
		reflectedLight.directSpecular += lightColor * fresnel * LTC_Evaluate( normal, viewDir, position, mInv, rectCoords );
		reflectedLight.directDiffuse += lightColor * material.diffuseColor * LTC_Evaluate( normal, viewDir, position, mat3( 1.0 ), rectCoords );
	}
#endif
void RE_Direct_Physical( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	#ifdef USE_CLEARCOAT
		float dotNLcc = saturate( dot( geometryClearcoatNormal, directLight.direction ) );
		vec3 ccIrradiance = dotNLcc * directLight.color;
		clearcoatSpecularDirect += ccIrradiance * BRDF_GGX_Clearcoat( directLight.direction, geometryViewDir, geometryClearcoatNormal, material );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularDirect += irradiance * BRDF_Sheen( directLight.direction, geometryViewDir, geometryNormal, material.sheenColor, material.sheenRoughness );
	#endif
	reflectedLight.directSpecular += irradiance * BRDF_GGX_Multiscatter( directLight.direction, geometryViewDir, geometryNormal, material );
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Physical( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectSpecular_Physical( const in vec3 radiance, const in vec3 irradiance, const in vec3 clearcoatRadiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
	#ifdef USE_CLEARCOAT
		clearcoatSpecularIndirect += clearcoatRadiance * EnvironmentBRDF( geometryClearcoatNormal, geometryViewDir, material.clearcoatF0, material.clearcoatF90, material.clearcoatRoughness );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularIndirect += irradiance * material.sheenColor * IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
	#endif
	vec3 singleScattering = vec3( 0.0 );
	vec3 multiScattering = vec3( 0.0 );
	vec3 cosineWeightedIrradiance = irradiance * RECIPROCAL_PI;
	#ifdef USE_IRIDESCENCE
		computeMultiscatteringIridescence( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.iridescence, material.iridescenceFresnel, material.roughness, singleScattering, multiScattering );
	#else
		computeMultiscattering( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.roughness, singleScattering, multiScattering );
	#endif
	vec3 totalScattering = singleScattering + multiScattering;
	vec3 diffuse = material.diffuseColor * ( 1.0 - max( max( totalScattering.r, totalScattering.g ), totalScattering.b ) );
	reflectedLight.indirectSpecular += radiance * singleScattering;
	reflectedLight.indirectSpecular += multiScattering * cosineWeightedIrradiance;
	reflectedLight.indirectDiffuse += diffuse * cosineWeightedIrradiance;
}
#define RE_Direct				RE_Direct_Physical
#define RE_Direct_RectArea		RE_Direct_RectArea_Physical
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Physical
#define RE_IndirectSpecular		RE_IndirectSpecular_Physical
float computeSpecularOcclusion( const in float dotNV, const in float ambientOcclusion, const in float roughness ) {
	return saturate( pow( dotNV + ambientOcclusion, exp2( - 16.0 * roughness - 1.0 ) ) - 1.0 + ambientOcclusion );
}`,Eh=`
vec3 geometryPosition = - vViewPosition;
vec3 geometryNormal = normal;
vec3 geometryViewDir = ( isOrthographic ) ? vec3( 0, 0, 1 ) : normalize( vViewPosition );
vec3 geometryClearcoatNormal = vec3( 0.0 );
#ifdef USE_CLEARCOAT
	geometryClearcoatNormal = clearcoatNormal;
#endif
#ifdef USE_IRIDESCENCE
	float dotNVi = saturate( dot( normal, geometryViewDir ) );
	if ( material.iridescenceThickness == 0.0 ) {
		material.iridescence = 0.0;
	} else {
		material.iridescence = saturate( material.iridescence );
	}
	if ( material.iridescence > 0.0 ) {
		material.iridescenceFresnel = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.specularColor );
		material.iridescenceF0 = Schlick_to_F0( material.iridescenceFresnel, 1.0, dotNVi );
	}
#endif
IncidentLight directLight;
#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )
	PointLight pointLight;
	#if defined( USE_SHADOWMAP ) && NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) {
		pointLight = pointLights[ i ];
		getPointLightInfo( pointLight, geometryPosition, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_POINT_LIGHT_SHADOWS )
		pointLightShadow = pointLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getPointShadow( pointShadowMap[ i ], pointLightShadow.shadowMapSize, pointLightShadow.shadowIntensity, pointLightShadow.shadowBias, pointLightShadow.shadowRadius, vPointShadowCoord[ i ], pointLightShadow.shadowCameraNear, pointLightShadow.shadowCameraFar ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct )
	SpotLight spotLight;
	vec4 spotColor;
	vec3 spotLightCoord;
	bool inSpotLightMap;
	#if defined( USE_SHADOWMAP ) && NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHTS; i ++ ) {
		spotLight = spotLights[ i ];
		getSpotLightInfo( spotLight, geometryPosition, directLight );
		#if ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#define SPOT_LIGHT_MAP_INDEX UNROLLED_LOOP_INDEX
		#elif ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		#define SPOT_LIGHT_MAP_INDEX NUM_SPOT_LIGHT_MAPS
		#else
		#define SPOT_LIGHT_MAP_INDEX ( UNROLLED_LOOP_INDEX - NUM_SPOT_LIGHT_SHADOWS + NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#endif
		#if ( SPOT_LIGHT_MAP_INDEX < NUM_SPOT_LIGHT_MAPS )
			spotLightCoord = vSpotLightCoord[ i ].xyz / vSpotLightCoord[ i ].w;
			inSpotLightMap = all( lessThan( abs( spotLightCoord * 2. - 1. ), vec3( 1.0 ) ) );
			spotColor = texture2D( spotLightMap[ SPOT_LIGHT_MAP_INDEX ], spotLightCoord.xy );
			directLight.color = inSpotLightMap ? directLight.color * spotColor.rgb : directLight.color;
		#endif
		#undef SPOT_LIGHT_MAP_INDEX
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		spotLightShadow = spotLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( spotShadowMap[ i ], spotLightShadow.shadowMapSize, spotLightShadow.shadowIntensity, spotLightShadow.shadowBias, spotLightShadow.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
	DirectionalLight directionalLight;
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHTS; i ++ ) {
		directionalLight = directionalLights[ i ];
		getDirectionalLightInfo( directionalLight, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_DIR_LIGHT_SHADOWS )
		directionalLightShadow = directionalLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_RECT_AREA_LIGHTS > 0 ) && defined( RE_Direct_RectArea )
	RectAreaLight rectAreaLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_RECT_AREA_LIGHTS; i ++ ) {
		rectAreaLight = rectAreaLights[ i ];
		RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if defined( RE_IndirectDiffuse )
	vec3 iblIrradiance = vec3( 0.0 );
	vec3 irradiance = getAmbientLightIrradiance( ambientLightColor );
	#if defined( USE_LIGHT_PROBES )
		irradiance += getLightProbeIrradiance( lightProbe, geometryNormal );
	#endif
	#if ( NUM_HEMI_LIGHTS > 0 )
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_HEMI_LIGHTS; i ++ ) {
			irradiance += getHemisphereLightIrradiance( hemisphereLights[ i ], geometryNormal );
		}
		#pragma unroll_loop_end
	#endif
#endif
#if defined( RE_IndirectSpecular )
	vec3 radiance = vec3( 0.0 );
	vec3 clearcoatRadiance = vec3( 0.0 );
#endif`,Ch=`#if defined( RE_IndirectDiffuse )
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;
		irradiance += lightMapIrradiance;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD ) && defined( ENVMAP_TYPE_CUBE_UV )
		iblIrradiance += getIBLIrradiance( geometryNormal );
	#endif
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	#ifdef USE_ANISOTROPY
		radiance += getIBLAnisotropyRadiance( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
	#else
		radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );
	#endif
	#ifdef USE_CLEARCOAT
		clearcoatRadiance += getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness );
	#endif
#endif`,Rh=`#if defined( RE_IndirectDiffuse )
	RE_IndirectDiffuse( irradiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif
#if defined( RE_IndirectSpecular )
	RE_IndirectSpecular( radiance, iblIrradiance, clearcoatRadiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif`,Ih=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	gl_FragDepth = vIsPerspective == 0.0 ? gl_FragCoord.z : log2( vFragDepth ) * logDepthBufFC * 0.5;
#endif`,Ph=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	uniform float logDepthBufFC;
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,Lh=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,Dh=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	vFragDepth = 1.0 + gl_Position.w;
	vIsPerspective = float( isPerspectiveMatrix( projectionMatrix ) );
#endif`,Uh=`#ifdef USE_MAP
	vec4 sampledDiffuseColor = texture2D( map, vMapUv );
	#ifdef DECODE_VIDEO_TEXTURE
		sampledDiffuseColor = sRGBTransferEOTF( sampledDiffuseColor );
	#endif
	diffuseColor *= sampledDiffuseColor;
#endif`,Nh=`#ifdef USE_MAP
	uniform sampler2D map;
#endif`,Fh=`#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
	#if defined( USE_POINTS_UV )
		vec2 uv = vUv;
	#else
		vec2 uv = ( uvTransform * vec3( gl_PointCoord.x, 1.0 - gl_PointCoord.y, 1 ) ).xy;
	#endif
#endif
#ifdef USE_MAP
	diffuseColor *= texture2D( map, uv );
#endif
#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, uv ).g;
#endif`,Oh=`#if defined( USE_POINTS_UV )
	varying vec2 vUv;
#else
	#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
		uniform mat3 uvTransform;
	#endif
#endif
#ifdef USE_MAP
	uniform sampler2D map;
#endif
#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,Bh=`float metalnessFactor = metalness;
#ifdef USE_METALNESSMAP
	vec4 texelMetalness = texture2D( metalnessMap, vMetalnessMapUv );
	metalnessFactor *= texelMetalness.b;
#endif`,zh=`#ifdef USE_METALNESSMAP
	uniform sampler2D metalnessMap;
#endif`,Vh=`#ifdef USE_INSTANCING_MORPH
	float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	float morphTargetBaseInfluence = texelFetch( morphTexture, ivec2( 0, gl_InstanceID ), 0 ).r;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		morphTargetInfluences[i] =  texelFetch( morphTexture, ivec2( i + 1, gl_InstanceID ), 0 ).r;
	}
#endif`,kh=`#if defined( USE_MORPHCOLORS )
	vColor *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		#if defined( USE_COLOR_ALPHA )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ) * morphTargetInfluences[ i ];
		#elif defined( USE_COLOR )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ).rgb * morphTargetInfluences[ i ];
		#endif
	}
#endif`,Gh=`#ifdef USE_MORPHNORMALS
	objectNormal *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) objectNormal += getMorph( gl_VertexID, i, 1 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,Hh=`#ifdef USE_MORPHTARGETS
	#ifndef USE_INSTANCING_MORPH
		uniform float morphTargetBaseInfluence;
		uniform float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	#endif
	uniform sampler2DArray morphTargetsTexture;
	uniform ivec2 morphTargetsTextureSize;
	vec4 getMorph( const in int vertexIndex, const in int morphTargetIndex, const in int offset ) {
		int texelIndex = vertexIndex * MORPHTARGETS_TEXTURE_STRIDE + offset;
		int y = texelIndex / morphTargetsTextureSize.x;
		int x = texelIndex - y * morphTargetsTextureSize.x;
		ivec3 morphUV = ivec3( x, y, morphTargetIndex );
		return texelFetch( morphTargetsTexture, morphUV, 0 );
	}
#endif`,Wh=`#ifdef USE_MORPHTARGETS
	transformed *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) transformed += getMorph( gl_VertexID, i, 0 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,Xh=`float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;
#ifdef FLAT_SHADED
	vec3 fdx = dFdx( vViewPosition );
	vec3 fdy = dFdy( vViewPosition );
	vec3 normal = normalize( cross( fdx, fdy ) );
#else
	vec3 normal = normalize( vNormal );
	#ifdef DOUBLE_SIDED
		normal *= faceDirection;
	#endif
#endif
#if defined( USE_NORMALMAP_TANGENTSPACE ) || defined( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY )
	#ifdef USE_TANGENT
		mat3 tbn = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn = getTangentFrame( - vViewPosition, normal,
		#if defined( USE_NORMALMAP )
			vNormalMapUv
		#elif defined( USE_CLEARCOAT_NORMALMAP )
			vClearcoatNormalMapUv
		#else
			vUv
		#endif
		);
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn[0] *= faceDirection;
		tbn[1] *= faceDirection;
	#endif
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	#ifdef USE_TANGENT
		mat3 tbn2 = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn2 = getTangentFrame( - vViewPosition, normal, vClearcoatNormalMapUv );
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn2[0] *= faceDirection;
		tbn2[1] *= faceDirection;
	#endif
#endif
vec3 nonPerturbedNormal = normal;`,qh=`#ifdef USE_NORMALMAP_OBJECTSPACE
	normal = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#ifdef FLIP_SIDED
		normal = - normal;
	#endif
	#ifdef DOUBLE_SIDED
		normal = normal * faceDirection;
	#endif
	normal = normalize( normalMatrix * normal );
#elif defined( USE_NORMALMAP_TANGENTSPACE )
	vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	mapN.xy *= normalScale;
	normal = normalize( tbn * mapN );
#elif defined( USE_BUMPMAP )
	normal = perturbNormalArb( - vViewPosition, normal, dHdxy_fwd(), faceDirection );
#endif`,Yh=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,Zh=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,Jh=`#ifndef FLAT_SHADED
	vNormal = normalize( transformedNormal );
	#ifdef USE_TANGENT
		vTangent = normalize( transformedTangent );
		vBitangent = normalize( cross( vNormal, vTangent ) * tangent.w );
	#endif
#endif`,$h=`#ifdef USE_NORMALMAP
	uniform sampler2D normalMap;
	uniform vec2 normalScale;
#endif
#ifdef USE_NORMALMAP_OBJECTSPACE
	uniform mat3 normalMatrix;
#endif
#if ! defined ( USE_TANGENT ) && ( defined ( USE_NORMALMAP_TANGENTSPACE ) || defined ( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY ) )
	mat3 getTangentFrame( vec3 eye_pos, vec3 surf_norm, vec2 uv ) {
		vec3 q0 = dFdx( eye_pos.xyz );
		vec3 q1 = dFdy( eye_pos.xyz );
		vec2 st0 = dFdx( uv.st );
		vec2 st1 = dFdy( uv.st );
		vec3 N = surf_norm;
		vec3 q1perp = cross( q1, N );
		vec3 q0perp = cross( N, q0 );
		vec3 T = q1perp * st0.x + q0perp * st1.x;
		vec3 B = q1perp * st0.y + q0perp * st1.y;
		float det = max( dot( T, T ), dot( B, B ) );
		float scale = ( det == 0.0 ) ? 0.0 : inversesqrt( det );
		return mat3( T * scale, B * scale, N );
	}
#endif`,Kh=`#ifdef USE_CLEARCOAT
	vec3 clearcoatNormal = nonPerturbedNormal;
#endif`,Qh=`#ifdef USE_CLEARCOAT_NORMALMAP
	vec3 clearcoatMapN = texture2D( clearcoatNormalMap, vClearcoatNormalMapUv ).xyz * 2.0 - 1.0;
	clearcoatMapN.xy *= clearcoatNormalScale;
	clearcoatNormal = normalize( tbn2 * clearcoatMapN );
#endif`,jh=`#ifdef USE_CLEARCOATMAP
	uniform sampler2D clearcoatMap;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform sampler2D clearcoatNormalMap;
	uniform vec2 clearcoatNormalScale;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform sampler2D clearcoatRoughnessMap;
#endif`,eu=`#ifdef USE_IRIDESCENCEMAP
	uniform sampler2D iridescenceMap;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform sampler2D iridescenceThicknessMap;
#endif`,tu=`#ifdef OPAQUE
diffuseColor.a = 1.0;
#endif
#ifdef USE_TRANSMISSION
diffuseColor.a *= material.transmissionAlpha;
#endif
gl_FragColor = vec4( outgoingLight, diffuseColor.a );`,nu=`vec3 packNormalToRGB( const in vec3 normal ) {
	return normalize( normal ) * 0.5 + 0.5;
}
vec3 unpackRGBToNormal( const in vec3 rgb ) {
	return 2.0 * rgb.xyz - 1.0;
}
const float PackUpscale = 256. / 255.;const float UnpackDownscale = 255. / 256.;const float ShiftRight8 = 1. / 256.;
const float Inv255 = 1. / 255.;
const vec4 PackFactors = vec4( 1.0, 256.0, 256.0 * 256.0, 256.0 * 256.0 * 256.0 );
const vec2 UnpackFactors2 = vec2( UnpackDownscale, 1.0 / PackFactors.g );
const vec3 UnpackFactors3 = vec3( UnpackDownscale / PackFactors.rg, 1.0 / PackFactors.b );
const vec4 UnpackFactors4 = vec4( UnpackDownscale / PackFactors.rgb, 1.0 / PackFactors.a );
vec4 packDepthToRGBA( const in float v ) {
	if( v <= 0.0 )
		return vec4( 0., 0., 0., 0. );
	if( v >= 1.0 )
		return vec4( 1., 1., 1., 1. );
	float vuf;
	float af = modf( v * PackFactors.a, vuf );
	float bf = modf( vuf * ShiftRight8, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec4( vuf * Inv255, gf * PackUpscale, bf * PackUpscale, af );
}
vec3 packDepthToRGB( const in float v ) {
	if( v <= 0.0 )
		return vec3( 0., 0., 0. );
	if( v >= 1.0 )
		return vec3( 1., 1., 1. );
	float vuf;
	float bf = modf( v * PackFactors.b, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec3( vuf * Inv255, gf * PackUpscale, bf );
}
vec2 packDepthToRG( const in float v ) {
	if( v <= 0.0 )
		return vec2( 0., 0. );
	if( v >= 1.0 )
		return vec2( 1., 1. );
	float vuf;
	float gf = modf( v * 256., vuf );
	return vec2( vuf * Inv255, gf );
}
float unpackRGBAToDepth( const in vec4 v ) {
	return dot( v, UnpackFactors4 );
}
float unpackRGBToDepth( const in vec3 v ) {
	return dot( v, UnpackFactors3 );
}
float unpackRGToDepth( const in vec2 v ) {
	return v.r * UnpackFactors2.r + v.g * UnpackFactors2.g;
}
vec4 pack2HalfToRGBA( const in vec2 v ) {
	vec4 r = vec4( v.x, fract( v.x * 255.0 ), v.y, fract( v.y * 255.0 ) );
	return vec4( r.x - r.y / 255.0, r.y, r.z - r.w / 255.0, r.w );
}
vec2 unpackRGBATo2Half( const in vec4 v ) {
	return vec2( v.x + ( v.y / 255.0 ), v.z + ( v.w / 255.0 ) );
}
float viewZToOrthographicDepth( const in float viewZ, const in float near, const in float far ) {
	return ( viewZ + near ) / ( near - far );
}
float orthographicDepthToViewZ( const in float depth, const in float near, const in float far ) {
	return depth * ( near - far ) - near;
}
float viewZToPerspectiveDepth( const in float viewZ, const in float near, const in float far ) {
	return ( ( near + viewZ ) * far ) / ( ( far - near ) * viewZ );
}
float perspectiveDepthToViewZ( const in float depth, const in float near, const in float far ) {
	return ( near * far ) / ( ( far - near ) * depth - far );
}`,iu=`#ifdef PREMULTIPLIED_ALPHA
	gl_FragColor.rgb *= gl_FragColor.a;
#endif`,su=`vec4 mvPosition = vec4( transformed, 1.0 );
#ifdef USE_BATCHING
	mvPosition = batchingMatrix * mvPosition;
#endif
#ifdef USE_INSTANCING
	mvPosition = instanceMatrix * mvPosition;
#endif
mvPosition = modelViewMatrix * mvPosition;
gl_Position = projectionMatrix * mvPosition;`,ru=`#ifdef DITHERING
	gl_FragColor.rgb = dithering( gl_FragColor.rgb );
#endif`,au=`#ifdef DITHERING
	vec3 dithering( vec3 color ) {
		float grid_position = rand( gl_FragCoord.xy );
		vec3 dither_shift_RGB = vec3( 0.25 / 255.0, -0.25 / 255.0, 0.25 / 255.0 );
		dither_shift_RGB = mix( 2.0 * dither_shift_RGB, -2.0 * dither_shift_RGB, grid_position );
		return color + dither_shift_RGB;
	}
#endif`,ou=`float roughnessFactor = roughness;
#ifdef USE_ROUGHNESSMAP
	vec4 texelRoughness = texture2D( roughnessMap, vRoughnessMapUv );
	roughnessFactor *= texelRoughness.g;
#endif`,cu=`#ifdef USE_ROUGHNESSMAP
	uniform sampler2D roughnessMap;
#endif`,lu=`#if NUM_SPOT_LIGHT_COORDS > 0
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#if NUM_SPOT_LIGHT_MAPS > 0
	uniform sampler2D spotLightMap[ NUM_SPOT_LIGHT_MAPS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform sampler2D directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		uniform sampler2D spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform sampler2D pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
	float texture2DCompare( sampler2D depths, vec2 uv, float compare ) {
		float depth = unpackRGBAToDepth( texture2D( depths, uv ) );
		#ifdef USE_REVERSED_DEPTH_BUFFER
			return step( depth, compare );
		#else
			return step( compare, depth );
		#endif
	}
	vec2 texture2DDistribution( sampler2D shadow, vec2 uv ) {
		return unpackRGBATo2Half( texture2D( shadow, uv ) );
	}
	float VSMShadow( sampler2D shadow, vec2 uv, float compare ) {
		float occlusion = 1.0;
		vec2 distribution = texture2DDistribution( shadow, uv );
		#ifdef USE_REVERSED_DEPTH_BUFFER
			float hard_shadow = step( distribution.x, compare );
		#else
			float hard_shadow = step( compare, distribution.x );
		#endif
		if ( hard_shadow != 1.0 ) {
			float distance = compare - distribution.x;
			float variance = max( 0.00000, distribution.y * distribution.y );
			float softness_probability = variance / (variance + distance * distance );			softness_probability = clamp( ( softness_probability - 0.3 ) / ( 0.95 - 0.3 ), 0.0, 1.0 );			occlusion = clamp( max( hard_shadow, softness_probability ), 0.0, 1.0 );
		}
		return occlusion;
	}
	float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
		float shadow = 1.0;
		shadowCoord.xyz /= shadowCoord.w;
		shadowCoord.z += shadowBias;
		bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
		bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
		if ( frustumTest ) {
		#if defined( SHADOWMAP_TYPE_PCF )
			vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
			float dx0 = - texelSize.x * shadowRadius;
			float dy0 = - texelSize.y * shadowRadius;
			float dx1 = + texelSize.x * shadowRadius;
			float dy1 = + texelSize.y * shadowRadius;
			float dx2 = dx0 / 2.0;
			float dy2 = dy0 / 2.0;
			float dx3 = dx1 / 2.0;
			float dy3 = dy1 / 2.0;
			shadow = (
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, dy1 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy1 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, dy1 ), shadowCoord.z )
			) * ( 1.0 / 17.0 );
		#elif defined( SHADOWMAP_TYPE_PCF_SOFT )
			vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
			float dx = texelSize.x;
			float dy = texelSize.y;
			vec2 uv = shadowCoord.xy;
			vec2 f = fract( uv * shadowMapSize + 0.5 );
			uv -= f * texelSize;
			shadow = (
				texture2DCompare( shadowMap, uv, shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + vec2( dx, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + vec2( 0.0, dy ), shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + texelSize, shadowCoord.z ) +
				mix( texture2DCompare( shadowMap, uv + vec2( -dx, 0.0 ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, 0.0 ), shadowCoord.z ),
					 f.x ) +
				mix( texture2DCompare( shadowMap, uv + vec2( -dx, dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, dy ), shadowCoord.z ),
					 f.x ) +
				mix( texture2DCompare( shadowMap, uv + vec2( 0.0, -dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 0.0, 2.0 * dy ), shadowCoord.z ),
					 f.y ) +
				mix( texture2DCompare( shadowMap, uv + vec2( dx, -dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( dx, 2.0 * dy ), shadowCoord.z ),
					 f.y ) +
				mix( mix( texture2DCompare( shadowMap, uv + vec2( -dx, -dy ), shadowCoord.z ),
						  texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, -dy ), shadowCoord.z ),
						  f.x ),
					 mix( texture2DCompare( shadowMap, uv + vec2( -dx, 2.0 * dy ), shadowCoord.z ),
						  texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, 2.0 * dy ), shadowCoord.z ),
						  f.x ),
					 f.y )
			) * ( 1.0 / 9.0 );
		#elif defined( SHADOWMAP_TYPE_VSM )
			shadow = VSMShadow( shadowMap, shadowCoord.xy, shadowCoord.z );
		#else
			shadow = texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z );
		#endif
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	vec2 cubeToUV( vec3 v, float texelSizeY ) {
		vec3 absV = abs( v );
		float scaleToCube = 1.0 / max( absV.x, max( absV.y, absV.z ) );
		absV *= scaleToCube;
		v *= scaleToCube * ( 1.0 - 2.0 * texelSizeY );
		vec2 planar = v.xy;
		float almostATexel = 1.5 * texelSizeY;
		float almostOne = 1.0 - almostATexel;
		if ( absV.z >= almostOne ) {
			if ( v.z > 0.0 )
				planar.x = 4.0 - v.x;
		} else if ( absV.x >= almostOne ) {
			float signX = sign( v.x );
			planar.x = v.z * signX + 2.0 * signX;
		} else if ( absV.y >= almostOne ) {
			float signY = sign( v.y );
			planar.x = v.x + 2.0 * signY + 2.0;
			planar.y = v.z * signY - 2.0;
		}
		return vec2( 0.125, 0.25 ) * planar + vec2( 0.375, 0.75 );
	}
	float getPointShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		
		float lightToPositionLength = length( lightToPosition );
		if ( lightToPositionLength - shadowCameraFar <= 0.0 && lightToPositionLength - shadowCameraNear >= 0.0 ) {
			float dp = ( lightToPositionLength - shadowCameraNear ) / ( shadowCameraFar - shadowCameraNear );			dp += shadowBias;
			vec3 bd3D = normalize( lightToPosition );
			vec2 texelSize = vec2( 1.0 ) / ( shadowMapSize * vec2( 4.0, 2.0 ) );
			#if defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_PCF_SOFT ) || defined( SHADOWMAP_TYPE_VSM )
				vec2 offset = vec2( - 1, 1 ) * shadowRadius * texelSize.y;
				shadow = (
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xyy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yyy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xyx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yyx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xxy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yxy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xxx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yxx, texelSize.y ), dp )
				) * ( 1.0 / 9.0 );
			#else
				shadow = texture2DCompare( shadowMap, cubeToUV( bd3D, texelSize.y ), dp );
			#endif
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
#endif`,hu=`#if NUM_SPOT_LIGHT_COORDS > 0
	uniform mat4 spotLightMatrix[ NUM_SPOT_LIGHT_COORDS ];
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform mat4 pointShadowMatrix[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
#endif`,uu=`#if ( defined( USE_SHADOWMAP ) && ( NUM_DIR_LIGHT_SHADOWS > 0 || NUM_POINT_LIGHT_SHADOWS > 0 ) ) || ( NUM_SPOT_LIGHT_COORDS > 0 )
	vec3 shadowWorldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
	vec4 shadowWorldPosition;
#endif
#if defined( USE_SHADOWMAP )
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias, 0 );
			vDirectionalShadowCoord[ i ] = directionalShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * pointLightShadows[ i ].shadowNormalBias, 0 );
			vPointShadowCoord[ i ] = pointShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
#endif
#if NUM_SPOT_LIGHT_COORDS > 0
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_COORDS; i ++ ) {
		shadowWorldPosition = worldPosition;
		#if ( defined( USE_SHADOWMAP ) && UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
			shadowWorldPosition.xyz += shadowWorldNormal * spotLightShadows[ i ].shadowNormalBias;
		#endif
		vSpotLightCoord[ i ] = spotLightMatrix[ i ] * shadowWorldPosition;
	}
	#pragma unroll_loop_end
#endif`,du=`float getShadowMask() {
	float shadow = 1.0;
	#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
		directionalLight = directionalLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( directionalShadowMap[ i ], directionalLight.shadowMapSize, directionalLight.shadowIntensity, directionalLight.shadowBias, directionalLight.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_SHADOWS; i ++ ) {
		spotLight = spotLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( spotShadowMap[ i ], spotLight.shadowMapSize, spotLight.shadowIntensity, spotLight.shadowBias, spotLight.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
		pointLight = pointLightShadows[ i ];
		shadow *= receiveShadow ? getPointShadow( pointShadowMap[ i ], pointLight.shadowMapSize, pointLight.shadowIntensity, pointLight.shadowBias, pointLight.shadowRadius, vPointShadowCoord[ i ], pointLight.shadowCameraNear, pointLight.shadowCameraFar ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#endif
	return shadow;
}`,fu=`#ifdef USE_SKINNING
	mat4 boneMatX = getBoneMatrix( skinIndex.x );
	mat4 boneMatY = getBoneMatrix( skinIndex.y );
	mat4 boneMatZ = getBoneMatrix( skinIndex.z );
	mat4 boneMatW = getBoneMatrix( skinIndex.w );
#endif`,pu=`#ifdef USE_SKINNING
	uniform mat4 bindMatrix;
	uniform mat4 bindMatrixInverse;
	uniform highp sampler2D boneTexture;
	mat4 getBoneMatrix( const in float i ) {
		int size = textureSize( boneTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( boneTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( boneTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( boneTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( boneTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
#endif`,mu=`#ifdef USE_SKINNING
	vec4 skinVertex = bindMatrix * vec4( transformed, 1.0 );
	vec4 skinned = vec4( 0.0 );
	skinned += boneMatX * skinVertex * skinWeight.x;
	skinned += boneMatY * skinVertex * skinWeight.y;
	skinned += boneMatZ * skinVertex * skinWeight.z;
	skinned += boneMatW * skinVertex * skinWeight.w;
	transformed = ( bindMatrixInverse * skinned ).xyz;
#endif`,xu=`#ifdef USE_SKINNING
	mat4 skinMatrix = mat4( 0.0 );
	skinMatrix += skinWeight.x * boneMatX;
	skinMatrix += skinWeight.y * boneMatY;
	skinMatrix += skinWeight.z * boneMatZ;
	skinMatrix += skinWeight.w * boneMatW;
	skinMatrix = bindMatrixInverse * skinMatrix * bindMatrix;
	objectNormal = vec4( skinMatrix * vec4( objectNormal, 0.0 ) ).xyz;
	#ifdef USE_TANGENT
		objectTangent = vec4( skinMatrix * vec4( objectTangent, 0.0 ) ).xyz;
	#endif
#endif`,gu=`float specularStrength;
#ifdef USE_SPECULARMAP
	vec4 texelSpecular = texture2D( specularMap, vSpecularMapUv );
	specularStrength = texelSpecular.r;
#else
	specularStrength = 1.0;
#endif`,_u=`#ifdef USE_SPECULARMAP
	uniform sampler2D specularMap;
#endif`,vu=`#if defined( TONE_MAPPING )
	gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif`,yu=`#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
uniform float toneMappingExposure;
vec3 LinearToneMapping( vec3 color ) {
	return saturate( toneMappingExposure * color );
}
vec3 ReinhardToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	return saturate( color / ( vec3( 1.0 ) + color ) );
}
vec3 CineonToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	color = max( vec3( 0.0 ), color - 0.004 );
	return pow( ( color * ( 6.2 * color + 0.5 ) ) / ( color * ( 6.2 * color + 1.7 ) + 0.06 ), vec3( 2.2 ) );
}
vec3 RRTAndODTFit( vec3 v ) {
	vec3 a = v * ( v + 0.0245786 ) - 0.000090537;
	vec3 b = v * ( 0.983729 * v + 0.4329510 ) + 0.238081;
	return a / b;
}
vec3 ACESFilmicToneMapping( vec3 color ) {
	const mat3 ACESInputMat = mat3(
		vec3( 0.59719, 0.07600, 0.02840 ),		vec3( 0.35458, 0.90834, 0.13383 ),
		vec3( 0.04823, 0.01566, 0.83777 )
	);
	const mat3 ACESOutputMat = mat3(
		vec3(  1.60475, -0.10208, -0.00327 ),		vec3( -0.53108,  1.10813, -0.07276 ),
		vec3( -0.07367, -0.00605,  1.07602 )
	);
	color *= toneMappingExposure / 0.6;
	color = ACESInputMat * color;
	color = RRTAndODTFit( color );
	color = ACESOutputMat * color;
	return saturate( color );
}
const mat3 LINEAR_REC2020_TO_LINEAR_SRGB = mat3(
	vec3( 1.6605, - 0.1246, - 0.0182 ),
	vec3( - 0.5876, 1.1329, - 0.1006 ),
	vec3( - 0.0728, - 0.0083, 1.1187 )
);
const mat3 LINEAR_SRGB_TO_LINEAR_REC2020 = mat3(
	vec3( 0.6274, 0.0691, 0.0164 ),
	vec3( 0.3293, 0.9195, 0.0880 ),
	vec3( 0.0433, 0.0113, 0.8956 )
);
vec3 agxDefaultContrastApprox( vec3 x ) {
	vec3 x2 = x * x;
	vec3 x4 = x2 * x2;
	return + 15.5 * x4 * x2
		- 40.14 * x4 * x
		+ 31.96 * x4
		- 6.868 * x2 * x
		+ 0.4298 * x2
		+ 0.1191 * x
		- 0.00232;
}
vec3 AgXToneMapping( vec3 color ) {
	const mat3 AgXInsetMatrix = mat3(
		vec3( 0.856627153315983, 0.137318972929847, 0.11189821299995 ),
		vec3( 0.0951212405381588, 0.761241990602591, 0.0767994186031903 ),
		vec3( 0.0482516061458583, 0.101439036467562, 0.811302368396859 )
	);
	const mat3 AgXOutsetMatrix = mat3(
		vec3( 1.1271005818144368, - 0.1413297634984383, - 0.14132976349843826 ),
		vec3( - 0.11060664309660323, 1.157823702216272, - 0.11060664309660294 ),
		vec3( - 0.016493938717834573, - 0.016493938717834257, 1.2519364065950405 )
	);
	const float AgxMinEv = - 12.47393;	const float AgxMaxEv = 4.026069;
	color *= toneMappingExposure;
	color = LINEAR_SRGB_TO_LINEAR_REC2020 * color;
	color = AgXInsetMatrix * color;
	color = max( color, 1e-10 );	color = log2( color );
	color = ( color - AgxMinEv ) / ( AgxMaxEv - AgxMinEv );
	color = clamp( color, 0.0, 1.0 );
	color = agxDefaultContrastApprox( color );
	color = AgXOutsetMatrix * color;
	color = pow( max( vec3( 0.0 ), color ), vec3( 2.2 ) );
	color = LINEAR_REC2020_TO_LINEAR_SRGB * color;
	color = clamp( color, 0.0, 1.0 );
	return color;
}
vec3 NeutralToneMapping( vec3 color ) {
	const float StartCompression = 0.8 - 0.04;
	const float Desaturation = 0.15;
	color *= toneMappingExposure;
	float x = min( color.r, min( color.g, color.b ) );
	float offset = x < 0.08 ? x - 6.25 * x * x : 0.04;
	color -= offset;
	float peak = max( color.r, max( color.g, color.b ) );
	if ( peak < StartCompression ) return color;
	float d = 1. - StartCompression;
	float newPeak = 1. - d * d / ( peak + d - StartCompression );
	color *= newPeak / peak;
	float g = 1. - 1. / ( Desaturation * ( peak - newPeak ) + 1. );
	return mix( color, vec3( newPeak ), g );
}
vec3 CustomToneMapping( vec3 color ) { return color; }`,bu=`#ifdef USE_TRANSMISSION
	material.transmission = transmission;
	material.transmissionAlpha = 1.0;
	material.thickness = thickness;
	material.attenuationDistance = attenuationDistance;
	material.attenuationColor = attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		material.transmission *= texture2D( transmissionMap, vTransmissionMapUv ).r;
	#endif
	#ifdef USE_THICKNESSMAP
		material.thickness *= texture2D( thicknessMap, vThicknessMapUv ).g;
	#endif
	vec3 pos = vWorldPosition;
	vec3 v = normalize( cameraPosition - pos );
	vec3 n = inverseTransformDirection( normal, viewMatrix );
	vec4 transmitted = getIBLVolumeRefraction(
		n, v, material.roughness, material.diffuseColor, material.specularColor, material.specularF90,
		pos, modelMatrix, viewMatrix, projectionMatrix, material.dispersion, material.ior, material.thickness,
		material.attenuationColor, material.attenuationDistance );
	material.transmissionAlpha = mix( material.transmissionAlpha, transmitted.a, material.transmission );
	totalDiffuse = mix( totalDiffuse, transmitted.rgb, material.transmission );
#endif`,Mu=`#ifdef USE_TRANSMISSION
	uniform float transmission;
	uniform float thickness;
	uniform float attenuationDistance;
	uniform vec3 attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		uniform sampler2D transmissionMap;
	#endif
	#ifdef USE_THICKNESSMAP
		uniform sampler2D thicknessMap;
	#endif
	uniform vec2 transmissionSamplerSize;
	uniform sampler2D transmissionSamplerMap;
	uniform mat4 modelMatrix;
	uniform mat4 projectionMatrix;
	varying vec3 vWorldPosition;
	float w0( float a ) {
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - a + 3.0 ) - 3.0 ) + 1.0 );
	}
	float w1( float a ) {
		return ( 1.0 / 6.0 ) * ( a *  a * ( 3.0 * a - 6.0 ) + 4.0 );
	}
	float w2( float a ){
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - 3.0 * a + 3.0 ) + 3.0 ) + 1.0 );
	}
	float w3( float a ) {
		return ( 1.0 / 6.0 ) * ( a * a * a );
	}
	float g0( float a ) {
		return w0( a ) + w1( a );
	}
	float g1( float a ) {
		return w2( a ) + w3( a );
	}
	float h0( float a ) {
		return - 1.0 + w1( a ) / ( w0( a ) + w1( a ) );
	}
	float h1( float a ) {
		return 1.0 + w3( a ) / ( w2( a ) + w3( a ) );
	}
	vec4 bicubic( sampler2D tex, vec2 uv, vec4 texelSize, float lod ) {
		uv = uv * texelSize.zw + 0.5;
		vec2 iuv = floor( uv );
		vec2 fuv = fract( uv );
		float g0x = g0( fuv.x );
		float g1x = g1( fuv.x );
		float h0x = h0( fuv.x );
		float h1x = h1( fuv.x );
		float h0y = h0( fuv.y );
		float h1y = h1( fuv.y );
		vec2 p0 = ( vec2( iuv.x + h0x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p1 = ( vec2( iuv.x + h1x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p2 = ( vec2( iuv.x + h0x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		vec2 p3 = ( vec2( iuv.x + h1x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		return g0( fuv.y ) * ( g0x * textureLod( tex, p0, lod ) + g1x * textureLod( tex, p1, lod ) ) +
			g1( fuv.y ) * ( g0x * textureLod( tex, p2, lod ) + g1x * textureLod( tex, p3, lod ) );
	}
	vec4 textureBicubic( sampler2D sampler, vec2 uv, float lod ) {
		vec2 fLodSize = vec2( textureSize( sampler, int( lod ) ) );
		vec2 cLodSize = vec2( textureSize( sampler, int( lod + 1.0 ) ) );
		vec2 fLodSizeInv = 1.0 / fLodSize;
		vec2 cLodSizeInv = 1.0 / cLodSize;
		vec4 fSample = bicubic( sampler, uv, vec4( fLodSizeInv, fLodSize ), floor( lod ) );
		vec4 cSample = bicubic( sampler, uv, vec4( cLodSizeInv, cLodSize ), ceil( lod ) );
		return mix( fSample, cSample, fract( lod ) );
	}
	vec3 getVolumeTransmissionRay( const in vec3 n, const in vec3 v, const in float thickness, const in float ior, const in mat4 modelMatrix ) {
		vec3 refractionVector = refract( - v, normalize( n ), 1.0 / ior );
		vec3 modelScale;
		modelScale.x = length( vec3( modelMatrix[ 0 ].xyz ) );
		modelScale.y = length( vec3( modelMatrix[ 1 ].xyz ) );
		modelScale.z = length( vec3( modelMatrix[ 2 ].xyz ) );
		return normalize( refractionVector ) * thickness * modelScale;
	}
	float applyIorToRoughness( const in float roughness, const in float ior ) {
		return roughness * clamp( ior * 2.0 - 2.0, 0.0, 1.0 );
	}
	vec4 getTransmissionSample( const in vec2 fragCoord, const in float roughness, const in float ior ) {
		float lod = log2( transmissionSamplerSize.x ) * applyIorToRoughness( roughness, ior );
		return textureBicubic( transmissionSamplerMap, fragCoord.xy, lod );
	}
	vec3 volumeAttenuation( const in float transmissionDistance, const in vec3 attenuationColor, const in float attenuationDistance ) {
		if ( isinf( attenuationDistance ) ) {
			return vec3( 1.0 );
		} else {
			vec3 attenuationCoefficient = -log( attenuationColor ) / attenuationDistance;
			vec3 transmittance = exp( - attenuationCoefficient * transmissionDistance );			return transmittance;
		}
	}
	vec4 getIBLVolumeRefraction( const in vec3 n, const in vec3 v, const in float roughness, const in vec3 diffuseColor,
		const in vec3 specularColor, const in float specularF90, const in vec3 position, const in mat4 modelMatrix,
		const in mat4 viewMatrix, const in mat4 projMatrix, const in float dispersion, const in float ior, const in float thickness,
		const in vec3 attenuationColor, const in float attenuationDistance ) {
		vec4 transmittedLight;
		vec3 transmittance;
		#ifdef USE_DISPERSION
			float halfSpread = ( ior - 1.0 ) * 0.025 * dispersion;
			vec3 iors = vec3( ior - halfSpread, ior, ior + halfSpread );
			for ( int i = 0; i < 3; i ++ ) {
				vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, iors[ i ], modelMatrix );
				vec3 refractedRayExit = position + transmissionRay;
				vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
				vec2 refractionCoords = ndcPos.xy / ndcPos.w;
				refractionCoords += 1.0;
				refractionCoords /= 2.0;
				vec4 transmissionSample = getTransmissionSample( refractionCoords, roughness, iors[ i ] );
				transmittedLight[ i ] = transmissionSample[ i ];
				transmittedLight.a += transmissionSample.a;
				transmittance[ i ] = diffuseColor[ i ] * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance )[ i ];
			}
			transmittedLight.a /= 3.0;
		#else
			vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, ior, modelMatrix );
			vec3 refractedRayExit = position + transmissionRay;
			vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
			vec2 refractionCoords = ndcPos.xy / ndcPos.w;
			refractionCoords += 1.0;
			refractionCoords /= 2.0;
			transmittedLight = getTransmissionSample( refractionCoords, roughness, ior );
			transmittance = diffuseColor * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance );
		#endif
		vec3 attenuatedColor = transmittance * transmittedLight.rgb;
		vec3 F = EnvironmentBRDF( n, v, specularColor, specularF90, roughness );
		float transmittanceFactor = ( transmittance.r + transmittance.g + transmittance.b ) / 3.0;
		return vec4( ( 1.0 - F ) * attenuatedColor, 1.0 - ( 1.0 - transmittedLight.a ) * transmittanceFactor );
	}
#endif`,Su=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_SPECULARMAP
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,Tu=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	uniform mat3 mapTransform;
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	uniform mat3 alphaMapTransform;
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	uniform mat3 lightMapTransform;
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	uniform mat3 aoMapTransform;
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	uniform mat3 bumpMapTransform;
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	uniform mat3 normalMapTransform;
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_DISPLACEMENTMAP
	uniform mat3 displacementMapTransform;
	varying vec2 vDisplacementMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	uniform mat3 emissiveMapTransform;
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	uniform mat3 metalnessMapTransform;
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	uniform mat3 roughnessMapTransform;
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	uniform mat3 anisotropyMapTransform;
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	uniform mat3 clearcoatMapTransform;
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform mat3 clearcoatNormalMapTransform;
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform mat3 clearcoatRoughnessMapTransform;
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	uniform mat3 sheenColorMapTransform;
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	uniform mat3 sheenRoughnessMapTransform;
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	uniform mat3 iridescenceMapTransform;
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform mat3 iridescenceThicknessMapTransform;
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SPECULARMAP
	uniform mat3 specularMapTransform;
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	uniform mat3 specularColorMapTransform;
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	uniform mat3 specularIntensityMapTransform;
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,wu=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	vUv = vec3( uv, 1 ).xy;
#endif
#ifdef USE_MAP
	vMapUv = ( mapTransform * vec3( MAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ALPHAMAP
	vAlphaMapUv = ( alphaMapTransform * vec3( ALPHAMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_LIGHTMAP
	vLightMapUv = ( lightMapTransform * vec3( LIGHTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_AOMAP
	vAoMapUv = ( aoMapTransform * vec3( AOMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_BUMPMAP
	vBumpMapUv = ( bumpMapTransform * vec3( BUMPMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_NORMALMAP
	vNormalMapUv = ( normalMapTransform * vec3( NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_DISPLACEMENTMAP
	vDisplacementMapUv = ( displacementMapTransform * vec3( DISPLACEMENTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_EMISSIVEMAP
	vEmissiveMapUv = ( emissiveMapTransform * vec3( EMISSIVEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_METALNESSMAP
	vMetalnessMapUv = ( metalnessMapTransform * vec3( METALNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ROUGHNESSMAP
	vRoughnessMapUv = ( roughnessMapTransform * vec3( ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ANISOTROPYMAP
	vAnisotropyMapUv = ( anisotropyMapTransform * vec3( ANISOTROPYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOATMAP
	vClearcoatMapUv = ( clearcoatMapTransform * vec3( CLEARCOATMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	vClearcoatNormalMapUv = ( clearcoatNormalMapTransform * vec3( CLEARCOAT_NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	vClearcoatRoughnessMapUv = ( clearcoatRoughnessMapTransform * vec3( CLEARCOAT_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCEMAP
	vIridescenceMapUv = ( iridescenceMapTransform * vec3( IRIDESCENCEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	vIridescenceThicknessMapUv = ( iridescenceThicknessMapTransform * vec3( IRIDESCENCE_THICKNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_COLORMAP
	vSheenColorMapUv = ( sheenColorMapTransform * vec3( SHEEN_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	vSheenRoughnessMapUv = ( sheenRoughnessMapTransform * vec3( SHEEN_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULARMAP
	vSpecularMapUv = ( specularMapTransform * vec3( SPECULARMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_COLORMAP
	vSpecularColorMapUv = ( specularColorMapTransform * vec3( SPECULAR_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	vSpecularIntensityMapUv = ( specularIntensityMapTransform * vec3( SPECULAR_INTENSITYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_TRANSMISSIONMAP
	vTransmissionMapUv = ( transmissionMapTransform * vec3( TRANSMISSIONMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_THICKNESSMAP
	vThicknessMapUv = ( thicknessMapTransform * vec3( THICKNESSMAP_UV, 1 ) ).xy;
#endif`,Au=`#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0
	vec4 worldPosition = vec4( transformed, 1.0 );
	#ifdef USE_BATCHING
		worldPosition = batchingMatrix * worldPosition;
	#endif
	#ifdef USE_INSTANCING
		worldPosition = instanceMatrix * worldPosition;
	#endif
	worldPosition = modelMatrix * worldPosition;
#endif`,Eu=`varying vec2 vUv;
uniform mat3 uvTransform;
void main() {
	vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	gl_Position = vec4( position.xy, 1.0, 1.0 );
}`,Cu=`uniform sampler2D t2D;
uniform float backgroundIntensity;
varying vec2 vUv;
void main() {
	vec4 texColor = texture2D( t2D, vUv );
	#ifdef DECODE_VIDEO_TEXTURE
		texColor = vec4( mix( pow( texColor.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), texColor.rgb * 0.0773993808, vec3( lessThanEqual( texColor.rgb, vec3( 0.04045 ) ) ) ), texColor.w );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Ru=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,Iu=`#ifdef ENVMAP_TYPE_CUBE
	uniform samplerCube envMap;
#elif defined( ENVMAP_TYPE_CUBE_UV )
	uniform sampler2D envMap;
#endif
uniform float flipEnvMap;
uniform float backgroundBlurriness;
uniform float backgroundIntensity;
uniform mat3 backgroundRotation;
varying vec3 vWorldDirection;
#include <cube_uv_reflection_fragment>
void main() {
	#ifdef ENVMAP_TYPE_CUBE
		vec4 texColor = textureCube( envMap, backgroundRotation * vec3( flipEnvMap * vWorldDirection.x, vWorldDirection.yz ) );
	#elif defined( ENVMAP_TYPE_CUBE_UV )
		vec4 texColor = textureCubeUV( envMap, backgroundRotation * vWorldDirection, backgroundBlurriness );
	#else
		vec4 texColor = vec4( 0.0, 0.0, 0.0, 1.0 );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Pu=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,Lu=`uniform samplerCube tCube;
uniform float tFlip;
uniform float opacity;
varying vec3 vWorldDirection;
void main() {
	vec4 texColor = textureCube( tCube, vec3( tFlip * vWorldDirection.x, vWorldDirection.yz ) );
	gl_FragColor = texColor;
	gl_FragColor.a *= opacity;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Du=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
varying vec2 vHighPrecisionZW;
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vHighPrecisionZW = gl_Position.zw;
}`,Uu=`#if DEPTH_PACKING == 3200
	uniform float opacity;
#endif
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
varying vec2 vHighPrecisionZW;
void main() {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#if DEPTH_PACKING == 3200
		diffuseColor.a = opacity;
	#endif
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <logdepthbuf_fragment>
	#ifdef USE_REVERSED_DEPTH_BUFFER
		float fragCoordZ = vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ];
	#else
		float fragCoordZ = 0.5 * vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ] + 0.5;
	#endif
	#if DEPTH_PACKING == 3200
		gl_FragColor = vec4( vec3( 1.0 - fragCoordZ ), opacity );
	#elif DEPTH_PACKING == 3201
		gl_FragColor = packDepthToRGBA( fragCoordZ );
	#elif DEPTH_PACKING == 3202
		gl_FragColor = vec4( packDepthToRGB( fragCoordZ ), 1.0 );
	#elif DEPTH_PACKING == 3203
		gl_FragColor = vec4( packDepthToRG( fragCoordZ ), 0.0, 1.0 );
	#endif
}`,Nu=`#define DISTANCE
varying vec3 vWorldPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <worldpos_vertex>
	#include <clipping_planes_vertex>
	vWorldPosition = worldPosition.xyz;
}`,Fu=`#define DISTANCE
uniform vec3 referencePosition;
uniform float nearDistance;
uniform float farDistance;
varying vec3 vWorldPosition;
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <clipping_planes_pars_fragment>
void main () {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	float dist = length( vWorldPosition - referencePosition );
	dist = ( dist - nearDistance ) / ( farDistance - nearDistance );
	dist = saturate( dist );
	gl_FragColor = packDepthToRGBA( dist );
}`,Ou=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
}`,Bu=`uniform sampler2D tEquirect;
varying vec3 vWorldDirection;
#include <common>
void main() {
	vec3 direction = normalize( vWorldDirection );
	vec2 sampleUV = equirectUv( direction );
	gl_FragColor = texture2D( tEquirect, sampleUV );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,zu=`uniform float scale;
attribute float lineDistance;
varying float vLineDistance;
#include <common>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	vLineDistance = scale * lineDistance;
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,Vu=`uniform vec3 diffuse;
uniform float opacity;
uniform float dashSize;
uniform float totalSize;
varying float vLineDistance;
#include <common>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	if ( mod( vLineDistance, totalSize ) > dashSize ) {
		discard;
	}
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,ku=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#if defined ( USE_ENVMAP ) || defined ( USE_SKINNING )
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinbase_vertex>
		#include <skinnormal_vertex>
		#include <defaultnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <fog_vertex>
}`,Gu=`uniform vec3 diffuse;
uniform float opacity;
#ifndef FLAT_SHADED
	varying vec3 vNormal;
#endif
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		reflectedLight.indirectDiffuse += lightMapTexel.rgb * lightMapIntensity * RECIPROCAL_PI;
	#else
		reflectedLight.indirectDiffuse += vec3( 1.0 );
	#endif
	#include <aomap_fragment>
	reflectedLight.indirectDiffuse *= diffuseColor.rgb;
	vec3 outgoingLight = reflectedLight.indirectDiffuse;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Hu=`#define LAMBERT
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Wu=`#define LAMBERT
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_lambert_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_lambert_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Xu=`#define MATCAP
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <displacementmap_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
	vViewPosition = - mvPosition.xyz;
}`,qu=`#define MATCAP
uniform vec3 diffuse;
uniform float opacity;
uniform sampler2D matcap;
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	vec3 viewDir = normalize( vViewPosition );
	vec3 x = normalize( vec3( viewDir.z, 0.0, - viewDir.x ) );
	vec3 y = cross( viewDir, x );
	vec2 uv = vec2( dot( x, normal ), dot( y, normal ) ) * 0.495 + 0.5;
	#ifdef USE_MATCAP
		vec4 matcapColor = texture2D( matcap, uv );
	#else
		vec4 matcapColor = vec4( vec3( mix( 0.2, 0.8, uv.y ) ), 1.0 );
	#endif
	vec3 outgoingLight = diffuseColor.rgb * matcapColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Yu=`#define NORMAL
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	vViewPosition = - mvPosition.xyz;
#endif
}`,Zu=`#define NORMAL
uniform float opacity;
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <packing>
#include <uv_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( 0.0, 0.0, 0.0, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	gl_FragColor = vec4( packNormalToRGB( normal ), diffuseColor.a );
	#ifdef OPAQUE
		gl_FragColor.a = 1.0;
	#endif
}`,Ju=`#define PHONG
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,$u=`#define PHONG
uniform vec3 diffuse;
uniform vec3 emissive;
uniform vec3 specular;
uniform float shininess;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_phong_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_phong_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + reflectedLight.directSpecular + reflectedLight.indirectSpecular + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Ku=`#define STANDARD
varying vec3 vViewPosition;
#ifdef USE_TRANSMISSION
	varying vec3 vWorldPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
#ifdef USE_TRANSMISSION
	vWorldPosition = worldPosition.xyz;
#endif
}`,Qu=`#define STANDARD
#ifdef PHYSICAL
	#define IOR
	#define USE_SPECULAR
#endif
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float roughness;
uniform float metalness;
uniform float opacity;
#ifdef IOR
	uniform float ior;
#endif
#ifdef USE_SPECULAR
	uniform float specularIntensity;
	uniform vec3 specularColor;
	#ifdef USE_SPECULAR_COLORMAP
		uniform sampler2D specularColorMap;
	#endif
	#ifdef USE_SPECULAR_INTENSITYMAP
		uniform sampler2D specularIntensityMap;
	#endif
#endif
#ifdef USE_CLEARCOAT
	uniform float clearcoat;
	uniform float clearcoatRoughness;
#endif
#ifdef USE_DISPERSION
	uniform float dispersion;
#endif
#ifdef USE_IRIDESCENCE
	uniform float iridescence;
	uniform float iridescenceIOR;
	uniform float iridescenceThicknessMinimum;
	uniform float iridescenceThicknessMaximum;
#endif
#ifdef USE_SHEEN
	uniform vec3 sheenColor;
	uniform float sheenRoughness;
	#ifdef USE_SHEEN_COLORMAP
		uniform sampler2D sheenColorMap;
	#endif
	#ifdef USE_SHEEN_ROUGHNESSMAP
		uniform sampler2D sheenRoughnessMap;
	#endif
#endif
#ifdef USE_ANISOTROPY
	uniform vec2 anisotropyVector;
	#ifdef USE_ANISOTROPYMAP
		uniform sampler2D anisotropyMap;
	#endif
#endif
varying vec3 vViewPosition;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <iridescence_fragment>
#include <cube_uv_reflection_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_physical_pars_fragment>
#include <transmission_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <clearcoat_pars_fragment>
#include <iridescence_pars_fragment>
#include <roughnessmap_pars_fragment>
#include <metalnessmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <roughnessmap_fragment>
	#include <metalnessmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <clearcoat_normal_fragment_begin>
	#include <clearcoat_normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_physical_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 totalDiffuse = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
	vec3 totalSpecular = reflectedLight.directSpecular + reflectedLight.indirectSpecular;
	#include <transmission_fragment>
	vec3 outgoingLight = totalDiffuse + totalSpecular + totalEmissiveRadiance;
	#ifdef USE_SHEEN
		float sheenEnergyComp = 1.0 - 0.157 * max3( material.sheenColor );
		outgoingLight = outgoingLight * sheenEnergyComp + sheenSpecularDirect + sheenSpecularIndirect;
	#endif
	#ifdef USE_CLEARCOAT
		float dotNVcc = saturate( dot( geometryClearcoatNormal, geometryViewDir ) );
		vec3 Fcc = F_Schlick( material.clearcoatF0, material.clearcoatF90, dotNVcc );
		outgoingLight = outgoingLight * ( 1.0 - material.clearcoat * Fcc ) + ( clearcoatSpecularDirect + clearcoatSpecularIndirect ) * material.clearcoat;
	#endif
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,ju=`#define TOON
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,e2=`#define TOON
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <gradientmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_toon_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_toon_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,t2=`uniform float size;
uniform float scale;
#include <common>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
#ifdef USE_POINTS_UV
	varying vec2 vUv;
	uniform mat3 uvTransform;
#endif
void main() {
	#ifdef USE_POINTS_UV
		vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	#endif
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	gl_PointSize = size;
	#ifdef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) gl_PointSize *= ( scale / - mvPosition.z );
	#endif
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <fog_vertex>
}`,n2=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <color_pars_fragment>
#include <map_particle_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_particle_fragment>
	#include <color_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,i2=`#include <common>
#include <batching_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <shadowmap_pars_vertex>
void main() {
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,s2=`uniform vec3 color;
uniform float opacity;
#include <common>
#include <packing>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <logdepthbuf_pars_fragment>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	gl_FragColor = vec4( color, opacity * ( 1.0 - getShadowMask() ) );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,r2=`uniform float rotation;
uniform vec2 center;
#include <common>
#include <uv_pars_vertex>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	vec4 mvPosition = modelViewMatrix[ 3 ];
	vec2 scale = vec2( length( modelMatrix[ 0 ].xyz ), length( modelMatrix[ 1 ].xyz ) );
	#ifndef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) scale *= - mvPosition.z;
	#endif
	vec2 alignedPosition = ( position.xy - ( center - vec2( 0.5 ) ) ) * scale;
	vec2 rotatedPosition;
	rotatedPosition.x = cos( rotation ) * alignedPosition.x - sin( rotation ) * alignedPosition.y;
	rotatedPosition.y = sin( rotation ) * alignedPosition.x + cos( rotation ) * alignedPosition.y;
	mvPosition.xy += rotatedPosition;
	gl_Position = projectionMatrix * mvPosition;
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,a2=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,Fe={alphahash_fragment:C0,alphahash_pars_fragment:R0,alphamap_fragment:I0,alphamap_pars_fragment:P0,alphatest_fragment:L0,alphatest_pars_fragment:D0,aomap_fragment:U0,aomap_pars_fragment:N0,batching_pars_vertex:F0,batching_vertex:O0,begin_vertex:B0,beginnormal_vertex:z0,bsdfs:V0,iridescence_fragment:k0,bumpmap_pars_fragment:G0,clipping_planes_fragment:H0,clipping_planes_pars_fragment:W0,clipping_planes_pars_vertex:X0,clipping_planes_vertex:q0,color_fragment:Y0,color_pars_fragment:Z0,color_pars_vertex:J0,color_vertex:$0,common:K0,cube_uv_reflection_fragment:Q0,defaultnormal_vertex:j0,displacementmap_pars_vertex:eh,displacementmap_vertex:th,emissivemap_fragment:nh,emissivemap_pars_fragment:ih,colorspace_fragment:sh,colorspace_pars_fragment:rh,envmap_fragment:ah,envmap_common_pars_fragment:oh,envmap_pars_fragment:ch,envmap_pars_vertex:lh,envmap_physical_pars_fragment:yh,envmap_vertex:hh,fog_vertex:uh,fog_pars_vertex:dh,fog_fragment:fh,fog_pars_fragment:ph,gradientmap_pars_fragment:mh,lightmap_pars_fragment:xh,lights_lambert_fragment:gh,lights_lambert_pars_fragment:_h,lights_pars_begin:vh,lights_toon_fragment:bh,lights_toon_pars_fragment:Mh,lights_phong_fragment:Sh,lights_phong_pars_fragment:Th,lights_physical_fragment:wh,lights_physical_pars_fragment:Ah,lights_fragment_begin:Eh,lights_fragment_maps:Ch,lights_fragment_end:Rh,logdepthbuf_fragment:Ih,logdepthbuf_pars_fragment:Ph,logdepthbuf_pars_vertex:Lh,logdepthbuf_vertex:Dh,map_fragment:Uh,map_pars_fragment:Nh,map_particle_fragment:Fh,map_particle_pars_fragment:Oh,metalnessmap_fragment:Bh,metalnessmap_pars_fragment:zh,morphinstance_vertex:Vh,morphcolor_vertex:kh,morphnormal_vertex:Gh,morphtarget_pars_vertex:Hh,morphtarget_vertex:Wh,normal_fragment_begin:Xh,normal_fragment_maps:qh,normal_pars_fragment:Yh,normal_pars_vertex:Zh,normal_vertex:Jh,normalmap_pars_fragment:$h,clearcoat_normal_fragment_begin:Kh,clearcoat_normal_fragment_maps:Qh,clearcoat_pars_fragment:jh,iridescence_pars_fragment:eu,opaque_fragment:tu,packing:nu,premultiplied_alpha_fragment:iu,project_vertex:su,dithering_fragment:ru,dithering_pars_fragment:au,roughnessmap_fragment:ou,roughnessmap_pars_fragment:cu,shadowmap_pars_fragment:lu,shadowmap_pars_vertex:hu,shadowmap_vertex:uu,shadowmask_pars_fragment:du,skinbase_vertex:fu,skinning_pars_vertex:pu,skinning_vertex:mu,skinnormal_vertex:xu,specularmap_fragment:gu,specularmap_pars_fragment:_u,tonemapping_fragment:vu,tonemapping_pars_fragment:yu,transmission_fragment:bu,transmission_pars_fragment:Mu,uv_pars_fragment:Su,uv_pars_vertex:Tu,uv_vertex:wu,worldpos_vertex:Au,background_vert:Eu,background_frag:Cu,backgroundCube_vert:Ru,backgroundCube_frag:Iu,cube_vert:Pu,cube_frag:Lu,depth_vert:Du,depth_frag:Uu,distanceRGBA_vert:Nu,distanceRGBA_frag:Fu,equirect_vert:Ou,equirect_frag:Bu,linedashed_vert:zu,linedashed_frag:Vu,meshbasic_vert:ku,meshbasic_frag:Gu,meshlambert_vert:Hu,meshlambert_frag:Wu,meshmatcap_vert:Xu,meshmatcap_frag:qu,meshnormal_vert:Yu,meshnormal_frag:Zu,meshphong_vert:Ju,meshphong_frag:$u,meshphysical_vert:Ku,meshphysical_frag:Qu,meshtoon_vert:ju,meshtoon_frag:e2,points_vert:t2,points_frag:n2,shadow_vert:i2,shadow_frag:s2,sprite_vert:r2,sprite_frag:a2},ae={common:{diffuse:{value:new Ze(16777215)},opacity:{value:1},map:{value:null},mapTransform:{value:new Ue},alphaMap:{value:null},alphaMapTransform:{value:new Ue},alphaTest:{value:0}},specularmap:{specularMap:{value:null},specularMapTransform:{value:new Ue}},envmap:{envMap:{value:null},envMapRotation:{value:new Ue},flipEnvMap:{value:-1},reflectivity:{value:1},ior:{value:1.5},refractionRatio:{value:.98},dfgLUT:{value:null}},aomap:{aoMap:{value:null},aoMapIntensity:{value:1},aoMapTransform:{value:new Ue}},lightmap:{lightMap:{value:null},lightMapIntensity:{value:1},lightMapTransform:{value:new Ue}},bumpmap:{bumpMap:{value:null},bumpMapTransform:{value:new Ue},bumpScale:{value:1}},normalmap:{normalMap:{value:null},normalMapTransform:{value:new Ue},normalScale:{value:new Ye(1,1)}},displacementmap:{displacementMap:{value:null},displacementMapTransform:{value:new Ue},displacementScale:{value:1},displacementBias:{value:0}},emissivemap:{emissiveMap:{value:null},emissiveMapTransform:{value:new Ue}},metalnessmap:{metalnessMap:{value:null},metalnessMapTransform:{value:new Ue}},roughnessmap:{roughnessMap:{value:null},roughnessMapTransform:{value:new Ue}},gradientmap:{gradientMap:{value:null}},fog:{fogDensity:{value:25e-5},fogNear:{value:1},fogFar:{value:2e3},fogColor:{value:new Ze(16777215)}},lights:{ambientLightColor:{value:[]},lightProbe:{value:[]},directionalLights:{value:[],properties:{direction:{},color:{}}},directionalLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},directionalShadowMap:{value:[]},directionalShadowMatrix:{value:[]},spotLights:{value:[],properties:{color:{},position:{},direction:{},distance:{},coneCos:{},penumbraCos:{},decay:{}}},spotLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},spotLightMap:{value:[]},spotShadowMap:{value:[]},spotLightMatrix:{value:[]},pointLights:{value:[],properties:{color:{},position:{},decay:{},distance:{}}},pointLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{},shadowCameraNear:{},shadowCameraFar:{}}},pointShadowMap:{value:[]},pointShadowMatrix:{value:[]},hemisphereLights:{value:[],properties:{direction:{},skyColor:{},groundColor:{}}},rectAreaLights:{value:[],properties:{color:{},position:{},width:{},height:{}}},ltc_1:{value:null},ltc_2:{value:null}},points:{diffuse:{value:new Ze(16777215)},opacity:{value:1},size:{value:1},scale:{value:1},map:{value:null},alphaMap:{value:null},alphaMapTransform:{value:new Ue},alphaTest:{value:0},uvTransform:{value:new Ue}},sprite:{diffuse:{value:new Ze(16777215)},opacity:{value:1},center:{value:new Ye(.5,.5)},rotation:{value:0},map:{value:null},mapTransform:{value:new Ue},alphaMap:{value:null},alphaMapTransform:{value:new Ue},alphaTest:{value:0}}},mn={basic:{uniforms:wt([ae.common,ae.specularmap,ae.envmap,ae.aomap,ae.lightmap,ae.fog]),vertexShader:Fe.meshbasic_vert,fragmentShader:Fe.meshbasic_frag},lambert:{uniforms:wt([ae.common,ae.specularmap,ae.envmap,ae.aomap,ae.lightmap,ae.emissivemap,ae.bumpmap,ae.normalmap,ae.displacementmap,ae.fog,ae.lights,{emissive:{value:new Ze(0)}}]),vertexShader:Fe.meshlambert_vert,fragmentShader:Fe.meshlambert_frag},phong:{uniforms:wt([ae.common,ae.specularmap,ae.envmap,ae.aomap,ae.lightmap,ae.emissivemap,ae.bumpmap,ae.normalmap,ae.displacementmap,ae.fog,ae.lights,{emissive:{value:new Ze(0)},specular:{value:new Ze(1118481)},shininess:{value:30}}]),vertexShader:Fe.meshphong_vert,fragmentShader:Fe.meshphong_frag},standard:{uniforms:wt([ae.common,ae.envmap,ae.aomap,ae.lightmap,ae.emissivemap,ae.bumpmap,ae.normalmap,ae.displacementmap,ae.roughnessmap,ae.metalnessmap,ae.fog,ae.lights,{emissive:{value:new Ze(0)},roughness:{value:1},metalness:{value:0},envMapIntensity:{value:1}}]),vertexShader:Fe.meshphysical_vert,fragmentShader:Fe.meshphysical_frag},toon:{uniforms:wt([ae.common,ae.aomap,ae.lightmap,ae.emissivemap,ae.bumpmap,ae.normalmap,ae.displacementmap,ae.gradientmap,ae.fog,ae.lights,{emissive:{value:new Ze(0)}}]),vertexShader:Fe.meshtoon_vert,fragmentShader:Fe.meshtoon_frag},matcap:{uniforms:wt([ae.common,ae.bumpmap,ae.normalmap,ae.displacementmap,ae.fog,{matcap:{value:null}}]),vertexShader:Fe.meshmatcap_vert,fragmentShader:Fe.meshmatcap_frag},points:{uniforms:wt([ae.points,ae.fog]),vertexShader:Fe.points_vert,fragmentShader:Fe.points_frag},dashed:{uniforms:wt([ae.common,ae.fog,{scale:{value:1},dashSize:{value:1},totalSize:{value:2}}]),vertexShader:Fe.linedashed_vert,fragmentShader:Fe.linedashed_frag},depth:{uniforms:wt([ae.common,ae.displacementmap]),vertexShader:Fe.depth_vert,fragmentShader:Fe.depth_frag},normal:{uniforms:wt([ae.common,ae.bumpmap,ae.normalmap,ae.displacementmap,{opacity:{value:1}}]),vertexShader:Fe.meshnormal_vert,fragmentShader:Fe.meshnormal_frag},sprite:{uniforms:wt([ae.sprite,ae.fog]),vertexShader:Fe.sprite_vert,fragmentShader:Fe.sprite_frag},background:{uniforms:{uvTransform:{value:new Ue},t2D:{value:null},backgroundIntensity:{value:1}},vertexShader:Fe.background_vert,fragmentShader:Fe.background_frag},backgroundCube:{uniforms:{envMap:{value:null},flipEnvMap:{value:-1},backgroundBlurriness:{value:0},backgroundIntensity:{value:1},backgroundRotation:{value:new Ue}},vertexShader:Fe.backgroundCube_vert,fragmentShader:Fe.backgroundCube_frag},cube:{uniforms:{tCube:{value:null},tFlip:{value:-1},opacity:{value:1}},vertexShader:Fe.cube_vert,fragmentShader:Fe.cube_frag},equirect:{uniforms:{tEquirect:{value:null}},vertexShader:Fe.equirect_vert,fragmentShader:Fe.equirect_frag},distanceRGBA:{uniforms:wt([ae.common,ae.displacementmap,{referencePosition:{value:new F},nearDistance:{value:1},farDistance:{value:1e3}}]),vertexShader:Fe.distanceRGBA_vert,fragmentShader:Fe.distanceRGBA_frag},shadow:{uniforms:wt([ae.lights,ae.fog,{color:{value:new Ze(0)},opacity:{value:1}}]),vertexShader:Fe.shadow_vert,fragmentShader:Fe.shadow_frag}};mn.physical={uniforms:wt([mn.standard.uniforms,{clearcoat:{value:0},clearcoatMap:{value:null},clearcoatMapTransform:{value:new Ue},clearcoatNormalMap:{value:null},clearcoatNormalMapTransform:{value:new Ue},clearcoatNormalScale:{value:new Ye(1,1)},clearcoatRoughness:{value:0},clearcoatRoughnessMap:{value:null},clearcoatRoughnessMapTransform:{value:new Ue},dispersion:{value:0},iridescence:{value:0},iridescenceMap:{value:null},iridescenceMapTransform:{value:new Ue},iridescenceIOR:{value:1.3},iridescenceThicknessMinimum:{value:100},iridescenceThicknessMaximum:{value:400},iridescenceThicknessMap:{value:null},iridescenceThicknessMapTransform:{value:new Ue},sheen:{value:0},sheenColor:{value:new Ze(0)},sheenColorMap:{value:null},sheenColorMapTransform:{value:new Ue},sheenRoughness:{value:1},sheenRoughnessMap:{value:null},sheenRoughnessMapTransform:{value:new Ue},transmission:{value:0},transmissionMap:{value:null},transmissionMapTransform:{value:new Ue},transmissionSamplerSize:{value:new Ye},transmissionSamplerMap:{value:null},thickness:{value:0},thicknessMap:{value:null},thicknessMapTransform:{value:new Ue},attenuationDistance:{value:0},attenuationColor:{value:new Ze(0)},specularColor:{value:new Ze(1,1,1)},specularColorMap:{value:null},specularColorMapTransform:{value:new Ue},specularIntensity:{value:1},specularIntensityMap:{value:null},specularIntensityMapTransform:{value:new Ue},anisotropyVector:{value:new Ye},anisotropyMap:{value:null},anisotropyMapTransform:{value:new Ue}}]),vertexShader:Fe.meshphysical_vert,fragmentShader:Fe.meshphysical_frag};var ya={r:0,b:0,g:0},fi=new ln,o2=new ht;function c2(i,e,t,n,s,r,a){let o=new Ze(0),c=r===!0?0:1,l,h,u=null,f=0,p=null;function x(T){let A=T.isScene===!0?T.background:null;return A&&A.isTexture&&(A=(T.backgroundBlurriness>0?t:e).get(A)),A}function _(T){let A=!1,R=x(T);R===null?d(o,c):R&&R.isColor&&(d(R,1),A=!0);let S=i.xr.getEnvironmentBlendMode();S==="additive"?n.buffers.color.setClear(0,0,0,1,a):S==="alpha-blend"&&n.buffers.color.setClear(0,0,0,0,a),(i.autoClear||A)&&(n.buffers.depth.setTest(!0),n.buffers.depth.setMask(!0),n.buffers.color.setMask(!0),i.clear(i.autoClearColor,i.autoClearDepth,i.autoClearStencil))}function m(T,A){let R=x(A);R&&(R.isCubeTexture||R.mapping===Ss)?(h===void 0&&(h=new yt(new Hi(1,1,1),new _t({name:"BackgroundCubeMaterial",uniforms:di(mn.backgroundCube.uniforms),vertexShader:mn.backgroundCube.vertexShader,fragmentShader:mn.backgroundCube.fragmentShader,side:Lt,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),h.geometry.deleteAttribute("normal"),h.geometry.deleteAttribute("uv"),h.onBeforeRender=function(S,I,B){this.matrixWorld.copyPosition(B.matrixWorld)},Object.defineProperty(h.material,"envMap",{get:function(){return this.uniforms.envMap.value}}),s.update(h)),fi.copy(A.backgroundRotation),fi.x*=-1,fi.y*=-1,fi.z*=-1,R.isCubeTexture&&R.isRenderTargetTexture===!1&&(fi.y*=-1,fi.z*=-1),h.material.uniforms.envMap.value=R,h.material.uniforms.flipEnvMap.value=R.isCubeTexture&&R.isRenderTargetTexture===!1?-1:1,h.material.uniforms.backgroundBlurriness.value=A.backgroundBlurriness,h.material.uniforms.backgroundIntensity.value=A.backgroundIntensity,h.material.uniforms.backgroundRotation.value.setFromMatrix4(o2.makeRotationFromEuler(fi)),h.material.toneMapped=Xe.getTransfer(R.colorSpace)!==Je,(u!==R||f!==R.version||p!==i.toneMapping)&&(h.material.needsUpdate=!0,u=R,f=R.version,p=i.toneMapping),h.layers.enableAll(),T.unshift(h,h.geometry,h.material,0,0,null)):R&&R.isTexture&&(l===void 0&&(l=new yt(new An(2,2),new _t({name:"BackgroundMaterial",uniforms:di(mn.background.uniforms),vertexShader:mn.background.vertexShader,fragmentShader:mn.background.fragmentShader,side:Sn,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),l.geometry.deleteAttribute("normal"),Object.defineProperty(l.material,"map",{get:function(){return this.uniforms.t2D.value}}),s.update(l)),l.material.uniforms.t2D.value=R,l.material.uniforms.backgroundIntensity.value=A.backgroundIntensity,l.material.toneMapped=Xe.getTransfer(R.colorSpace)!==Je,R.matrixAutoUpdate===!0&&R.updateMatrix(),l.material.uniforms.uvTransform.value.copy(R.matrix),(u!==R||f!==R.version||p!==i.toneMapping)&&(l.material.needsUpdate=!0,u=R,f=R.version,p=i.toneMapping),l.layers.enableAll(),T.unshift(l,l.geometry,l.material,0,0,null))}function d(T,A){T.getRGB(ya,Lo(i)),n.buffers.color.setClear(ya.r,ya.g,ya.b,A,a)}function w(){h!==void 0&&(h.geometry.dispose(),h.material.dispose(),h=void 0),l!==void 0&&(l.geometry.dispose(),l.material.dispose(),l=void 0)}return{getClearColor:function(){return o},setClearColor:function(T,A=1){o.set(T),c=A,d(o,c)},getClearAlpha:function(){return c},setClearAlpha:function(T){c=T,d(o,c)},render:_,addToRenderList:m,dispose:w}}function l2(i,e){let t=i.getParameter(i.MAX_VERTEX_ATTRIBS),n={},s=f(null),r=s,a=!1;function o(y,P,z,k,H){let Z=!1,q=u(k,z,P);r!==q&&(r=q,l(r.object)),Z=p(y,k,z,H),Z&&x(y,k,z,H),H!==null&&e.update(H,i.ELEMENT_ARRAY_BUFFER),(Z||a)&&(a=!1,A(y,P,z,k),H!==null&&i.bindBuffer(i.ELEMENT_ARRAY_BUFFER,e.get(H).buffer))}function c(){return i.createVertexArray()}function l(y){return i.bindVertexArray(y)}function h(y){return i.deleteVertexArray(y)}function u(y,P,z){let k=z.wireframe===!0,H=n[y.id];H===void 0&&(H={},n[y.id]=H);let Z=H[P.id];Z===void 0&&(Z={},H[P.id]=Z);let q=Z[k];return q===void 0&&(q=f(c()),Z[k]=q),q}function f(y){let P=[],z=[],k=[];for(let H=0;H<t;H++)P[H]=0,z[H]=0,k[H]=0;return{geometry:null,program:null,wireframe:!1,newAttributes:P,enabledAttributes:z,attributeDivisors:k,object:y,attributes:{},index:null}}function p(y,P,z,k){let H=r.attributes,Z=P.attributes,q=0,ne=z.getAttributes();for(let G in ne)if(ne[G].location>=0){let re=H[G],Me=Z[G];if(Me===void 0&&(G==="instanceMatrix"&&y.instanceMatrix&&(Me=y.instanceMatrix),G==="instanceColor"&&y.instanceColor&&(Me=y.instanceColor)),re===void 0||re.attribute!==Me||Me&&re.data!==Me.data)return!0;q++}return r.attributesNum!==q||r.index!==k}function x(y,P,z,k){let H={},Z=P.attributes,q=0,ne=z.getAttributes();for(let G in ne)if(ne[G].location>=0){let re=Z[G];re===void 0&&(G==="instanceMatrix"&&y.instanceMatrix&&(re=y.instanceMatrix),G==="instanceColor"&&y.instanceColor&&(re=y.instanceColor));let Me={};Me.attribute=re,re&&re.data&&(Me.data=re.data),H[G]=Me,q++}r.attributes=H,r.attributesNum=q,r.index=k}function _(){let y=r.newAttributes;for(let P=0,z=y.length;P<z;P++)y[P]=0}function m(y){d(y,0)}function d(y,P){let z=r.newAttributes,k=r.enabledAttributes,H=r.attributeDivisors;z[y]=1,k[y]===0&&(i.enableVertexAttribArray(y),k[y]=1),H[y]!==P&&(i.vertexAttribDivisor(y,P),H[y]=P)}function w(){let y=r.newAttributes,P=r.enabledAttributes;for(let z=0,k=P.length;z<k;z++)P[z]!==y[z]&&(i.disableVertexAttribArray(z),P[z]=0)}function T(y,P,z,k,H,Z,q){q===!0?i.vertexAttribIPointer(y,P,z,H,Z):i.vertexAttribPointer(y,P,z,k,H,Z)}function A(y,P,z,k){_();let H=k.attributes,Z=z.getAttributes(),q=P.defaultAttributeValues;for(let ne in Z){let G=Z[ne];if(G.location>=0){let te=H[ne];if(te===void 0&&(ne==="instanceMatrix"&&y.instanceMatrix&&(te=y.instanceMatrix),ne==="instanceColor"&&y.instanceColor&&(te=y.instanceColor)),te!==void 0){let re=te.normalized,Me=te.itemSize,We=e.get(te);if(We===void 0)continue;let $e=We.buffer,et=We.type,tt=We.bytesPerElement,X=et===i.INT||et===i.UNSIGNED_INT||te.gpuType===zr;if(te.isInterleavedBufferAttribute){let $=te.data,fe=$.stride,De=te.offset;if($.isInstancedInterleavedBuffer){for(let ve=0;ve<G.locationSize;ve++)d(G.location+ve,$.meshPerAttribute);y.isInstancedMesh!==!0&&k._maxInstanceCount===void 0&&(k._maxInstanceCount=$.meshPerAttribute*$.count)}else for(let ve=0;ve<G.locationSize;ve++)m(G.location+ve);i.bindBuffer(i.ARRAY_BUFFER,$e);for(let ve=0;ve<G.locationSize;ve++)T(G.location+ve,Me/G.locationSize,et,re,fe*tt,(De+Me/G.locationSize*ve)*tt,X)}else{if(te.isInstancedBufferAttribute){for(let $=0;$<G.locationSize;$++)d(G.location+$,te.meshPerAttribute);y.isInstancedMesh!==!0&&k._maxInstanceCount===void 0&&(k._maxInstanceCount=te.meshPerAttribute*te.count)}else for(let $=0;$<G.locationSize;$++)m(G.location+$);i.bindBuffer(i.ARRAY_BUFFER,$e);for(let $=0;$<G.locationSize;$++)T(G.location+$,Me/G.locationSize,et,re,Me*tt,Me/G.locationSize*$*tt,X)}}else if(q!==void 0){let re=q[ne];if(re!==void 0)switch(re.length){case 2:i.vertexAttrib2fv(G.location,re);break;case 3:i.vertexAttrib3fv(G.location,re);break;case 4:i.vertexAttrib4fv(G.location,re);break;default:i.vertexAttrib1fv(G.location,re)}}}}w()}function R(){B();for(let y in n){let P=n[y];for(let z in P){let k=P[z];for(let H in k)h(k[H].object),delete k[H];delete P[z]}delete n[y]}}function S(y){if(n[y.id]===void 0)return;let P=n[y.id];for(let z in P){let k=P[z];for(let H in k)h(k[H].object),delete k[H];delete P[z]}delete n[y.id]}function I(y){for(let P in n){let z=n[P];if(z[y.id]===void 0)continue;let k=z[y.id];for(let H in k)h(k[H].object),delete k[H];delete z[y.id]}}function B(){b(),a=!0,r!==s&&(r=s,l(r.object))}function b(){s.geometry=null,s.program=null,s.wireframe=!1}return{setup:o,reset:B,resetDefaultState:b,dispose:R,releaseStatesOfGeometry:S,releaseStatesOfProgram:I,initAttributes:_,enableAttribute:m,disableUnusedAttributes:w}}function h2(i,e,t){let n;function s(l){n=l}function r(l,h){i.drawArrays(n,l,h),t.update(h,n,1)}function a(l,h,u){u!==0&&(i.drawArraysInstanced(n,l,h,u),t.update(h,n,u))}function o(l,h,u){if(u===0)return;e.get("WEBGL_multi_draw").multiDrawArraysWEBGL(n,l,0,h,0,u);let p=0;for(let x=0;x<u;x++)p+=h[x];t.update(p,n,1)}function c(l,h,u,f){if(u===0)return;let p=e.get("WEBGL_multi_draw");if(p===null)for(let x=0;x<l.length;x++)a(l[x],h[x],f[x]);else{p.multiDrawArraysInstancedWEBGL(n,l,0,h,0,f,0,u);let x=0;for(let _=0;_<u;_++)x+=h[_]*f[_];t.update(x,n,1)}}this.setMode=s,this.render=r,this.renderInstances=a,this.renderMultiDraw=o,this.renderMultiDrawInstances=c}function u2(i,e,t,n){let s;function r(){if(s!==void 0)return s;if(e.has("EXT_texture_filter_anisotropic")===!0){let I=e.get("EXT_texture_filter_anisotropic");s=i.getParameter(I.MAX_TEXTURE_MAX_ANISOTROPY_EXT)}else s=0;return s}function a(I){return!(I!==Tt&&n.convert(I)!==i.getParameter(i.IMPLEMENTATION_COLOR_READ_FORMAT))}function o(I){let B=I===ui&&(e.has("EXT_color_buffer_half_float")||e.has("EXT_color_buffer_float"));return!(I!==fn&&n.convert(I)!==i.getParameter(i.IMPLEMENTATION_COLOR_READ_TYPE)&&I!==Ot&&!B)}function c(I){if(I==="highp"){if(i.getShaderPrecisionFormat(i.VERTEX_SHADER,i.HIGH_FLOAT).precision>0&&i.getShaderPrecisionFormat(i.FRAGMENT_SHADER,i.HIGH_FLOAT).precision>0)return"highp";I="mediump"}return I==="mediump"&&i.getShaderPrecisionFormat(i.VERTEX_SHADER,i.MEDIUM_FLOAT).precision>0&&i.getShaderPrecisionFormat(i.FRAGMENT_SHADER,i.MEDIUM_FLOAT).precision>0?"mediump":"lowp"}let l=t.precision!==void 0?t.precision:"highp",h=c(l);h!==l&&(Ie("WebGLRenderer:",l,"not supported, using",h,"instead."),l=h);let u=t.logarithmicDepthBuffer===!0,f=t.reversedDepthBuffer===!0&&e.has("EXT_clip_control"),p=i.getParameter(i.MAX_TEXTURE_IMAGE_UNITS),x=i.getParameter(i.MAX_VERTEX_TEXTURE_IMAGE_UNITS),_=i.getParameter(i.MAX_TEXTURE_SIZE),m=i.getParameter(i.MAX_CUBE_MAP_TEXTURE_SIZE),d=i.getParameter(i.MAX_VERTEX_ATTRIBS),w=i.getParameter(i.MAX_VERTEX_UNIFORM_VECTORS),T=i.getParameter(i.MAX_VARYING_VECTORS),A=i.getParameter(i.MAX_FRAGMENT_UNIFORM_VECTORS),R=x>0,S=i.getParameter(i.MAX_SAMPLES);return{isWebGL2:!0,getMaxAnisotropy:r,getMaxPrecision:c,textureFormatReadable:a,textureTypeReadable:o,precision:l,logarithmicDepthBuffer:u,reversedDepthBuffer:f,maxTextures:p,maxVertexTextures:x,maxTextureSize:_,maxCubemapSize:m,maxAttributes:d,maxVertexUniforms:w,maxVaryings:T,maxFragmentUniforms:A,vertexTextures:R,maxSamples:S}}function d2(i){let e=this,t=null,n=0,s=!1,r=!1,a=new sn,o=new Ue,c={value:null,needsUpdate:!1};this.uniform=c,this.numPlanes=0,this.numIntersection=0,this.init=function(u,f){let p=u.length!==0||f||n!==0||s;return s=f,n=u.length,p},this.beginShadows=function(){r=!0,h(null)},this.endShadows=function(){r=!1},this.setGlobalState=function(u,f){t=h(u,f,0)},this.setState=function(u,f,p){let x=u.clippingPlanes,_=u.clipIntersection,m=u.clipShadows,d=i.get(u);if(!s||x===null||x.length===0||r&&!m)r?h(null):l();else{let w=r?0:n,T=w*4,A=d.clippingState||null;c.value=A,A=h(x,f,T,p);for(let R=0;R!==T;++R)A[R]=t[R];d.clippingState=A,this.numIntersection=_?this.numPlanes:0,this.numPlanes+=w}};function l(){c.value!==t&&(c.value=t,c.needsUpdate=n>0),e.numPlanes=n,e.numIntersection=0}function h(u,f,p,x){let _=u!==null?u.length:0,m=null;if(_!==0){if(m=c.value,x!==!0||m===null){let d=p+_*4,w=f.matrixWorldInverse;o.getNormalMatrix(w),(m===null||m.length<d)&&(m=new Float32Array(d));for(let T=0,A=p;T!==_;++T,A+=4)a.copy(u[T]).applyMatrix4(w,o),a.normal.toArray(m,A),m[A+3]=a.constant}c.value=m,c.needsUpdate=!0}return e.numPlanes=_,e.numIntersection=0,m}}function f2(i){let e=new WeakMap;function t(a,o){return o===Fr?a.mapping=li:o===Or&&(a.mapping=hi),a}function n(a){if(a&&a.isTexture){let o=a.mapping;if(o===Fr||o===Or)if(e.has(a)){let c=e.get(a).texture;return t(c,a.mapping)}else{let c=a.image;if(c&&c.height>0){let l=new xr(c.height);return l.fromEquirectangularTexture(i,a),e.set(a,l),a.addEventListener("dispose",s),t(l.texture,a.mapping)}else return null}}return a}function s(a){let o=a.target;o.removeEventListener("dispose",s);let c=e.get(o);c!==void 0&&(e.delete(o),c.dispose())}function r(){e=new WeakMap}return{get:n,dispose:r}}var Zn=4,Ac=[.125,.215,.35,.446,.526,.582],mi=20,p2=256,Rs=new qi,Ec=new Ze,Fo=null,Oo=0,Bo=0,zo=!1,m2=new F,Ma=class{constructor(e){this._renderer=e,this._pingPongRenderTarget=null,this._lodMax=0,this._cubeSize=0,this._sizeLods=[],this._sigmas=[],this._lodMeshes=[],this._backgroundBox=null,this._cubemapMaterial=null,this._equirectMaterial=null,this._blurMaterial=null,this._ggxMaterial=null}fromScene(e,t=0,n=.1,s=100,r={}){let{size:a=256,position:o=m2}=r;Fo=this._renderer.getRenderTarget(),Oo=this._renderer.getActiveCubeFace(),Bo=this._renderer.getActiveMipmapLevel(),zo=this._renderer.xr.enabled,this._renderer.xr.enabled=!1,this._setSize(a);let c=this._allocateTargets();return c.depthBuffer=!0,this._sceneToCubeUV(e,n,s,c,o),t>0&&this._blur(c,0,0,t),this._applyPMREM(c),this._cleanup(c),c}fromEquirectangular(e,t=null){return this._fromTexture(e,t)}fromCubemap(e,t=null){return this._fromTexture(e,t)}compileCubemapShader(){this._cubemapMaterial===null&&(this._cubemapMaterial=Ic(),this._compileMaterial(this._cubemapMaterial))}compileEquirectangularShader(){this._equirectMaterial===null&&(this._equirectMaterial=Rc(),this._compileMaterial(this._equirectMaterial))}dispose(){this._dispose(),this._cubemapMaterial!==null&&this._cubemapMaterial.dispose(),this._equirectMaterial!==null&&this._equirectMaterial.dispose(),this._backgroundBox!==null&&(this._backgroundBox.geometry.dispose(),this._backgroundBox.material.dispose())}_setSize(e){this._lodMax=Math.floor(Math.log2(e)),this._cubeSize=Math.pow(2,this._lodMax)}_dispose(){this._blurMaterial!==null&&this._blurMaterial.dispose(),this._ggxMaterial!==null&&this._ggxMaterial.dispose(),this._pingPongRenderTarget!==null&&this._pingPongRenderTarget.dispose();for(let e=0;e<this._lodMeshes.length;e++)this._lodMeshes[e].geometry.dispose()}_cleanup(e){this._renderer.setRenderTarget(Fo,Oo,Bo),this._renderer.xr.enabled=zo,e.scissorTest=!1,Ki(e,0,0,e.width,e.height)}_fromTexture(e,t){e.mapping===li||e.mapping===hi?this._setSize(e.image.length===0?16:e.image[0].width||e.image[0].image.width):this._setSize(e.image.width/4),Fo=this._renderer.getRenderTarget(),Oo=this._renderer.getActiveCubeFace(),Bo=this._renderer.getActiveMipmapLevel(),zo=this._renderer.xr.enabled,this._renderer.xr.enabled=!1;let n=t||this._allocateTargets();return this._textureToCubeUV(e,n),this._applyPMREM(n),this._cleanup(n),n}_allocateTargets(){let e=3*Math.max(this._cubeSize,112),t=4*this._cubeSize,n={magFilter:It,minFilter:It,generateMipmaps:!1,type:ui,format:Tt,colorSpace:ri,depthBuffer:!1},s=Cc(e,t,n);if(this._pingPongRenderTarget===null||this._pingPongRenderTarget.width!==e||this._pingPongRenderTarget.height!==t){this._pingPongRenderTarget!==null&&this._dispose(),this._pingPongRenderTarget=Cc(e,t,n);let{_lodMax:r}=this;({lodMeshes:this._lodMeshes,sizeLods:this._sizeLods,sigmas:this._sigmas}=x2(r)),this._blurMaterial=_2(r,e,t),this._ggxMaterial=g2(r,e,t)}return s}_compileMaterial(e){let t=new yt(new Gt,e);this._renderer.compile(t,Rs)}_sceneToCubeUV(e,t,n,s,r){let c=new Nt(90,1,t,n),l=[1,-1,1,1,1,1],h=[1,1,1,-1,-1,-1],u=this._renderer,f=u.autoClear,p=u.toneMapping;u.getClearColor(Ec),u.toneMapping=En,u.autoClear=!1,u.state.buffers.depth.getReversed()&&(u.setRenderTarget(s),u.clearDepth(),u.setRenderTarget(null)),this._backgroundBox===null&&(this._backgroundBox=new yt(new Hi,new fs({name:"PMREM.Background",side:Lt,depthWrite:!1,depthTest:!1})));let _=this._backgroundBox,m=_.material,d=!1,w=e.background;w?w.isColor&&(m.color.copy(w),e.background=null,d=!0):(m.color.copy(Ec),d=!0);for(let T=0;T<6;T++){let A=T%3;A===0?(c.up.set(0,l[T],0),c.position.set(r.x,r.y,r.z),c.lookAt(r.x+h[T],r.y,r.z)):A===1?(c.up.set(0,0,l[T]),c.position.set(r.x,r.y,r.z),c.lookAt(r.x,r.y+h[T],r.z)):(c.up.set(0,l[T],0),c.position.set(r.x,r.y,r.z),c.lookAt(r.x,r.y,r.z+h[T]));let R=this._cubeSize;Ki(s,A*R,T>2?R:0,R,R),u.setRenderTarget(s),d&&u.render(_,c),u.render(e,c)}u.toneMapping=p,u.autoClear=f,e.background=w}_textureToCubeUV(e,t){let n=this._renderer,s=e.mapping===li||e.mapping===hi;s?(this._cubemapMaterial===null&&(this._cubemapMaterial=Ic()),this._cubemapMaterial.uniforms.flipEnvMap.value=e.isRenderTargetTexture===!1?-1:1):this._equirectMaterial===null&&(this._equirectMaterial=Rc());let r=s?this._cubemapMaterial:this._equirectMaterial,a=this._lodMeshes[0];a.material=r;let o=r.uniforms;o.envMap.value=e;let c=this._cubeSize;Ki(t,0,0,3*c,2*c),n.setRenderTarget(t),n.render(a,Rs)}_applyPMREM(e){let t=this._renderer,n=t.autoClear;t.autoClear=!1;let s=this._lodMeshes.length;for(let r=1;r<s;r++)this._applyGGXFilter(e,r-1,r);t.autoClear=n}_applyGGXFilter(e,t,n){let s=this._renderer,r=this._pingPongRenderTarget,a=this._ggxMaterial,o=this._lodMeshes[n];o.material=a;let c=a.uniforms,l=n/(this._lodMeshes.length-1),h=t/(this._lodMeshes.length-1),u=Math.sqrt(l*l-h*h),f=.05+l*.95,p=u*f,{_lodMax:x}=this,_=this._sizeLods[n],m=3*_*(n>x-Zn?n-x+Zn:0),d=4*(this._cubeSize-_);c.envMap.value=e.texture,c.roughness.value=p,c.mipInt.value=x-t,Ki(r,m,d,3*_,2*_),s.setRenderTarget(r),s.render(o,Rs),c.envMap.value=r.texture,c.roughness.value=0,c.mipInt.value=x-n,Ki(e,m,d,3*_,2*_),s.setRenderTarget(e),s.render(o,Rs)}_blur(e,t,n,s,r){let a=this._pingPongRenderTarget;this._halfBlur(e,a,t,n,s,"latitudinal",r),this._halfBlur(a,e,n,n,s,"longitudinal",r)}_halfBlur(e,t,n,s,r,a,o){let c=this._renderer,l=this._blurMaterial;a!=="latitudinal"&&a!=="longitudinal"&&Be("blur direction must be either latitudinal or longitudinal!");let h=3,u=this._lodMeshes[s];u.material=l;let f=l.uniforms,p=this._sizeLods[n]-1,x=isFinite(r)?Math.PI/(2*p):2*Math.PI/(2*mi-1),_=r/x,m=isFinite(r)?1+Math.floor(h*_):mi;m>mi&&Ie(`sigmaRadians, ${r}, is too large and will clip, as it requested ${m} samples when the maximum is set to ${mi}`);let d=[],w=0;for(let I=0;I<mi;++I){let B=I/_,b=Math.exp(-B*B/2);d.push(b),I===0?w+=b:I<m&&(w+=2*b)}for(let I=0;I<d.length;I++)d[I]=d[I]/w;f.envMap.value=e.texture,f.samples.value=m,f.weights.value=d,f.latitudinal.value=a==="latitudinal",o&&(f.poleAxis.value=o);let{_lodMax:T}=this;f.dTheta.value=x,f.mipInt.value=T-n;let A=this._sizeLods[s],R=3*A*(s>T-Zn?s-T+Zn:0),S=4*(this._cubeSize-A);Ki(t,R,S,3*A,2*A),c.setRenderTarget(t),c.render(u,Rs)}};function x2(i){let e=[],t=[],n=[],s=i,r=i-Zn+1+Ac.length;for(let a=0;a<r;a++){let o=Math.pow(2,s);e.push(o);let c=1/o;a>i-Zn?c=Ac[a-i+Zn-1]:a===0&&(c=0),t.push(c);let l=1/(o-2),h=-l,u=1+l,f=[h,h,u,h,u,u,h,h,u,u,h,u],p=6,x=6,_=3,m=2,d=1,w=new Float32Array(_*x*p),T=new Float32Array(m*x*p),A=new Float32Array(d*x*p);for(let S=0;S<p;S++){let I=S%3*2/3-1,B=S>2?0:-1,b=[I,B,0,I+2/3,B,0,I+2/3,B+1,0,I,B,0,I+2/3,B+1,0,I,B+1,0];w.set(b,_*x*S),T.set(f,m*x*S);let y=[S,S,S,S,S,S];A.set(y,d*x*S)}let R=new Gt;R.setAttribute("position",new ft(w,_)),R.setAttribute("uv",new ft(T,m)),R.setAttribute("faceIndex",new ft(A,d)),n.push(new yt(R,null)),s>Zn&&s--}return{lodMeshes:n,sizeLods:e,sigmas:t}}function Cc(i,e,t){let n=new on(i,e,t);return n.texture.mapping=Ss,n.texture.name="PMREM.cubeUv",n.scissorTest=!0,n}function Ki(i,e,t,n,s){i.viewport.set(e,t,n,s),i.scissor.set(e,t,n,s)}function g2(i,e,t){return new _t({name:"PMREMGGXConvolution",defines:{GGX_SAMPLES:p2,CUBEUV_TEXEL_WIDTH:1/e,CUBEUV_TEXEL_HEIGHT:1/t,CUBEUV_MAX_MIP:`${i}.0`},uniforms:{envMap:{value:null},roughness:{value:0},mipInt:{value:0}},vertexShader:Ta(),fragmentShader:`

			precision highp float;
			precision highp int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;
			uniform float roughness;
			uniform float mipInt;

			#define ENVMAP_TYPE_CUBE_UV
			#include <cube_uv_reflection_fragment>

			#define PI 3.14159265359

			// Van der Corput radical inverse
			float radicalInverse_VdC(uint bits) {
				bits = (bits << 16u) | (bits >> 16u);
				bits = ((bits & 0x55555555u) << 1u) | ((bits & 0xAAAAAAAAu) >> 1u);
				bits = ((bits & 0x33333333u) << 2u) | ((bits & 0xCCCCCCCCu) >> 2u);
				bits = ((bits & 0x0F0F0F0Fu) << 4u) | ((bits & 0xF0F0F0F0u) >> 4u);
				bits = ((bits & 0x00FF00FFu) << 8u) | ((bits & 0xFF00FF00u) >> 8u);
				return float(bits) * 2.3283064365386963e-10; // / 0x100000000
			}

			// Hammersley sequence
			vec2 hammersley(uint i, uint N) {
				return vec2(float(i) / float(N), radicalInverse_VdC(i));
			}

			// GGX VNDF importance sampling (Eric Heitz 2018)
			// "Sampling the GGX Distribution of Visible Normals"
			// https://jcgt.org/published/0007/04/01/
			vec3 importanceSampleGGX_VNDF(vec2 Xi, vec3 V, float roughness) {
				float alpha = roughness * roughness;

				// Section 3.2: Transform view direction to hemisphere configuration
				vec3 Vh = normalize(vec3(alpha * V.x, alpha * V.y, V.z));

				// Section 4.1: Orthonormal basis
				float lensq = Vh.x * Vh.x + Vh.y * Vh.y;
				vec3 T1 = lensq > 0.0 ? vec3(-Vh.y, Vh.x, 0.0) / sqrt(lensq) : vec3(1.0, 0.0, 0.0);
				vec3 T2 = cross(Vh, T1);

				// Section 4.2: Parameterization of projected area
				float r = sqrt(Xi.x);
				float phi = 2.0 * PI * Xi.y;
				float t1 = r * cos(phi);
				float t2 = r * sin(phi);
				float s = 0.5 * (1.0 + Vh.z);
				t2 = (1.0 - s) * sqrt(1.0 - t1 * t1) + s * t2;

				// Section 4.3: Reprojection onto hemisphere
				vec3 Nh = t1 * T1 + t2 * T2 + sqrt(max(0.0, 1.0 - t1 * t1 - t2 * t2)) * Vh;

				// Section 3.4: Transform back to ellipsoid configuration
				return normalize(vec3(alpha * Nh.x, alpha * Nh.y, max(0.0, Nh.z)));
			}

			void main() {
				vec3 N = normalize(vOutputDirection);
				vec3 V = N; // Assume view direction equals normal for pre-filtering

				vec3 prefilteredColor = vec3(0.0);
				float totalWeight = 0.0;

				// For very low roughness, just sample the environment directly
				if (roughness < 0.001) {
					gl_FragColor = vec4(bilinearCubeUV(envMap, N, mipInt), 1.0);
					return;
				}

				// Tangent space basis for VNDF sampling
				vec3 up = abs(N.z) < 0.999 ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
				vec3 tangent = normalize(cross(up, N));
				vec3 bitangent = cross(N, tangent);

				for(uint i = 0u; i < uint(GGX_SAMPLES); i++) {
					vec2 Xi = hammersley(i, uint(GGX_SAMPLES));

					// For PMREM, V = N, so in tangent space V is always (0, 0, 1)
					vec3 H_tangent = importanceSampleGGX_VNDF(Xi, vec3(0.0, 0.0, 1.0), roughness);

					// Transform H back to world space
					vec3 H = normalize(tangent * H_tangent.x + bitangent * H_tangent.y + N * H_tangent.z);
					vec3 L = normalize(2.0 * dot(V, H) * H - V);

					float NdotL = max(dot(N, L), 0.0);

					if(NdotL > 0.0) {
						// Sample environment at fixed mip level
						// VNDF importance sampling handles the distribution filtering
						vec3 sampleColor = bilinearCubeUV(envMap, L, mipInt);

						// Weight by NdotL for the split-sum approximation
						// VNDF PDF naturally accounts for the visible microfacet distribution
						prefilteredColor += sampleColor * NdotL;
						totalWeight += NdotL;
					}
				}

				if (totalWeight > 0.0) {
					prefilteredColor = prefilteredColor / totalWeight;
				}

				gl_FragColor = vec4(prefilteredColor, 1.0);
			}
		`,blending:un,depthTest:!1,depthWrite:!1})}function _2(i,e,t){let n=new Float32Array(mi),s=new F(0,1,0);return new _t({name:"SphericalGaussianBlur",defines:{n:mi,CUBEUV_TEXEL_WIDTH:1/e,CUBEUV_TEXEL_HEIGHT:1/t,CUBEUV_MAX_MIP:`${i}.0`},uniforms:{envMap:{value:null},samples:{value:1},weights:{value:n},latitudinal:{value:!1},dTheta:{value:0},mipInt:{value:0},poleAxis:{value:s}},vertexShader:Ta(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;
			uniform int samples;
			uniform float weights[ n ];
			uniform bool latitudinal;
			uniform float dTheta;
			uniform float mipInt;
			uniform vec3 poleAxis;

			#define ENVMAP_TYPE_CUBE_UV
			#include <cube_uv_reflection_fragment>

			vec3 getSample( float theta, vec3 axis ) {

				float cosTheta = cos( theta );
				// Rodrigues' axis-angle rotation
				vec3 sampleDirection = vOutputDirection * cosTheta
					+ cross( axis, vOutputDirection ) * sin( theta )
					+ axis * dot( axis, vOutputDirection ) * ( 1.0 - cosTheta );

				return bilinearCubeUV( envMap, sampleDirection, mipInt );

			}

			void main() {

				vec3 axis = latitudinal ? poleAxis : cross( poleAxis, vOutputDirection );

				if ( all( equal( axis, vec3( 0.0 ) ) ) ) {

					axis = vec3( vOutputDirection.z, 0.0, - vOutputDirection.x );

				}

				axis = normalize( axis );

				gl_FragColor = vec4( 0.0, 0.0, 0.0, 1.0 );
				gl_FragColor.rgb += weights[ 0 ] * getSample( 0.0, axis );

				for ( int i = 1; i < n; i++ ) {

					if ( i >= samples ) {

						break;

					}

					float theta = dTheta * float( i );
					gl_FragColor.rgb += weights[ i ] * getSample( -1.0 * theta, axis );
					gl_FragColor.rgb += weights[ i ] * getSample( theta, axis );

				}

			}
		`,blending:un,depthTest:!1,depthWrite:!1})}function Rc(){return new _t({name:"EquirectangularToCubeUV",uniforms:{envMap:{value:null}},vertexShader:Ta(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;

			#include <common>

			void main() {

				vec3 outputDirection = normalize( vOutputDirection );
				vec2 uv = equirectUv( outputDirection );

				gl_FragColor = vec4( texture2D ( envMap, uv ).rgb, 1.0 );

			}
		`,blending:un,depthTest:!1,depthWrite:!1})}function Ic(){return new _t({name:"CubemapToCubeUV",uniforms:{envMap:{value:null},flipEnvMap:{value:-1}},vertexShader:Ta(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			uniform float flipEnvMap;

			varying vec3 vOutputDirection;

			uniform samplerCube envMap;

			void main() {

				gl_FragColor = textureCube( envMap, vec3( flipEnvMap * vOutputDirection.x, vOutputDirection.yz ) );

			}
		`,blending:un,depthTest:!1,depthWrite:!1})}function Ta(){return`

		precision mediump float;
		precision mediump int;

		attribute float faceIndex;

		varying vec3 vOutputDirection;

		// RH coordinate system; PMREM face-indexing convention
		vec3 getDirection( vec2 uv, float face ) {

			uv = 2.0 * uv - 1.0;

			vec3 direction = vec3( uv, 1.0 );

			if ( face == 0.0 ) {

				direction = direction.zyx; // ( 1, v, u ) pos x

			} else if ( face == 1.0 ) {

				direction = direction.xzy;
				direction.xz *= -1.0; // ( -u, 1, -v ) pos y

			} else if ( face == 2.0 ) {

				direction.x *= -1.0; // ( -u, v, 1 ) pos z

			} else if ( face == 3.0 ) {

				direction = direction.zyx;
				direction.xz *= -1.0; // ( -1, v, -u ) neg x

			} else if ( face == 4.0 ) {

				direction = direction.xzy;
				direction.xy *= -1.0; // ( -u, -1, v ) neg y

			} else if ( face == 5.0 ) {

				direction.z *= -1.0; // ( u, v, -1 ) neg z

			}

			return direction;

		}

		void main() {

			vOutputDirection = getDirection( uv, faceIndex );
			gl_Position = vec4( position, 1.0 );

		}
	`}function v2(i){let e=new WeakMap,t=null;function n(o){if(o&&o.isTexture){let c=o.mapping,l=c===Fr||c===Or,h=c===li||c===hi;if(l||h){let u=e.get(o),f=u!==void 0?u.texture.pmremVersion:0;if(o.isRenderTargetTexture&&o.pmremVersion!==f)return t===null&&(t=new Ma(i)),u=l?t.fromEquirectangular(o,u):t.fromCubemap(o,u),u.texture.pmremVersion=o.pmremVersion,e.set(o,u),u.texture;if(u!==void 0)return u.texture;{let p=o.image;return l&&p&&p.height>0||h&&p&&s(p)?(t===null&&(t=new Ma(i)),u=l?t.fromEquirectangular(o):t.fromCubemap(o),u.texture.pmremVersion=o.pmremVersion,e.set(o,u),o.addEventListener("dispose",r),u.texture):null}}}return o}function s(o){let c=0,l=6;for(let h=0;h<l;h++)o[h]!==void 0&&c++;return c===l}function r(o){let c=o.target;c.removeEventListener("dispose",r);let l=e.get(c);l!==void 0&&(e.delete(c),l.dispose())}function a(){e=new WeakMap,t!==null&&(t.dispose(),t=null)}return{get:n,dispose:a}}function y2(i){let e={};function t(n){if(e[n]!==void 0)return e[n];let s=i.getExtension(n);return e[n]=s,s}return{has:function(n){return t(n)!==null},init:function(){t("EXT_color_buffer_float"),t("WEBGL_clip_cull_distance"),t("OES_texture_float_linear"),t("EXT_color_buffer_half_float"),t("WEBGL_multisampled_render_to_texture"),t("WEBGL_render_shared_exponent")},get:function(n){let s=t(n);return s===null&&Vi("WebGLRenderer: "+n+" extension not supported."),s}}}function b2(i,e,t,n){let s={},r=new WeakMap;function a(u){let f=u.target;f.index!==null&&e.remove(f.index);for(let x in f.attributes)e.remove(f.attributes[x]);f.removeEventListener("dispose",a),delete s[f.id];let p=r.get(f);p&&(e.remove(p),r.delete(f)),n.releaseStatesOfGeometry(f),f.isInstancedBufferGeometry===!0&&delete f._maxInstanceCount,t.memory.geometries--}function o(u,f){return s[f.id]===!0||(f.addEventListener("dispose",a),s[f.id]=!0,t.memory.geometries++),f}function c(u){let f=u.attributes;for(let p in f)e.update(f[p],i.ARRAY_BUFFER)}function l(u){let f=[],p=u.index,x=u.attributes.position,_=0;if(p!==null){let w=p.array;_=p.version;for(let T=0,A=w.length;T<A;T+=3){let R=w[T+0],S=w[T+1],I=w[T+2];f.push(R,S,S,I,I,R)}}else if(x!==void 0){let w=x.array;_=x.version;for(let T=0,A=w.length/3-1;T<A;T+=3){let R=T+0,S=T+1,I=T+2;f.push(R,S,S,I,I,R)}}else return;let m=new(Ro(f)?ms:ps)(f,1);m.version=_;let d=r.get(u);d&&e.remove(d),r.set(u,m)}function h(u){let f=r.get(u);if(f){let p=u.index;p!==null&&f.version<p.version&&l(u)}else l(u);return r.get(u)}return{get:o,update:c,getWireframeAttribute:h}}function M2(i,e,t){let n;function s(f){n=f}let r,a;function o(f){r=f.type,a=f.bytesPerElement}function c(f,p){i.drawElements(n,p,r,f*a),t.update(p,n,1)}function l(f,p,x){x!==0&&(i.drawElementsInstanced(n,p,r,f*a,x),t.update(p,n,x))}function h(f,p,x){if(x===0)return;e.get("WEBGL_multi_draw").multiDrawElementsWEBGL(n,p,0,r,f,0,x);let m=0;for(let d=0;d<x;d++)m+=p[d];t.update(m,n,1)}function u(f,p,x,_){if(x===0)return;let m=e.get("WEBGL_multi_draw");if(m===null)for(let d=0;d<f.length;d++)l(f[d]/a,p[d],_[d]);else{m.multiDrawElementsInstancedWEBGL(n,p,0,r,f,0,_,0,x);let d=0;for(let w=0;w<x;w++)d+=p[w]*_[w];t.update(d,n,1)}}this.setMode=s,this.setIndex=o,this.render=c,this.renderInstances=l,this.renderMultiDraw=h,this.renderMultiDrawInstances=u}function S2(i){let e={geometries:0,textures:0},t={frame:0,calls:0,triangles:0,points:0,lines:0};function n(r,a,o){switch(t.calls++,a){case i.TRIANGLES:t.triangles+=o*(r/3);break;case i.LINES:t.lines+=o*(r/2);break;case i.LINE_STRIP:t.lines+=o*(r-1);break;case i.LINE_LOOP:t.lines+=o*r;break;case i.POINTS:t.points+=o*r;break;default:Be("WebGLInfo: Unknown draw mode:",a);break}}function s(){t.calls=0,t.triangles=0,t.points=0,t.lines=0}return{memory:e,render:t,programs:null,autoReset:!0,reset:s,update:n}}function T2(i,e,t){let n=new WeakMap,s=new it;function r(a,o,c){let l=a.morphTargetInfluences,h=o.morphAttributes.position||o.morphAttributes.normal||o.morphAttributes.color,u=h!==void 0?h.length:0,f=n.get(o);if(f===void 0||f.count!==u){let b=function(){I.dispose(),n.delete(o),o.removeEventListener("dispose",b)};f!==void 0&&f.texture.dispose();let p=o.morphAttributes.position!==void 0,x=o.morphAttributes.normal!==void 0,_=o.morphAttributes.color!==void 0,m=o.morphAttributes.position||[],d=o.morphAttributes.normal||[],w=o.morphAttributes.color||[],T=0;p===!0&&(T=1),x===!0&&(T=2),_===!0&&(T=3);let A=o.attributes.position.count*T,R=1;A>e.maxTextureSize&&(R=Math.ceil(A/e.maxTextureSize),A=e.maxTextureSize);let S=new Float32Array(A*R*4*u),I=new us(S,A,R,u);I.type=Ot,I.needsUpdate=!0;let B=T*4;for(let y=0;y<u;y++){let P=m[y],z=d[y],k=w[y],H=A*R*4*y;for(let Z=0;Z<P.count;Z++){let q=Z*B;p===!0&&(s.fromBufferAttribute(P,Z),S[H+q+0]=s.x,S[H+q+1]=s.y,S[H+q+2]=s.z,S[H+q+3]=0),x===!0&&(s.fromBufferAttribute(z,Z),S[H+q+4]=s.x,S[H+q+5]=s.y,S[H+q+6]=s.z,S[H+q+7]=0),_===!0&&(s.fromBufferAttribute(k,Z),S[H+q+8]=s.x,S[H+q+9]=s.y,S[H+q+10]=s.z,S[H+q+11]=k.itemSize===4?s.w:1)}}f={count:u,texture:I,size:new Ye(A,R)},n.set(o,f),o.addEventListener("dispose",b)}if(a.isInstancedMesh===!0&&a.morphTexture!==null)c.getUniforms().setValue(i,"morphTexture",a.morphTexture,t);else{let p=0;for(let _=0;_<l.length;_++)p+=l[_];let x=o.morphTargetsRelative?1:1-p;c.getUniforms().setValue(i,"morphTargetBaseInfluence",x),c.getUniforms().setValue(i,"morphTargetInfluences",l)}c.getUniforms().setValue(i,"morphTargetsTexture",f.texture,t),c.getUniforms().setValue(i,"morphTargetsTextureSize",f.size)}return{update:r}}function w2(i,e,t,n){let s=new WeakMap;function r(c){let l=n.render.frame,h=c.geometry,u=e.get(c,h);if(s.get(u)!==l&&(e.update(u),s.set(u,l)),c.isInstancedMesh&&(c.hasEventListener("dispose",o)===!1&&c.addEventListener("dispose",o),s.get(c)!==l&&(t.update(c.instanceMatrix,i.ARRAY_BUFFER),c.instanceColor!==null&&t.update(c.instanceColor,i.ARRAY_BUFFER),s.set(c,l))),c.isSkinnedMesh){let f=c.skeleton;s.get(f)!==l&&(f.update(),s.set(f,l))}return u}function a(){s=new WeakMap}function o(c){let l=c.target;l.removeEventListener("dispose",o),t.remove(l.instanceMatrix),l.instanceColor!==null&&t.remove(l.instanceColor)}return{update:r,dispose:a}}var Jc=new Pt,Pc=new vs(1,1),$c=new us,Kc=new fr,Qc=new gs,Lc=[],Dc=[],Uc=new Float32Array(16),Nc=new Float32Array(9),Fc=new Float32Array(4);function ji(i,e,t){let n=i[0];if(n<=0||n>0)return i;let s=e*t,r=Lc[s];if(r===void 0&&(r=new Float32Array(s),Lc[s]=r),e!==0){n.toArray(r,0);for(let a=1,o=0;a!==e;++a)o+=t,i[a].toArray(r,o)}return r}function mt(i,e){if(i.length!==e.length)return!1;for(let t=0,n=i.length;t<n;t++)if(i[t]!==e[t])return!1;return!0}function xt(i,e){for(let t=0,n=e.length;t<n;t++)i[t]=e[t]}function wa(i,e){let t=Dc[e];t===void 0&&(t=new Int32Array(e),Dc[e]=t);for(let n=0;n!==e;++n)t[n]=i.allocateTextureUnit();return t}function A2(i,e){let t=this.cache;t[0]!==e&&(i.uniform1f(this.addr,e),t[0]=e)}function E2(i,e){let t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y)&&(i.uniform2f(this.addr,e.x,e.y),t[0]=e.x,t[1]=e.y);else{if(mt(t,e))return;i.uniform2fv(this.addr,e),xt(t,e)}}function C2(i,e){let t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z)&&(i.uniform3f(this.addr,e.x,e.y,e.z),t[0]=e.x,t[1]=e.y,t[2]=e.z);else if(e.r!==void 0)(t[0]!==e.r||t[1]!==e.g||t[2]!==e.b)&&(i.uniform3f(this.addr,e.r,e.g,e.b),t[0]=e.r,t[1]=e.g,t[2]=e.b);else{if(mt(t,e))return;i.uniform3fv(this.addr,e),xt(t,e)}}function R2(i,e){let t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z||t[3]!==e.w)&&(i.uniform4f(this.addr,e.x,e.y,e.z,e.w),t[0]=e.x,t[1]=e.y,t[2]=e.z,t[3]=e.w);else{if(mt(t,e))return;i.uniform4fv(this.addr,e),xt(t,e)}}function I2(i,e){let t=this.cache,n=e.elements;if(n===void 0){if(mt(t,e))return;i.uniformMatrix2fv(this.addr,!1,e),xt(t,e)}else{if(mt(t,n))return;Fc.set(n),i.uniformMatrix2fv(this.addr,!1,Fc),xt(t,n)}}function P2(i,e){let t=this.cache,n=e.elements;if(n===void 0){if(mt(t,e))return;i.uniformMatrix3fv(this.addr,!1,e),xt(t,e)}else{if(mt(t,n))return;Nc.set(n),i.uniformMatrix3fv(this.addr,!1,Nc),xt(t,n)}}function L2(i,e){let t=this.cache,n=e.elements;if(n===void 0){if(mt(t,e))return;i.uniformMatrix4fv(this.addr,!1,e),xt(t,e)}else{if(mt(t,n))return;Uc.set(n),i.uniformMatrix4fv(this.addr,!1,Uc),xt(t,n)}}function D2(i,e){let t=this.cache;t[0]!==e&&(i.uniform1i(this.addr,e),t[0]=e)}function U2(i,e){let t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y)&&(i.uniform2i(this.addr,e.x,e.y),t[0]=e.x,t[1]=e.y);else{if(mt(t,e))return;i.uniform2iv(this.addr,e),xt(t,e)}}function N2(i,e){let t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z)&&(i.uniform3i(this.addr,e.x,e.y,e.z),t[0]=e.x,t[1]=e.y,t[2]=e.z);else{if(mt(t,e))return;i.uniform3iv(this.addr,e),xt(t,e)}}function F2(i,e){let t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z||t[3]!==e.w)&&(i.uniform4i(this.addr,e.x,e.y,e.z,e.w),t[0]=e.x,t[1]=e.y,t[2]=e.z,t[3]=e.w);else{if(mt(t,e))return;i.uniform4iv(this.addr,e),xt(t,e)}}function O2(i,e){let t=this.cache;t[0]!==e&&(i.uniform1ui(this.addr,e),t[0]=e)}function B2(i,e){let t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y)&&(i.uniform2ui(this.addr,e.x,e.y),t[0]=e.x,t[1]=e.y);else{if(mt(t,e))return;i.uniform2uiv(this.addr,e),xt(t,e)}}function z2(i,e){let t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z)&&(i.uniform3ui(this.addr,e.x,e.y,e.z),t[0]=e.x,t[1]=e.y,t[2]=e.z);else{if(mt(t,e))return;i.uniform3uiv(this.addr,e),xt(t,e)}}function V2(i,e){let t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z||t[3]!==e.w)&&(i.uniform4ui(this.addr,e.x,e.y,e.z,e.w),t[0]=e.x,t[1]=e.y,t[2]=e.z,t[3]=e.w);else{if(mt(t,e))return;i.uniform4uiv(this.addr,e),xt(t,e)}}function k2(i,e,t){let n=this.cache,s=t.allocateTextureUnit();n[0]!==s&&(i.uniform1i(this.addr,s),n[0]=s);let r;this.type===i.SAMPLER_2D_SHADOW?(Pc.compareFunction=Eo,r=Pc):r=Jc,t.setTexture2D(e||r,s)}function G2(i,e,t){let n=this.cache,s=t.allocateTextureUnit();n[0]!==s&&(i.uniform1i(this.addr,s),n[0]=s),t.setTexture3D(e||Kc,s)}function H2(i,e,t){let n=this.cache,s=t.allocateTextureUnit();n[0]!==s&&(i.uniform1i(this.addr,s),n[0]=s),t.setTextureCube(e||Qc,s)}function W2(i,e,t){let n=this.cache,s=t.allocateTextureUnit();n[0]!==s&&(i.uniform1i(this.addr,s),n[0]=s),t.setTexture2DArray(e||$c,s)}function X2(i){switch(i){case 5126:return A2;case 35664:return E2;case 35665:return C2;case 35666:return R2;case 35674:return I2;case 35675:return P2;case 35676:return L2;case 5124:case 35670:return D2;case 35667:case 35671:return U2;case 35668:case 35672:return N2;case 35669:case 35673:return F2;case 5125:return O2;case 36294:return B2;case 36295:return z2;case 36296:return V2;case 35678:case 36198:case 36298:case 36306:case 35682:return k2;case 35679:case 36299:case 36307:return G2;case 35680:case 36300:case 36308:case 36293:return H2;case 36289:case 36303:case 36311:case 36292:return W2}}function q2(i,e){i.uniform1fv(this.addr,e)}function Y2(i,e){let t=ji(e,this.size,2);i.uniform2fv(this.addr,t)}function Z2(i,e){let t=ji(e,this.size,3);i.uniform3fv(this.addr,t)}function J2(i,e){let t=ji(e,this.size,4);i.uniform4fv(this.addr,t)}function $2(i,e){let t=ji(e,this.size,4);i.uniformMatrix2fv(this.addr,!1,t)}function K2(i,e){let t=ji(e,this.size,9);i.uniformMatrix3fv(this.addr,!1,t)}function Q2(i,e){let t=ji(e,this.size,16);i.uniformMatrix4fv(this.addr,!1,t)}function j2(i,e){i.uniform1iv(this.addr,e)}function ed(i,e){i.uniform2iv(this.addr,e)}function td(i,e){i.uniform3iv(this.addr,e)}function nd(i,e){i.uniform4iv(this.addr,e)}function id(i,e){i.uniform1uiv(this.addr,e)}function sd(i,e){i.uniform2uiv(this.addr,e)}function rd(i,e){i.uniform3uiv(this.addr,e)}function ad(i,e){i.uniform4uiv(this.addr,e)}function od(i,e,t){let n=this.cache,s=e.length,r=wa(t,s);mt(n,r)||(i.uniform1iv(this.addr,r),xt(n,r));for(let a=0;a!==s;++a)t.setTexture2D(e[a]||Jc,r[a])}function cd(i,e,t){let n=this.cache,s=e.length,r=wa(t,s);mt(n,r)||(i.uniform1iv(this.addr,r),xt(n,r));for(let a=0;a!==s;++a)t.setTexture3D(e[a]||Kc,r[a])}function ld(i,e,t){let n=this.cache,s=e.length,r=wa(t,s);mt(n,r)||(i.uniform1iv(this.addr,r),xt(n,r));for(let a=0;a!==s;++a)t.setTextureCube(e[a]||Qc,r[a])}function hd(i,e,t){let n=this.cache,s=e.length,r=wa(t,s);mt(n,r)||(i.uniform1iv(this.addr,r),xt(n,r));for(let a=0;a!==s;++a)t.setTexture2DArray(e[a]||$c,r[a])}function ud(i){switch(i){case 5126:return q2;case 35664:return Y2;case 35665:return Z2;case 35666:return J2;case 35674:return $2;case 35675:return K2;case 35676:return Q2;case 5124:case 35670:return j2;case 35667:case 35671:return ed;case 35668:case 35672:return td;case 35669:case 35673:return nd;case 5125:return id;case 36294:return sd;case 36295:return rd;case 36296:return ad;case 35678:case 36198:case 36298:case 36306:case 35682:return od;case 35679:case 36299:case 36307:return cd;case 35680:case 36300:case 36308:case 36293:return ld;case 36289:case 36303:case 36311:case 36292:return hd}}var ko=class{constructor(e,t,n){this.id=e,this.addr=n,this.cache=[],this.type=t.type,this.setValue=X2(t.type)}},Go=class{constructor(e,t,n){this.id=e,this.addr=n,this.cache=[],this.type=t.type,this.size=t.size,this.setValue=ud(t.type)}},Ho=class{constructor(e){this.id=e,this.seq=[],this.map={}}setValue(e,t,n){let s=this.seq;for(let r=0,a=s.length;r!==a;++r){let o=s[r];o.setValue(e,t[o.id],n)}}},Vo=/(\w+)(\])?(\[|\.)?/g;function Oc(i,e){i.seq.push(e),i.map[e.id]=e}function dd(i,e,t){let n=i.name,s=n.length;for(Vo.lastIndex=0;;){let r=Vo.exec(n),a=Vo.lastIndex,o=r[1],c=r[2]==="]",l=r[3];if(c&&(o=o|0),l===void 0||l==="["&&a+2===s){Oc(t,l===void 0?new ko(o,i,e):new Go(o,i,e));break}else{let u=t.map[o];u===void 0&&(u=new Ho(o),Oc(t,u)),t=u}}}var Qi=class{constructor(e,t){this.seq=[],this.map={};let n=e.getProgramParameter(t,e.ACTIVE_UNIFORMS);for(let s=0;s<n;++s){let r=e.getActiveUniform(t,s),a=e.getUniformLocation(t,r.name);dd(r,a,this)}}setValue(e,t,n,s){let r=this.map[t];r!==void 0&&r.setValue(e,n,s)}setOptional(e,t,n){let s=t[n];s!==void 0&&this.setValue(e,n,s)}static upload(e,t,n,s){for(let r=0,a=t.length;r!==a;++r){let o=t[r],c=n[o.id];c.needsUpdate!==!1&&o.setValue(e,c.value,s)}}static seqWithValue(e,t){let n=[];for(let s=0,r=e.length;s!==r;++s){let a=e[s];a.id in t&&n.push(a)}return n}};function Bc(i,e,t){let n=i.createShader(e);return i.shaderSource(n,t),i.compileShader(n),n}var fd=37297,pd=0;function md(i,e){let t=i.split(`
`),n=[],s=Math.max(e-6,0),r=Math.min(e+6,t.length);for(let a=s;a<r;a++){let o=a+1;n.push(`${o===e?">":" "} ${o}: ${t[a]}`)}return n.join(`
`)}var zc=new Ue;function xd(i){Xe._getMatrix(zc,Xe.workingColorSpace,i);let e=`mat3( ${zc.elements.map(t=>t.toFixed(4))} )`;switch(Xe.getTransfer(i)){case ls:return[e,"LinearTransferOETF"];case Je:return[e,"sRGBTransferOETF"];default:return Ie("WebGLProgram: Unsupported color space: ",i),[e,"LinearTransferOETF"]}}function Vc(i,e,t){let n=i.getShaderParameter(e,i.COMPILE_STATUS),r=(i.getShaderInfoLog(e)||"").trim();if(n&&r==="")return"";let a=/ERROR: 0:(\d+)/.exec(r);if(a){let o=parseInt(a[1]);return t.toUpperCase()+`

`+r+`

`+md(i.getShaderSource(e),o)}else return r}function gd(i,e){let t=xd(e);return[`vec4 ${i}( vec4 value ) {`,`	return ${t[1]}( vec4( value.rgb * ${t[0]}, value.a ) );`,"}"].join(`
`)}function _d(i,e){let t;switch(e){case nc:t="Linear";break;case ic:t="Reinhard";break;case sc:t="Cineon";break;case rc:t="ACESFilmic";break;case oc:t="AgX";break;case cc:t="Neutral";break;case ac:t="Custom";break;default:Ie("WebGLProgram: Unsupported toneMapping:",e),t="Linear"}return"vec3 "+i+"( vec3 color ) { return "+t+"ToneMapping( color ); }"}var ba=new F;function vd(){Xe.getLuminanceCoefficients(ba);let i=ba.x.toFixed(4),e=ba.y.toFixed(4),t=ba.z.toFixed(4);return["float luminance( const in vec3 rgb ) {",`	const vec3 weights = vec3( ${i}, ${e}, ${t} );`,"	return dot( weights, rgb );","}"].join(`
`)}function yd(i){return[i.extensionClipCullDistance?"#extension GL_ANGLE_clip_cull_distance : require":"",i.extensionMultiDraw?"#extension GL_ANGLE_multi_draw : require":""].filter(Is).join(`
`)}function bd(i){let e=[];for(let t in i){let n=i[t];n!==!1&&e.push("#define "+t+" "+n)}return e.join(`
`)}function Md(i,e){let t={},n=i.getProgramParameter(e,i.ACTIVE_ATTRIBUTES);for(let s=0;s<n;s++){let r=i.getActiveAttrib(e,s),a=r.name,o=1;r.type===i.FLOAT_MAT2&&(o=2),r.type===i.FLOAT_MAT3&&(o=3),r.type===i.FLOAT_MAT4&&(o=4),t[a]={type:r.type,location:i.getAttribLocation(e,a),locationSize:o}}return t}function Is(i){return i!==""}function kc(i,e){let t=e.numSpotLightShadows+e.numSpotLightMaps-e.numSpotLightShadowsWithMaps;return i.replace(/NUM_DIR_LIGHTS/g,e.numDirLights).replace(/NUM_SPOT_LIGHTS/g,e.numSpotLights).replace(/NUM_SPOT_LIGHT_MAPS/g,e.numSpotLightMaps).replace(/NUM_SPOT_LIGHT_COORDS/g,t).replace(/NUM_RECT_AREA_LIGHTS/g,e.numRectAreaLights).replace(/NUM_POINT_LIGHTS/g,e.numPointLights).replace(/NUM_HEMI_LIGHTS/g,e.numHemiLights).replace(/NUM_DIR_LIGHT_SHADOWS/g,e.numDirLightShadows).replace(/NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS/g,e.numSpotLightShadowsWithMaps).replace(/NUM_SPOT_LIGHT_SHADOWS/g,e.numSpotLightShadows).replace(/NUM_POINT_LIGHT_SHADOWS/g,e.numPointLightShadows)}function Gc(i,e){return i.replace(/NUM_CLIPPING_PLANES/g,e.numClippingPlanes).replace(/UNION_CLIPPING_PLANES/g,e.numClippingPlanes-e.numClipIntersection)}var Sd=/^[ \t]*#include +<([\w\d./]+)>/gm;function Wo(i){return i.replace(Sd,wd)}var Td=new Map;function wd(i,e){let t=Fe[e];if(t===void 0){let n=Td.get(e);if(n!==void 0)t=Fe[n],Ie('WebGLRenderer: Shader chunk "%s" has been deprecated. Use "%s" instead.',e,n);else throw new Error("Can not resolve #include <"+e+">")}return Wo(t)}var Ad=/#pragma unroll_loop_start\s+for\s*\(\s*int\s+i\s*=\s*(\d+)\s*;\s*i\s*<\s*(\d+)\s*;\s*i\s*\+\+\s*\)\s*{([\s\S]+?)}\s+#pragma unroll_loop_end/g;function Hc(i){return i.replace(Ad,Ed)}function Ed(i,e,t,n){let s="";for(let r=parseInt(e);r<parseInt(t);r++)s+=n.replace(/\[\s*i\s*\]/g,"[ "+r+" ]").replace(/UNROLLED_LOOP_INDEX/g,r);return s}function Wc(i){let e=`precision ${i.precision} float;
	precision ${i.precision} int;
	precision ${i.precision} sampler2D;
	precision ${i.precision} samplerCube;
	precision ${i.precision} sampler3D;
	precision ${i.precision} sampler2DArray;
	precision ${i.precision} sampler2DShadow;
	precision ${i.precision} samplerCubeShadow;
	precision ${i.precision} sampler2DArrayShadow;
	precision ${i.precision} isampler2D;
	precision ${i.precision} isampler3D;
	precision ${i.precision} isamplerCube;
	precision ${i.precision} isampler2DArray;
	precision ${i.precision} usampler2D;
	precision ${i.precision} usampler3D;
	precision ${i.precision} usamplerCube;
	precision ${i.precision} usampler2DArray;
	`;return i.precision==="highp"?e+=`
#define HIGH_PRECISION`:i.precision==="mediump"?e+=`
#define MEDIUM_PRECISION`:i.precision==="lowp"&&(e+=`
#define LOW_PRECISION`),e}function Cd(i){let e="SHADOWMAP_TYPE_BASIC";return i.shadowMapType===po?e="SHADOWMAP_TYPE_PCF":i.shadowMapType===N1?e="SHADOWMAP_TYPE_PCF_SOFT":i.shadowMapType===hn&&(e="SHADOWMAP_TYPE_VSM"),e}function Rd(i){let e="ENVMAP_TYPE_CUBE";if(i.envMap)switch(i.envMapMode){case li:case hi:e="ENVMAP_TYPE_CUBE";break;case Ss:e="ENVMAP_TYPE_CUBE_UV";break}return e}function Id(i){let e="ENVMAP_MODE_REFLECTION";return i.envMap&&i.envMapMode===hi&&(e="ENVMAP_MODE_REFRACTION"),e}function Pd(i){let e="ENVMAP_BLENDING_NONE";if(i.envMap)switch(i.combine){case _o:e="ENVMAP_BLENDING_MULTIPLY";break;case ec:e="ENVMAP_BLENDING_MIX";break;case tc:e="ENVMAP_BLENDING_ADD";break}return e}function Ld(i){let e=i.envMapCubeUVHeight;if(e===null)return null;let t=Math.log2(e)-2,n=1/e;return{texelWidth:1/(3*Math.max(Math.pow(2,t),112)),texelHeight:n,maxMip:t}}function Dd(i,e,t,n){let s=i.getContext(),r=t.defines,a=t.vertexShader,o=t.fragmentShader,c=Cd(t),l=Rd(t),h=Id(t),u=Pd(t),f=Ld(t),p=yd(t),x=bd(r),_=s.createProgram(),m,d,w=t.glslVersion?"#version "+t.glslVersion+`
`:"";t.isRawShaderMaterial?(m=["#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,x].filter(Is).join(`
`),m.length>0&&(m+=`
`),d=["#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,x].filter(Is).join(`
`),d.length>0&&(d+=`
`)):(m=[Wc(t),"#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,x,t.extensionClipCullDistance?"#define USE_CLIP_DISTANCE":"",t.batching?"#define USE_BATCHING":"",t.batchingColor?"#define USE_BATCHING_COLOR":"",t.instancing?"#define USE_INSTANCING":"",t.instancingColor?"#define USE_INSTANCING_COLOR":"",t.instancingMorph?"#define USE_INSTANCING_MORPH":"",t.useFog&&t.fog?"#define USE_FOG":"",t.useFog&&t.fogExp2?"#define FOG_EXP2":"",t.map?"#define USE_MAP":"",t.envMap?"#define USE_ENVMAP":"",t.envMap?"#define "+h:"",t.lightMap?"#define USE_LIGHTMAP":"",t.aoMap?"#define USE_AOMAP":"",t.bumpMap?"#define USE_BUMPMAP":"",t.normalMap?"#define USE_NORMALMAP":"",t.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",t.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",t.displacementMap?"#define USE_DISPLACEMENTMAP":"",t.emissiveMap?"#define USE_EMISSIVEMAP":"",t.anisotropy?"#define USE_ANISOTROPY":"",t.anisotropyMap?"#define USE_ANISOTROPYMAP":"",t.clearcoatMap?"#define USE_CLEARCOATMAP":"",t.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",t.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",t.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",t.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",t.specularMap?"#define USE_SPECULARMAP":"",t.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",t.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",t.roughnessMap?"#define USE_ROUGHNESSMAP":"",t.metalnessMap?"#define USE_METALNESSMAP":"",t.alphaMap?"#define USE_ALPHAMAP":"",t.alphaHash?"#define USE_ALPHAHASH":"",t.transmission?"#define USE_TRANSMISSION":"",t.transmissionMap?"#define USE_TRANSMISSIONMAP":"",t.thicknessMap?"#define USE_THICKNESSMAP":"",t.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",t.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",t.mapUv?"#define MAP_UV "+t.mapUv:"",t.alphaMapUv?"#define ALPHAMAP_UV "+t.alphaMapUv:"",t.lightMapUv?"#define LIGHTMAP_UV "+t.lightMapUv:"",t.aoMapUv?"#define AOMAP_UV "+t.aoMapUv:"",t.emissiveMapUv?"#define EMISSIVEMAP_UV "+t.emissiveMapUv:"",t.bumpMapUv?"#define BUMPMAP_UV "+t.bumpMapUv:"",t.normalMapUv?"#define NORMALMAP_UV "+t.normalMapUv:"",t.displacementMapUv?"#define DISPLACEMENTMAP_UV "+t.displacementMapUv:"",t.metalnessMapUv?"#define METALNESSMAP_UV "+t.metalnessMapUv:"",t.roughnessMapUv?"#define ROUGHNESSMAP_UV "+t.roughnessMapUv:"",t.anisotropyMapUv?"#define ANISOTROPYMAP_UV "+t.anisotropyMapUv:"",t.clearcoatMapUv?"#define CLEARCOATMAP_UV "+t.clearcoatMapUv:"",t.clearcoatNormalMapUv?"#define CLEARCOAT_NORMALMAP_UV "+t.clearcoatNormalMapUv:"",t.clearcoatRoughnessMapUv?"#define CLEARCOAT_ROUGHNESSMAP_UV "+t.clearcoatRoughnessMapUv:"",t.iridescenceMapUv?"#define IRIDESCENCEMAP_UV "+t.iridescenceMapUv:"",t.iridescenceThicknessMapUv?"#define IRIDESCENCE_THICKNESSMAP_UV "+t.iridescenceThicknessMapUv:"",t.sheenColorMapUv?"#define SHEEN_COLORMAP_UV "+t.sheenColorMapUv:"",t.sheenRoughnessMapUv?"#define SHEEN_ROUGHNESSMAP_UV "+t.sheenRoughnessMapUv:"",t.specularMapUv?"#define SPECULARMAP_UV "+t.specularMapUv:"",t.specularColorMapUv?"#define SPECULAR_COLORMAP_UV "+t.specularColorMapUv:"",t.specularIntensityMapUv?"#define SPECULAR_INTENSITYMAP_UV "+t.specularIntensityMapUv:"",t.transmissionMapUv?"#define TRANSMISSIONMAP_UV "+t.transmissionMapUv:"",t.thicknessMapUv?"#define THICKNESSMAP_UV "+t.thicknessMapUv:"",t.vertexTangents&&t.flatShading===!1?"#define USE_TANGENT":"",t.vertexColors?"#define USE_COLOR":"",t.vertexAlphas?"#define USE_COLOR_ALPHA":"",t.vertexUv1s?"#define USE_UV1":"",t.vertexUv2s?"#define USE_UV2":"",t.vertexUv3s?"#define USE_UV3":"",t.pointsUvs?"#define USE_POINTS_UV":"",t.flatShading?"#define FLAT_SHADED":"",t.skinning?"#define USE_SKINNING":"",t.morphTargets?"#define USE_MORPHTARGETS":"",t.morphNormals&&t.flatShading===!1?"#define USE_MORPHNORMALS":"",t.morphColors?"#define USE_MORPHCOLORS":"",t.morphTargetsCount>0?"#define MORPHTARGETS_TEXTURE_STRIDE "+t.morphTextureStride:"",t.morphTargetsCount>0?"#define MORPHTARGETS_COUNT "+t.morphTargetsCount:"",t.doubleSided?"#define DOUBLE_SIDED":"",t.flipSided?"#define FLIP_SIDED":"",t.shadowMapEnabled?"#define USE_SHADOWMAP":"",t.shadowMapEnabled?"#define "+c:"",t.sizeAttenuation?"#define USE_SIZEATTENUATION":"",t.numLightProbes>0?"#define USE_LIGHT_PROBES":"",t.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",t.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 modelMatrix;","uniform mat4 modelViewMatrix;","uniform mat4 projectionMatrix;","uniform mat4 viewMatrix;","uniform mat3 normalMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;","#ifdef USE_INSTANCING","	attribute mat4 instanceMatrix;","#endif","#ifdef USE_INSTANCING_COLOR","	attribute vec3 instanceColor;","#endif","#ifdef USE_INSTANCING_MORPH","	uniform sampler2D morphTexture;","#endif","attribute vec3 position;","attribute vec3 normal;","attribute vec2 uv;","#ifdef USE_UV1","	attribute vec2 uv1;","#endif","#ifdef USE_UV2","	attribute vec2 uv2;","#endif","#ifdef USE_UV3","	attribute vec2 uv3;","#endif","#ifdef USE_TANGENT","	attribute vec4 tangent;","#endif","#if defined( USE_COLOR_ALPHA )","	attribute vec4 color;","#elif defined( USE_COLOR )","	attribute vec3 color;","#endif","#ifdef USE_SKINNING","	attribute vec4 skinIndex;","	attribute vec4 skinWeight;","#endif",`
`].filter(Is).join(`
`),d=[Wc(t),"#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,x,t.useFog&&t.fog?"#define USE_FOG":"",t.useFog&&t.fogExp2?"#define FOG_EXP2":"",t.alphaToCoverage?"#define ALPHA_TO_COVERAGE":"",t.map?"#define USE_MAP":"",t.matcap?"#define USE_MATCAP":"",t.envMap?"#define USE_ENVMAP":"",t.envMap?"#define "+l:"",t.envMap?"#define "+h:"",t.envMap?"#define "+u:"",f?"#define CUBEUV_TEXEL_WIDTH "+f.texelWidth:"",f?"#define CUBEUV_TEXEL_HEIGHT "+f.texelHeight:"",f?"#define CUBEUV_MAX_MIP "+f.maxMip+".0":"",t.lightMap?"#define USE_LIGHTMAP":"",t.aoMap?"#define USE_AOMAP":"",t.bumpMap?"#define USE_BUMPMAP":"",t.normalMap?"#define USE_NORMALMAP":"",t.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",t.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",t.emissiveMap?"#define USE_EMISSIVEMAP":"",t.anisotropy?"#define USE_ANISOTROPY":"",t.anisotropyMap?"#define USE_ANISOTROPYMAP":"",t.clearcoat?"#define USE_CLEARCOAT":"",t.clearcoatMap?"#define USE_CLEARCOATMAP":"",t.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",t.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",t.dispersion?"#define USE_DISPERSION":"",t.iridescence?"#define USE_IRIDESCENCE":"",t.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",t.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",t.specularMap?"#define USE_SPECULARMAP":"",t.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",t.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",t.roughnessMap?"#define USE_ROUGHNESSMAP":"",t.metalnessMap?"#define USE_METALNESSMAP":"",t.alphaMap?"#define USE_ALPHAMAP":"",t.alphaTest?"#define USE_ALPHATEST":"",t.alphaHash?"#define USE_ALPHAHASH":"",t.sheen?"#define USE_SHEEN":"",t.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",t.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",t.transmission?"#define USE_TRANSMISSION":"",t.transmissionMap?"#define USE_TRANSMISSIONMAP":"",t.thicknessMap?"#define USE_THICKNESSMAP":"",t.vertexTangents&&t.flatShading===!1?"#define USE_TANGENT":"",t.vertexColors||t.instancingColor||t.batchingColor?"#define USE_COLOR":"",t.vertexAlphas?"#define USE_COLOR_ALPHA":"",t.vertexUv1s?"#define USE_UV1":"",t.vertexUv2s?"#define USE_UV2":"",t.vertexUv3s?"#define USE_UV3":"",t.pointsUvs?"#define USE_POINTS_UV":"",t.gradientMap?"#define USE_GRADIENTMAP":"",t.flatShading?"#define FLAT_SHADED":"",t.doubleSided?"#define DOUBLE_SIDED":"",t.flipSided?"#define FLIP_SIDED":"",t.shadowMapEnabled?"#define USE_SHADOWMAP":"",t.shadowMapEnabled?"#define "+c:"",t.premultipliedAlpha?"#define PREMULTIPLIED_ALPHA":"",t.numLightProbes>0?"#define USE_LIGHT_PROBES":"",t.decodeVideoTexture?"#define DECODE_VIDEO_TEXTURE":"",t.decodeVideoTextureEmissive?"#define DECODE_VIDEO_TEXTURE_EMISSIVE":"",t.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",t.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 viewMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;",t.toneMapping!==En?"#define TONE_MAPPING":"",t.toneMapping!==En?Fe.tonemapping_pars_fragment:"",t.toneMapping!==En?_d("toneMapping",t.toneMapping):"",t.dithering?"#define DITHERING":"",t.opaque?"#define OPAQUE":"",Fe.colorspace_pars_fragment,gd("linearToOutputTexel",t.outputColorSpace),vd(),t.useDepthPacking?"#define DEPTH_PACKING "+t.depthPacking:"",`
`].filter(Is).join(`
`)),a=Wo(a),a=kc(a,t),a=Gc(a,t),o=Wo(o),o=kc(o,t),o=Gc(o,t),a=Hc(a),o=Hc(o),t.isRawShaderMaterial!==!0&&(w=`#version 300 es
`,m=[p,"#define attribute in","#define varying out","#define texture2D texture"].join(`
`)+`
`+m,d=["#define varying in",t.glslVersion===Co?"":"layout(location = 0) out highp vec4 pc_fragColor;",t.glslVersion===Co?"":"#define gl_FragColor pc_fragColor","#define gl_FragDepthEXT gl_FragDepth","#define texture2D texture","#define textureCube texture","#define texture2DProj textureProj","#define texture2DLodEXT textureLod","#define texture2DProjLodEXT textureProjLod","#define textureCubeLodEXT textureLod","#define texture2DGradEXT textureGrad","#define texture2DProjGradEXT textureProjGrad","#define textureCubeGradEXT textureGrad"].join(`
`)+`
`+d);let T=w+m+a,A=w+d+o,R=Bc(s,s.VERTEX_SHADER,T),S=Bc(s,s.FRAGMENT_SHADER,A);s.attachShader(_,R),s.attachShader(_,S),t.index0AttributeName!==void 0?s.bindAttribLocation(_,0,t.index0AttributeName):t.morphTargets===!0&&s.bindAttribLocation(_,0,"position"),s.linkProgram(_);function I(P){if(i.debug.checkShaderErrors){let z=s.getProgramInfoLog(_)||"",k=s.getShaderInfoLog(R)||"",H=s.getShaderInfoLog(S)||"",Z=z.trim(),q=k.trim(),ne=H.trim(),G=!0,te=!0;if(s.getProgramParameter(_,s.LINK_STATUS)===!1)if(G=!1,typeof i.debug.onShaderError=="function")i.debug.onShaderError(s,_,R,S);else{let re=Vc(s,R,"vertex"),Me=Vc(s,S,"fragment");Be("THREE.WebGLProgram: Shader Error "+s.getError()+" - VALIDATE_STATUS "+s.getProgramParameter(_,s.VALIDATE_STATUS)+`

Material Name: `+P.name+`
Material Type: `+P.type+`

Program Info Log: `+Z+`
`+re+`
`+Me)}else Z!==""?Ie("WebGLProgram: Program Info Log:",Z):(q===""||ne==="")&&(te=!1);te&&(P.diagnostics={runnable:G,programLog:Z,vertexShader:{log:q,prefix:m},fragmentShader:{log:ne,prefix:d}})}s.deleteShader(R),s.deleteShader(S),B=new Qi(s,_),b=Md(s,_)}let B;this.getUniforms=function(){return B===void 0&&I(this),B};let b;this.getAttributes=function(){return b===void 0&&I(this),b};let y=t.rendererExtensionParallelShaderCompile===!1;return this.isReady=function(){return y===!1&&(y=s.getProgramParameter(_,fd)),y},this.destroy=function(){n.releaseStatesOfProgram(this),s.deleteProgram(_),this.program=void 0},this.type=t.shaderType,this.name=t.shaderName,this.id=pd++,this.cacheKey=e,this.usedTimes=1,this.program=_,this.vertexShader=R,this.fragmentShader=S,this}var Ud=0,Xo=class{constructor(){this.shaderCache=new Map,this.materialCache=new Map}update(e){let t=e.vertexShader,n=e.fragmentShader,s=this._getShaderStage(t),r=this._getShaderStage(n),a=this._getShaderCacheForMaterial(e);return a.has(s)===!1&&(a.add(s),s.usedTimes++),a.has(r)===!1&&(a.add(r),r.usedTimes++),this}remove(e){let t=this.materialCache.get(e);for(let n of t)n.usedTimes--,n.usedTimes===0&&this.shaderCache.delete(n.code);return this.materialCache.delete(e),this}getVertexShaderID(e){return this._getShaderStage(e.vertexShader).id}getFragmentShaderID(e){return this._getShaderStage(e.fragmentShader).id}dispose(){this.shaderCache.clear(),this.materialCache.clear()}_getShaderCacheForMaterial(e){let t=this.materialCache,n=t.get(e);return n===void 0&&(n=new Set,t.set(e,n)),n}_getShaderStage(e){let t=this.shaderCache,n=t.get(e);return n===void 0&&(n=new qo(e),t.set(e,n)),n}},qo=class{constructor(e){this.id=Ud++,this.code=e,this.usedTimes=0}};function Nd(i,e,t,n,s,r,a){let o=new ds,c=new Xo,l=new Set,h=[],u=s.logarithmicDepthBuffer,f=s.vertexTextures,p=s.precision,x={MeshDepthMaterial:"depth",MeshDistanceMaterial:"distanceRGBA",MeshNormalMaterial:"normal",MeshBasicMaterial:"basic",MeshLambertMaterial:"lambert",MeshPhongMaterial:"phong",MeshToonMaterial:"toon",MeshStandardMaterial:"physical",MeshPhysicalMaterial:"physical",MeshMatcapMaterial:"matcap",LineBasicMaterial:"basic",LineDashedMaterial:"dashed",PointsMaterial:"points",ShadowMaterial:"shadow",SpriteMaterial:"sprite"};function _(b){return l.add(b),b===0?"uv":`uv${b}`}function m(b,y,P,z,k){let H=z.fog,Z=k.geometry,q=b.isMeshStandardMaterial?z.environment:null,ne=(b.isMeshStandardMaterial?t:e).get(b.envMap||q),G=ne&&ne.mapping===Ss?ne.image.height:null,te=x[b.type];b.precision!==null&&(p=s.getMaxPrecision(b.precision),p!==b.precision&&Ie("WebGLProgram.getParameters:",b.precision,"not supported, using",p,"instead."));let re=Z.morphAttributes.position||Z.morphAttributes.normal||Z.morphAttributes.color,Me=re!==void 0?re.length:0,We=0;Z.morphAttributes.position!==void 0&&(We=1),Z.morphAttributes.normal!==void 0&&(We=2),Z.morphAttributes.color!==void 0&&(We=3);let $e,et,tt,X;if(te){let Ke=mn[te];$e=Ke.vertexShader,et=Ke.fragmentShader}else $e=b.vertexShader,et=b.fragmentShader,c.update(b),tt=c.getVertexShaderID(b),X=c.getFragmentShaderID(b);let $=i.getRenderTarget(),fe=i.state.buffers.depth.getReversed(),De=k.isInstancedMesh===!0,ve=k.isBatchedMesh===!0,ze=!!b.map,vt=!!b.matcap,Oe=!!ne,at=!!b.aoMap,E=!!b.lightMap,Ve=!!b.bumpMap,ke=!!b.normalMap,nt=!!b.displacementMap,xe=!!b.emissiveMap,ot=!!b.metalnessMap,be=!!b.roughnessMap,Le=b.anisotropy>0,M=b.clearcoat>0,g=b.dispersion>0,U=b.iridescence>0,W=b.sheen>0,J=b.transmission>0,V=Le&&!!b.anisotropyMap,_e=M&&!!b.clearcoatMap,oe=M&&!!b.clearcoatNormalMap,Se=M&&!!b.clearcoatRoughnessMap,ge=U&&!!b.iridescenceMap,K=U&&!!b.iridescenceThicknessMap,ee=W&&!!b.sheenColorMap,Ee=W&&!!b.sheenRoughnessMap,we=!!b.specularMap,he=!!b.specularColorMap,Re=!!b.specularIntensityMap,C=J&&!!b.transmissionMap,ce=J&&!!b.thicknessMap,ie=!!b.gradientMap,se=!!b.alphaMap,Q=b.alphaTest>0,Y=!!b.alphaHash,pe=!!b.extensions,Pe=En;b.toneMapped&&($===null||$.isXRRenderTarget===!0)&&(Pe=i.toneMapping);let st={shaderID:te,shaderType:b.type,shaderName:b.name,vertexShader:$e,fragmentShader:et,defines:b.defines,customVertexShaderID:tt,customFragmentShaderID:X,isRawShaderMaterial:b.isRawShaderMaterial===!0,glslVersion:b.glslVersion,precision:p,batching:ve,batchingColor:ve&&k._colorsTexture!==null,instancing:De,instancingColor:De&&k.instanceColor!==null,instancingMorph:De&&k.morphTexture!==null,supportsVertexTextures:f,outputColorSpace:$===null?i.outputColorSpace:$.isXRRenderTarget===!0?$.texture.colorSpace:ri,alphaToCoverage:!!b.alphaToCoverage,map:ze,matcap:vt,envMap:Oe,envMapMode:Oe&&ne.mapping,envMapCubeUVHeight:G,aoMap:at,lightMap:E,bumpMap:Ve,normalMap:ke,displacementMap:f&&nt,emissiveMap:xe,normalMapObjectSpace:ke&&b.normalMapType===fc,normalMapTangentSpace:ke&&b.normalMapType===dc,metalnessMap:ot,roughnessMap:be,anisotropy:Le,anisotropyMap:V,clearcoat:M,clearcoatMap:_e,clearcoatNormalMap:oe,clearcoatRoughnessMap:Se,dispersion:g,iridescence:U,iridescenceMap:ge,iridescenceThicknessMap:K,sheen:W,sheenColorMap:ee,sheenRoughnessMap:Ee,specularMap:we,specularColorMap:he,specularIntensityMap:Re,transmission:J,transmissionMap:C,thicknessMap:ce,gradientMap:ie,opaque:b.transparent===!1&&b.blending===ii&&b.alphaToCoverage===!1,alphaMap:se,alphaTest:Q,alphaHash:Y,combine:b.combine,mapUv:ze&&_(b.map.channel),aoMapUv:at&&_(b.aoMap.channel),lightMapUv:E&&_(b.lightMap.channel),bumpMapUv:Ve&&_(b.bumpMap.channel),normalMapUv:ke&&_(b.normalMap.channel),displacementMapUv:nt&&_(b.displacementMap.channel),emissiveMapUv:xe&&_(b.emissiveMap.channel),metalnessMapUv:ot&&_(b.metalnessMap.channel),roughnessMapUv:be&&_(b.roughnessMap.channel),anisotropyMapUv:V&&_(b.anisotropyMap.channel),clearcoatMapUv:_e&&_(b.clearcoatMap.channel),clearcoatNormalMapUv:oe&&_(b.clearcoatNormalMap.channel),clearcoatRoughnessMapUv:Se&&_(b.clearcoatRoughnessMap.channel),iridescenceMapUv:ge&&_(b.iridescenceMap.channel),iridescenceThicknessMapUv:K&&_(b.iridescenceThicknessMap.channel),sheenColorMapUv:ee&&_(b.sheenColorMap.channel),sheenRoughnessMapUv:Ee&&_(b.sheenRoughnessMap.channel),specularMapUv:we&&_(b.specularMap.channel),specularColorMapUv:he&&_(b.specularColorMap.channel),specularIntensityMapUv:Re&&_(b.specularIntensityMap.channel),transmissionMapUv:C&&_(b.transmissionMap.channel),thicknessMapUv:ce&&_(b.thicknessMap.channel),alphaMapUv:se&&_(b.alphaMap.channel),vertexTangents:!!Z.attributes.tangent&&(ke||Le),vertexColors:b.vertexColors,vertexAlphas:b.vertexColors===!0&&!!Z.attributes.color&&Z.attributes.color.itemSize===4,pointsUvs:k.isPoints===!0&&!!Z.attributes.uv&&(ze||se),fog:!!H,useFog:b.fog===!0,fogExp2:!!H&&H.isFogExp2,flatShading:b.flatShading===!0&&b.wireframe===!1,sizeAttenuation:b.sizeAttenuation===!0,logarithmicDepthBuffer:u,reversedDepthBuffer:fe,skinning:k.isSkinnedMesh===!0,morphTargets:Z.morphAttributes.position!==void 0,morphNormals:Z.morphAttributes.normal!==void 0,morphColors:Z.morphAttributes.color!==void 0,morphTargetsCount:Me,morphTextureStride:We,numDirLights:y.directional.length,numPointLights:y.point.length,numSpotLights:y.spot.length,numSpotLightMaps:y.spotLightMap.length,numRectAreaLights:y.rectArea.length,numHemiLights:y.hemi.length,numDirLightShadows:y.directionalShadowMap.length,numPointLightShadows:y.pointShadowMap.length,numSpotLightShadows:y.spotShadowMap.length,numSpotLightShadowsWithMaps:y.numSpotLightShadowsWithMaps,numLightProbes:y.numLightProbes,numClippingPlanes:a.numPlanes,numClipIntersection:a.numIntersection,dithering:b.dithering,shadowMapEnabled:i.shadowMap.enabled&&P.length>0,shadowMapType:i.shadowMap.type,toneMapping:Pe,decodeVideoTexture:ze&&b.map.isVideoTexture===!0&&Xe.getTransfer(b.map.colorSpace)===Je,decodeVideoTextureEmissive:xe&&b.emissiveMap.isVideoTexture===!0&&Xe.getTransfer(b.emissiveMap.colorSpace)===Je,premultipliedAlpha:b.premultipliedAlpha,doubleSided:b.side===St,flipSided:b.side===Lt,useDepthPacking:b.depthPacking>=0,depthPacking:b.depthPacking||0,index0AttributeName:b.index0AttributeName,extensionClipCullDistance:pe&&b.extensions.clipCullDistance===!0&&n.has("WEBGL_clip_cull_distance"),extensionMultiDraw:(pe&&b.extensions.multiDraw===!0||ve)&&n.has("WEBGL_multi_draw"),rendererExtensionParallelShaderCompile:n.has("KHR_parallel_shader_compile"),customProgramCacheKey:b.customProgramCacheKey()};return st.vertexUv1s=l.has(1),st.vertexUv2s=l.has(2),st.vertexUv3s=l.has(3),l.clear(),st}function d(b){let y=[];if(b.shaderID?y.push(b.shaderID):(y.push(b.customVertexShaderID),y.push(b.customFragmentShaderID)),b.defines!==void 0)for(let P in b.defines)y.push(P),y.push(b.defines[P]);return b.isRawShaderMaterial===!1&&(w(y,b),T(y,b),y.push(i.outputColorSpace)),y.push(b.customProgramCacheKey),y.join()}function w(b,y){b.push(y.precision),b.push(y.outputColorSpace),b.push(y.envMapMode),b.push(y.envMapCubeUVHeight),b.push(y.mapUv),b.push(y.alphaMapUv),b.push(y.lightMapUv),b.push(y.aoMapUv),b.push(y.bumpMapUv),b.push(y.normalMapUv),b.push(y.displacementMapUv),b.push(y.emissiveMapUv),b.push(y.metalnessMapUv),b.push(y.roughnessMapUv),b.push(y.anisotropyMapUv),b.push(y.clearcoatMapUv),b.push(y.clearcoatNormalMapUv),b.push(y.clearcoatRoughnessMapUv),b.push(y.iridescenceMapUv),b.push(y.iridescenceThicknessMapUv),b.push(y.sheenColorMapUv),b.push(y.sheenRoughnessMapUv),b.push(y.specularMapUv),b.push(y.specularColorMapUv),b.push(y.specularIntensityMapUv),b.push(y.transmissionMapUv),b.push(y.thicknessMapUv),b.push(y.combine),b.push(y.fogExp2),b.push(y.sizeAttenuation),b.push(y.morphTargetsCount),b.push(y.morphAttributeCount),b.push(y.numDirLights),b.push(y.numPointLights),b.push(y.numSpotLights),b.push(y.numSpotLightMaps),b.push(y.numHemiLights),b.push(y.numRectAreaLights),b.push(y.numDirLightShadows),b.push(y.numPointLightShadows),b.push(y.numSpotLightShadows),b.push(y.numSpotLightShadowsWithMaps),b.push(y.numLightProbes),b.push(y.shadowMapType),b.push(y.toneMapping),b.push(y.numClippingPlanes),b.push(y.numClipIntersection),b.push(y.depthPacking)}function T(b,y){o.disableAll(),y.supportsVertexTextures&&o.enable(0),y.instancing&&o.enable(1),y.instancingColor&&o.enable(2),y.instancingMorph&&o.enable(3),y.matcap&&o.enable(4),y.envMap&&o.enable(5),y.normalMapObjectSpace&&o.enable(6),y.normalMapTangentSpace&&o.enable(7),y.clearcoat&&o.enable(8),y.iridescence&&o.enable(9),y.alphaTest&&o.enable(10),y.vertexColors&&o.enable(11),y.vertexAlphas&&o.enable(12),y.vertexUv1s&&o.enable(13),y.vertexUv2s&&o.enable(14),y.vertexUv3s&&o.enable(15),y.vertexTangents&&o.enable(16),y.anisotropy&&o.enable(17),y.alphaHash&&o.enable(18),y.batching&&o.enable(19),y.dispersion&&o.enable(20),y.batchingColor&&o.enable(21),y.gradientMap&&o.enable(22),b.push(o.mask),o.disableAll(),y.fog&&o.enable(0),y.useFog&&o.enable(1),y.flatShading&&o.enable(2),y.logarithmicDepthBuffer&&o.enable(3),y.reversedDepthBuffer&&o.enable(4),y.skinning&&o.enable(5),y.morphTargets&&o.enable(6),y.morphNormals&&o.enable(7),y.morphColors&&o.enable(8),y.premultipliedAlpha&&o.enable(9),y.shadowMapEnabled&&o.enable(10),y.doubleSided&&o.enable(11),y.flipSided&&o.enable(12),y.useDepthPacking&&o.enable(13),y.dithering&&o.enable(14),y.transmission&&o.enable(15),y.sheen&&o.enable(16),y.opaque&&o.enable(17),y.pointsUvs&&o.enable(18),y.decodeVideoTexture&&o.enable(19),y.decodeVideoTextureEmissive&&o.enable(20),y.alphaToCoverage&&o.enable(21),b.push(o.mask)}function A(b){let y=x[b.type],P;if(y){let z=mn[y];P=Tc.clone(z.uniforms)}else P=b.uniforms;return P}function R(b,y){let P;for(let z=0,k=h.length;z<k;z++){let H=h[z];if(H.cacheKey===y){P=H,++P.usedTimes;break}}return P===void 0&&(P=new Dd(i,y,b,r),h.push(P)),P}function S(b){if(--b.usedTimes===0){let y=h.indexOf(b);h[y]=h[h.length-1],h.pop(),b.destroy()}}function I(b){c.remove(b)}function B(){c.dispose()}return{getParameters:m,getProgramCacheKey:d,getUniforms:A,acquireProgram:R,releaseProgram:S,releaseShaderCache:I,programs:h,dispose:B}}function Fd(){let i=new WeakMap;function e(a){return i.has(a)}function t(a){let o=i.get(a);return o===void 0&&(o={},i.set(a,o)),o}function n(a){i.delete(a)}function s(a,o,c){i.get(a)[o]=c}function r(){i=new WeakMap}return{has:e,get:t,remove:n,update:s,dispose:r}}function Od(i,e){return i.groupOrder!==e.groupOrder?i.groupOrder-e.groupOrder:i.renderOrder!==e.renderOrder?i.renderOrder-e.renderOrder:i.material.id!==e.material.id?i.material.id-e.material.id:i.z!==e.z?i.z-e.z:i.id-e.id}function Xc(i,e){return i.groupOrder!==e.groupOrder?i.groupOrder-e.groupOrder:i.renderOrder!==e.renderOrder?i.renderOrder-e.renderOrder:i.z!==e.z?e.z-i.z:i.id-e.id}function qc(){let i=[],e=0,t=[],n=[],s=[];function r(){e=0,t.length=0,n.length=0,s.length=0}function a(u,f,p,x,_,m){let d=i[e];return d===void 0?(d={id:u.id,object:u,geometry:f,material:p,groupOrder:x,renderOrder:u.renderOrder,z:_,group:m},i[e]=d):(d.id=u.id,d.object=u,d.geometry=f,d.material=p,d.groupOrder=x,d.renderOrder=u.renderOrder,d.z=_,d.group=m),e++,d}function o(u,f,p,x,_,m){let d=a(u,f,p,x,_,m);p.transmission>0?n.push(d):p.transparent===!0?s.push(d):t.push(d)}function c(u,f,p,x,_,m){let d=a(u,f,p,x,_,m);p.transmission>0?n.unshift(d):p.transparent===!0?s.unshift(d):t.unshift(d)}function l(u,f){t.length>1&&t.sort(u||Od),n.length>1&&n.sort(f||Xc),s.length>1&&s.sort(f||Xc)}function h(){for(let u=e,f=i.length;u<f;u++){let p=i[u];if(p.id===null)break;p.id=null,p.object=null,p.geometry=null,p.material=null,p.group=null}}return{opaque:t,transmissive:n,transparent:s,init:r,push:o,unshift:c,finish:h,sort:l}}function Bd(){let i=new WeakMap;function e(n,s){let r=i.get(n),a;return r===void 0?(a=new qc,i.set(n,[a])):s>=r.length?(a=new qc,r.push(a)):a=r[s],a}function t(){i=new WeakMap}return{get:e,dispose:t}}function zd(){let i={};return{get:function(e){if(i[e.id]!==void 0)return i[e.id];let t;switch(e.type){case"DirectionalLight":t={direction:new F,color:new Ze};break;case"SpotLight":t={position:new F,direction:new F,color:new Ze,distance:0,coneCos:0,penumbraCos:0,decay:0};break;case"PointLight":t={position:new F,color:new Ze,distance:0,decay:0};break;case"HemisphereLight":t={direction:new F,skyColor:new Ze,groundColor:new Ze};break;case"RectAreaLight":t={color:new Ze,position:new F,halfWidth:new F,halfHeight:new F};break}return i[e.id]=t,t}}}function Vd(){let i={};return{get:function(e){if(i[e.id]!==void 0)return i[e.id];let t;switch(e.type){case"DirectionalLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Ye};break;case"SpotLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Ye};break;case"PointLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Ye,shadowCameraNear:1,shadowCameraFar:1e3};break}return i[e.id]=t,t}}}var kd=0;function Gd(i,e){return(e.castShadow?2:0)-(i.castShadow?2:0)+(e.map?1:0)-(i.map?1:0)}function Hd(i){let e=new zd,t=Vd(),n={version:0,hash:{directionalLength:-1,pointLength:-1,spotLength:-1,rectAreaLength:-1,hemiLength:-1,numDirectionalShadows:-1,numPointShadows:-1,numSpotShadows:-1,numSpotMaps:-1,numLightProbes:-1},ambient:[0,0,0],probe:[],directional:[],directionalShadow:[],directionalShadowMap:[],directionalShadowMatrix:[],spot:[],spotLightMap:[],spotShadow:[],spotShadowMap:[],spotLightMatrix:[],rectArea:[],rectAreaLTC1:null,rectAreaLTC2:null,point:[],pointShadow:[],pointShadowMap:[],pointShadowMatrix:[],hemi:[],numSpotLightShadowsWithMaps:0,numLightProbes:0};for(let l=0;l<9;l++)n.probe.push(new F);let s=new F,r=new ht,a=new ht;function o(l){let h=0,u=0,f=0;for(let b=0;b<9;b++)n.probe[b].set(0,0,0);let p=0,x=0,_=0,m=0,d=0,w=0,T=0,A=0,R=0,S=0,I=0;l.sort(Gd);for(let b=0,y=l.length;b<y;b++){let P=l[b],z=P.color,k=P.intensity,H=P.distance,Z=P.shadow&&P.shadow.map?P.shadow.map.texture:null;if(P.isAmbientLight)h+=z.r*k,u+=z.g*k,f+=z.b*k;else if(P.isLightProbe){for(let q=0;q<9;q++)n.probe[q].addScaledVector(P.sh.coefficients[q],k);I++}else if(P.isDirectionalLight){let q=e.get(P);if(q.color.copy(P.color).multiplyScalar(P.intensity),P.castShadow){let ne=P.shadow,G=t.get(P);G.shadowIntensity=ne.intensity,G.shadowBias=ne.bias,G.shadowNormalBias=ne.normalBias,G.shadowRadius=ne.radius,G.shadowMapSize=ne.mapSize,n.directionalShadow[p]=G,n.directionalShadowMap[p]=Z,n.directionalShadowMatrix[p]=P.shadow.matrix,w++}n.directional[p]=q,p++}else if(P.isSpotLight){let q=e.get(P);q.position.setFromMatrixPosition(P.matrixWorld),q.color.copy(z).multiplyScalar(k),q.distance=H,q.coneCos=Math.cos(P.angle),q.penumbraCos=Math.cos(P.angle*(1-P.penumbra)),q.decay=P.decay,n.spot[_]=q;let ne=P.shadow;if(P.map&&(n.spotLightMap[R]=P.map,R++,ne.updateMatrices(P),P.castShadow&&S++),n.spotLightMatrix[_]=ne.matrix,P.castShadow){let G=t.get(P);G.shadowIntensity=ne.intensity,G.shadowBias=ne.bias,G.shadowNormalBias=ne.normalBias,G.shadowRadius=ne.radius,G.shadowMapSize=ne.mapSize,n.spotShadow[_]=G,n.spotShadowMap[_]=Z,A++}_++}else if(P.isRectAreaLight){let q=e.get(P);q.color.copy(z).multiplyScalar(k),q.halfWidth.set(P.width*.5,0,0),q.halfHeight.set(0,P.height*.5,0),n.rectArea[m]=q,m++}else if(P.isPointLight){let q=e.get(P);if(q.color.copy(P.color).multiplyScalar(P.intensity),q.distance=P.distance,q.decay=P.decay,P.castShadow){let ne=P.shadow,G=t.get(P);G.shadowIntensity=ne.intensity,G.shadowBias=ne.bias,G.shadowNormalBias=ne.normalBias,G.shadowRadius=ne.radius,G.shadowMapSize=ne.mapSize,G.shadowCameraNear=ne.camera.near,G.shadowCameraFar=ne.camera.far,n.pointShadow[x]=G,n.pointShadowMap[x]=Z,n.pointShadowMatrix[x]=P.shadow.matrix,T++}n.point[x]=q,x++}else if(P.isHemisphereLight){let q=e.get(P);q.skyColor.copy(P.color).multiplyScalar(k),q.groundColor.copy(P.groundColor).multiplyScalar(k),n.hemi[d]=q,d++}}m>0&&(i.has("OES_texture_float_linear")===!0?(n.rectAreaLTC1=ae.LTC_FLOAT_1,n.rectAreaLTC2=ae.LTC_FLOAT_2):(n.rectAreaLTC1=ae.LTC_HALF_1,n.rectAreaLTC2=ae.LTC_HALF_2)),n.ambient[0]=h,n.ambient[1]=u,n.ambient[2]=f;let B=n.hash;(B.directionalLength!==p||B.pointLength!==x||B.spotLength!==_||B.rectAreaLength!==m||B.hemiLength!==d||B.numDirectionalShadows!==w||B.numPointShadows!==T||B.numSpotShadows!==A||B.numSpotMaps!==R||B.numLightProbes!==I)&&(n.directional.length=p,n.spot.length=_,n.rectArea.length=m,n.point.length=x,n.hemi.length=d,n.directionalShadow.length=w,n.directionalShadowMap.length=w,n.pointShadow.length=T,n.pointShadowMap.length=T,n.spotShadow.length=A,n.spotShadowMap.length=A,n.directionalShadowMatrix.length=w,n.pointShadowMatrix.length=T,n.spotLightMatrix.length=A+R-S,n.spotLightMap.length=R,n.numSpotLightShadowsWithMaps=S,n.numLightProbes=I,B.directionalLength=p,B.pointLength=x,B.spotLength=_,B.rectAreaLength=m,B.hemiLength=d,B.numDirectionalShadows=w,B.numPointShadows=T,B.numSpotShadows=A,B.numSpotMaps=R,B.numLightProbes=I,n.version=kd++)}function c(l,h){let u=0,f=0,p=0,x=0,_=0,m=h.matrixWorldInverse;for(let d=0,w=l.length;d<w;d++){let T=l[d];if(T.isDirectionalLight){let A=n.directional[u];A.direction.setFromMatrixPosition(T.matrixWorld),s.setFromMatrixPosition(T.target.matrixWorld),A.direction.sub(s),A.direction.transformDirection(m),u++}else if(T.isSpotLight){let A=n.spot[p];A.position.setFromMatrixPosition(T.matrixWorld),A.position.applyMatrix4(m),A.direction.setFromMatrixPosition(T.matrixWorld),s.setFromMatrixPosition(T.target.matrixWorld),A.direction.sub(s),A.direction.transformDirection(m),p++}else if(T.isRectAreaLight){let A=n.rectArea[x];A.position.setFromMatrixPosition(T.matrixWorld),A.position.applyMatrix4(m),a.identity(),r.copy(T.matrixWorld),r.premultiply(m),a.extractRotation(r),A.halfWidth.set(T.width*.5,0,0),A.halfHeight.set(0,T.height*.5,0),A.halfWidth.applyMatrix4(a),A.halfHeight.applyMatrix4(a),x++}else if(T.isPointLight){let A=n.point[f];A.position.setFromMatrixPosition(T.matrixWorld),A.position.applyMatrix4(m),f++}else if(T.isHemisphereLight){let A=n.hemi[_];A.direction.setFromMatrixPosition(T.matrixWorld),A.direction.transformDirection(m),_++}}}return{setup:o,setupView:c,state:n}}function Yc(i){let e=new Hd(i),t=[],n=[];function s(h){l.camera=h,t.length=0,n.length=0}function r(h){t.push(h)}function a(h){n.push(h)}function o(){e.setup(t)}function c(h){e.setupView(t,h)}let l={lightsArray:t,shadowsArray:n,camera:null,lights:e,transmissionRenderTarget:{}};return{init:s,state:l,setupLights:o,setupLightsView:c,pushLight:r,pushShadow:a}}function Wd(i){let e=new WeakMap;function t(s,r=0){let a=e.get(s),o;return a===void 0?(o=new Yc(i),e.set(s,[o])):r>=a.length?(o=new Yc(i),a.push(o)):o=a[r],o}function n(){e=new WeakMap}return{get:t,dispose:n}}var Xd=`void main() {
	gl_Position = vec4( position, 1.0 );
}`,qd=`uniform sampler2D shadow_pass;
uniform vec2 resolution;
uniform float radius;
#include <packing>
void main() {
	const float samples = float( VSM_SAMPLES );
	float mean = 0.0;
	float squared_mean = 0.0;
	float uvStride = samples <= 1.0 ? 0.0 : 2.0 / ( samples - 1.0 );
	float uvStart = samples <= 1.0 ? 0.0 : - 1.0;
	for ( float i = 0.0; i < samples; i ++ ) {
		float uvOffset = uvStart + i * uvStride;
		#ifdef HORIZONTAL_PASS
			vec2 distribution = unpackRGBATo2Half( texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( uvOffset, 0.0 ) * radius ) / resolution ) );
			mean += distribution.x;
			squared_mean += distribution.y * distribution.y + distribution.x * distribution.x;
		#else
			float depth = unpackRGBAToDepth( texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( 0.0, uvOffset ) * radius ) / resolution ) );
			mean += depth;
			squared_mean += depth * depth;
		#endif
	}
	mean = mean / samples;
	squared_mean = squared_mean / samples;
	float std_dev = sqrt( squared_mean - mean * mean );
	gl_FragColor = pack2HalfToRGBA( vec2( mean, std_dev ) );
}`;function Yd(i,e,t){let n=new _s,s=new Ye,r=new Ye,a=new it,o=new gr({depthPacking:uc}),c=new _r,l={},h=t.maxTextureSize,u={[Sn]:Lt,[Lt]:Sn,[St]:St},f=new _t({defines:{VSM_SAMPLES:8},uniforms:{shadow_pass:{value:null},resolution:{value:new Ye},radius:{value:4}},vertexShader:Xd,fragmentShader:qd}),p=f.clone();p.defines.HORIZONTAL_PASS=1;let x=new Gt;x.setAttribute("position",new ft(new Float32Array([-1,-1,.5,3,-1,.5,-1,3,.5]),3));let _=new yt(x,f),m=this;this.enabled=!1,this.autoUpdate=!0,this.needsUpdate=!1,this.type=po;let d=this.type;this.render=function(S,I,B){if(m.enabled===!1||m.autoUpdate===!1&&m.needsUpdate===!1||S.length===0)return;let b=i.getRenderTarget(),y=i.getActiveCubeFace(),P=i.getActiveMipmapLevel(),z=i.state;z.setBlending(un),z.buffers.depth.getReversed()===!0?z.buffers.color.setClear(0,0,0,0):z.buffers.color.setClear(1,1,1,1),z.buffers.depth.setTest(!0),z.setScissorTest(!1);let k=d!==hn&&this.type===hn,H=d===hn&&this.type!==hn;for(let Z=0,q=S.length;Z<q;Z++){let ne=S[Z],G=ne.shadow;if(G===void 0){Ie("WebGLShadowMap:",ne,"has no shadow.");continue}if(G.autoUpdate===!1&&G.needsUpdate===!1)continue;s.copy(G.mapSize);let te=G.getFrameExtents();if(s.multiply(te),r.copy(G.mapSize),(s.x>h||s.y>h)&&(s.x>h&&(r.x=Math.floor(h/te.x),s.x=r.x*te.x,G.mapSize.x=r.x),s.y>h&&(r.y=Math.floor(h/te.y),s.y=r.y*te.y,G.mapSize.y=r.y)),G.map===null||k===!0||H===!0){let Me=this.type!==hn?{minFilter:Ft,magFilter:Ft}:{};G.map!==null&&G.map.dispose(),G.map=new on(s.x,s.y,Me),G.map.texture.name=ne.name+".shadowMap",G.camera.updateProjectionMatrix()}i.setRenderTarget(G.map),i.clear();let re=G.getViewportCount();for(let Me=0;Me<re;Me++){let We=G.getViewport(Me);a.set(r.x*We.x,r.y*We.y,r.x*We.z,r.y*We.w),z.viewport(a),G.updateMatrices(ne,Me),n=G.getFrustum(),A(I,B,G.camera,ne,this.type)}G.isPointLightShadow!==!0&&this.type===hn&&w(G,B),G.needsUpdate=!1}d=this.type,m.needsUpdate=!1,i.setRenderTarget(b,y,P)};function w(S,I){let B=e.update(_);f.defines.VSM_SAMPLES!==S.blurSamples&&(f.defines.VSM_SAMPLES=S.blurSamples,p.defines.VSM_SAMPLES=S.blurSamples,f.needsUpdate=!0,p.needsUpdate=!0),S.mapPass===null&&(S.mapPass=new on(s.x,s.y)),f.uniforms.shadow_pass.value=S.map.texture,f.uniforms.resolution.value=S.mapSize,f.uniforms.radius.value=S.radius,i.setRenderTarget(S.mapPass),i.clear(),i.renderBufferDirect(I,null,B,f,_,null),p.uniforms.shadow_pass.value=S.mapPass.texture,p.uniforms.resolution.value=S.mapSize,p.uniforms.radius.value=S.radius,i.setRenderTarget(S.map),i.clear(),i.renderBufferDirect(I,null,B,p,_,null)}function T(S,I,B,b){let y=null,P=B.isPointLight===!0?S.customDistanceMaterial:S.customDepthMaterial;if(P!==void 0)y=P;else if(y=B.isPointLight===!0?c:o,i.localClippingEnabled&&I.clipShadows===!0&&Array.isArray(I.clippingPlanes)&&I.clippingPlanes.length!==0||I.displacementMap&&I.displacementScale!==0||I.alphaMap&&I.alphaTest>0||I.map&&I.alphaTest>0||I.alphaToCoverage===!0){let z=y.uuid,k=I.uuid,H=l[z];H===void 0&&(H={},l[z]=H);let Z=H[k];Z===void 0&&(Z=y.clone(),H[k]=Z,I.addEventListener("dispose",R)),y=Z}if(y.visible=I.visible,y.wireframe=I.wireframe,b===hn?y.side=I.shadowSide!==null?I.shadowSide:I.side:y.side=I.shadowSide!==null?I.shadowSide:u[I.side],y.alphaMap=I.alphaMap,y.alphaTest=I.alphaToCoverage===!0?.5:I.alphaTest,y.map=I.map,y.clipShadows=I.clipShadows,y.clippingPlanes=I.clippingPlanes,y.clipIntersection=I.clipIntersection,y.displacementMap=I.displacementMap,y.displacementScale=I.displacementScale,y.displacementBias=I.displacementBias,y.wireframeLinewidth=I.wireframeLinewidth,y.linewidth=I.linewidth,B.isPointLight===!0&&y.isMeshDistanceMaterial===!0){let z=i.properties.get(y);z.light=B}return y}function A(S,I,B,b,y){if(S.visible===!1)return;if(S.layers.test(I.layers)&&(S.isMesh||S.isLine||S.isPoints)&&(S.castShadow||S.receiveShadow&&y===hn)&&(!S.frustumCulled||n.intersectsObject(S))){S.modelViewMatrix.multiplyMatrices(B.matrixWorldInverse,S.matrixWorld);let k=e.update(S),H=S.material;if(Array.isArray(H)){let Z=k.groups;for(let q=0,ne=Z.length;q<ne;q++){let G=Z[q],te=H[G.materialIndex];if(te&&te.visible){let re=T(S,te,b,y);S.onBeforeShadow(i,S,I,B,k,re,G),i.renderBufferDirect(B,null,k,re,S,G),S.onAfterShadow(i,S,I,B,k,re,G)}}}else if(H.visible){let Z=T(S,H,b,y);S.onBeforeShadow(i,S,I,B,k,Z,null),i.renderBufferDirect(B,null,k,Z,S,null),S.onAfterShadow(i,S,I,B,k,Z,null)}}let z=S.children;for(let k=0,H=z.length;k<H;k++)A(z[k],I,B,b,y)}function R(S){S.target.removeEventListener("dispose",R);for(let B in l){let b=l[B],y=S.target.uuid;y in b&&(b[y].dispose(),delete b[y])}}}var Zd={[Rr]:Ir,[Pr]:Ur,[Lr]:Nr,[si]:Dr,[Ir]:Rr,[Ur]:Pr,[Nr]:Lr,[Dr]:si};function Jd(i,e){function t(){let C=!1,ce=new it,ie=null,se=new it(0,0,0,0);return{setMask:function(Q){ie!==Q&&!C&&(i.colorMask(Q,Q,Q,Q),ie=Q)},setLocked:function(Q){C=Q},setClear:function(Q,Y,pe,Pe,st){st===!0&&(Q*=Pe,Y*=Pe,pe*=Pe),ce.set(Q,Y,pe,Pe),se.equals(ce)===!1&&(i.clearColor(Q,Y,pe,Pe),se.copy(ce))},reset:function(){C=!1,ie=null,se.set(-1,0,0,0)}}}function n(){let C=!1,ce=!1,ie=null,se=null,Q=null;return{setReversed:function(Y){if(ce!==Y){let pe=e.get("EXT_clip_control");Y?pe.clipControlEXT(pe.LOWER_LEFT_EXT,pe.ZERO_TO_ONE_EXT):pe.clipControlEXT(pe.LOWER_LEFT_EXT,pe.NEGATIVE_ONE_TO_ONE_EXT),ce=Y;let Pe=Q;Q=null,this.setClear(Pe)}},getReversed:function(){return ce},setTest:function(Y){Y?$(i.DEPTH_TEST):fe(i.DEPTH_TEST)},setMask:function(Y){ie!==Y&&!C&&(i.depthMask(Y),ie=Y)},setFunc:function(Y){if(ce&&(Y=Zd[Y]),se!==Y){switch(Y){case Rr:i.depthFunc(i.NEVER);break;case Ir:i.depthFunc(i.ALWAYS);break;case Pr:i.depthFunc(i.LESS);break;case si:i.depthFunc(i.LEQUAL);break;case Lr:i.depthFunc(i.EQUAL);break;case Dr:i.depthFunc(i.GEQUAL);break;case Ur:i.depthFunc(i.GREATER);break;case Nr:i.depthFunc(i.NOTEQUAL);break;default:i.depthFunc(i.LEQUAL)}se=Y}},setLocked:function(Y){C=Y},setClear:function(Y){Q!==Y&&(ce&&(Y=1-Y),i.clearDepth(Y),Q=Y)},reset:function(){C=!1,ie=null,se=null,Q=null,ce=!1}}}function s(){let C=!1,ce=null,ie=null,se=null,Q=null,Y=null,pe=null,Pe=null,st=null;return{setTest:function(Ke){C||(Ke?$(i.STENCIL_TEST):fe(i.STENCIL_TEST))},setMask:function(Ke){ce!==Ke&&!C&&(i.stencilMask(Ke),ce=Ke)},setFunc:function(Ke,nn,$t){(ie!==Ke||se!==nn||Q!==$t)&&(i.stencilFunc(Ke,nn,$t),ie=Ke,se=nn,Q=$t)},setOp:function(Ke,nn,$t){(Y!==Ke||pe!==nn||Pe!==$t)&&(i.stencilOp(Ke,nn,$t),Y=Ke,pe=nn,Pe=$t)},setLocked:function(Ke){C=Ke},setClear:function(Ke){st!==Ke&&(i.clearStencil(Ke),st=Ke)},reset:function(){C=!1,ce=null,ie=null,se=null,Q=null,Y=null,pe=null,Pe=null,st=null}}}let r=new t,a=new n,o=new s,c=new WeakMap,l=new WeakMap,h={},u={},f=new WeakMap,p=[],x=null,_=!1,m=null,d=null,w=null,T=null,A=null,R=null,S=null,I=new Ze(0,0,0),B=0,b=!1,y=null,P=null,z=null,k=null,H=null,Z=i.getParameter(i.MAX_COMBINED_TEXTURE_IMAGE_UNITS),q=!1,ne=0,G=i.getParameter(i.VERSION);G.indexOf("WebGL")!==-1?(ne=parseFloat(/^WebGL (\d)/.exec(G)[1]),q=ne>=1):G.indexOf("OpenGL ES")!==-1&&(ne=parseFloat(/^OpenGL ES (\d)/.exec(G)[1]),q=ne>=2);let te=null,re={},Me=i.getParameter(i.SCISSOR_BOX),We=i.getParameter(i.VIEWPORT),$e=new it().fromArray(Me),et=new it().fromArray(We);function tt(C,ce,ie,se){let Q=new Uint8Array(4),Y=i.createTexture();i.bindTexture(C,Y),i.texParameteri(C,i.TEXTURE_MIN_FILTER,i.NEAREST),i.texParameteri(C,i.TEXTURE_MAG_FILTER,i.NEAREST);for(let pe=0;pe<ie;pe++)C===i.TEXTURE_3D||C===i.TEXTURE_2D_ARRAY?i.texImage3D(ce,0,i.RGBA,1,1,se,0,i.RGBA,i.UNSIGNED_BYTE,Q):i.texImage2D(ce+pe,0,i.RGBA,1,1,0,i.RGBA,i.UNSIGNED_BYTE,Q);return Y}let X={};X[i.TEXTURE_2D]=tt(i.TEXTURE_2D,i.TEXTURE_2D,1),X[i.TEXTURE_CUBE_MAP]=tt(i.TEXTURE_CUBE_MAP,i.TEXTURE_CUBE_MAP_POSITIVE_X,6),X[i.TEXTURE_2D_ARRAY]=tt(i.TEXTURE_2D_ARRAY,i.TEXTURE_2D_ARRAY,1,1),X[i.TEXTURE_3D]=tt(i.TEXTURE_3D,i.TEXTURE_3D,1,1),r.setClear(0,0,0,1),a.setClear(1),o.setClear(0),$(i.DEPTH_TEST),a.setFunc(si),Ve(!1),ke(fo),$(i.CULL_FACE),at(un);function $(C){h[C]!==!0&&(i.enable(C),h[C]=!0)}function fe(C){h[C]!==!1&&(i.disable(C),h[C]=!1)}function De(C,ce){return u[C]!==ce?(i.bindFramebuffer(C,ce),u[C]=ce,C===i.DRAW_FRAMEBUFFER&&(u[i.FRAMEBUFFER]=ce),C===i.FRAMEBUFFER&&(u[i.DRAW_FRAMEBUFFER]=ce),!0):!1}function ve(C,ce){let ie=p,se=!1;if(C){ie=f.get(ce),ie===void 0&&(ie=[],f.set(ce,ie));let Q=C.textures;if(ie.length!==Q.length||ie[0]!==i.COLOR_ATTACHMENT0){for(let Y=0,pe=Q.length;Y<pe;Y++)ie[Y]=i.COLOR_ATTACHMENT0+Y;ie.length=Q.length,se=!0}}else ie[0]!==i.BACK&&(ie[0]=i.BACK,se=!0);se&&i.drawBuffers(ie)}function ze(C){return x!==C?(i.useProgram(C),x=C,!0):!1}let vt={[Gn]:i.FUNC_ADD,[O1]:i.FUNC_SUBTRACT,[B1]:i.FUNC_REVERSE_SUBTRACT};vt[z1]=i.MIN,vt[V1]=i.MAX;let Oe={[k1]:i.ZERO,[G1]:i.ONE,[H1]:i.SRC_COLOR,[ar]:i.SRC_ALPHA,[J1]:i.SRC_ALPHA_SATURATE,[Y1]:i.DST_COLOR,[X1]:i.DST_ALPHA,[W1]:i.ONE_MINUS_SRC_COLOR,[or]:i.ONE_MINUS_SRC_ALPHA,[Z1]:i.ONE_MINUS_DST_COLOR,[q1]:i.ONE_MINUS_DST_ALPHA,[$1]:i.CONSTANT_COLOR,[K1]:i.ONE_MINUS_CONSTANT_COLOR,[Q1]:i.CONSTANT_ALPHA,[j1]:i.ONE_MINUS_CONSTANT_ALPHA};function at(C,ce,ie,se,Q,Y,pe,Pe,st,Ke){if(C===un){_===!0&&(fe(i.BLEND),_=!1);return}if(_===!1&&($(i.BLEND),_=!0),C!==F1){if(C!==m||Ke!==b){if((d!==Gn||A!==Gn)&&(i.blendEquation(i.FUNC_ADD),d=Gn,A=Gn),Ke)switch(C){case ii:i.blendFuncSeparate(i.ONE,i.ONE_MINUS_SRC_ALPHA,i.ONE,i.ONE_MINUS_SRC_ALPHA);break;case mo:i.blendFunc(i.ONE,i.ONE);break;case xo:i.blendFuncSeparate(i.ZERO,i.ONE_MINUS_SRC_COLOR,i.ZERO,i.ONE);break;case go:i.blendFuncSeparate(i.DST_COLOR,i.ONE_MINUS_SRC_ALPHA,i.ZERO,i.ONE);break;default:Be("WebGLState: Invalid blending: ",C);break}else switch(C){case ii:i.blendFuncSeparate(i.SRC_ALPHA,i.ONE_MINUS_SRC_ALPHA,i.ONE,i.ONE_MINUS_SRC_ALPHA);break;case mo:i.blendFuncSeparate(i.SRC_ALPHA,i.ONE,i.ONE,i.ONE);break;case xo:Be("WebGLState: SubtractiveBlending requires material.premultipliedAlpha = true");break;case go:Be("WebGLState: MultiplyBlending requires material.premultipliedAlpha = true");break;default:Be("WebGLState: Invalid blending: ",C);break}w=null,T=null,R=null,S=null,I.set(0,0,0),B=0,m=C,b=Ke}return}Q=Q||ce,Y=Y||ie,pe=pe||se,(ce!==d||Q!==A)&&(i.blendEquationSeparate(vt[ce],vt[Q]),d=ce,A=Q),(ie!==w||se!==T||Y!==R||pe!==S)&&(i.blendFuncSeparate(Oe[ie],Oe[se],Oe[Y],Oe[pe]),w=ie,T=se,R=Y,S=pe),(Pe.equals(I)===!1||st!==B)&&(i.blendColor(Pe.r,Pe.g,Pe.b,st),I.copy(Pe),B=st),m=C,b=!1}function E(C,ce){C.side===St?fe(i.CULL_FACE):$(i.CULL_FACE);let ie=C.side===Lt;ce&&(ie=!ie),Ve(ie),C.blending===ii&&C.transparent===!1?at(un):at(C.blending,C.blendEquation,C.blendSrc,C.blendDst,C.blendEquationAlpha,C.blendSrcAlpha,C.blendDstAlpha,C.blendColor,C.blendAlpha,C.premultipliedAlpha),a.setFunc(C.depthFunc),a.setTest(C.depthTest),a.setMask(C.depthWrite),r.setMask(C.colorWrite);let se=C.stencilWrite;o.setTest(se),se&&(o.setMask(C.stencilWriteMask),o.setFunc(C.stencilFunc,C.stencilRef,C.stencilFuncMask),o.setOp(C.stencilFail,C.stencilZFail,C.stencilZPass)),xe(C.polygonOffset,C.polygonOffsetFactor,C.polygonOffsetUnits),C.alphaToCoverage===!0?$(i.SAMPLE_ALPHA_TO_COVERAGE):fe(i.SAMPLE_ALPHA_TO_COVERAGE)}function Ve(C){y!==C&&(C?i.frontFace(i.CW):i.frontFace(i.CCW),y=C)}function ke(C){C!==D1?($(i.CULL_FACE),C!==P&&(C===fo?i.cullFace(i.BACK):C===U1?i.cullFace(i.FRONT):i.cullFace(i.FRONT_AND_BACK))):fe(i.CULL_FACE),P=C}function nt(C){C!==z&&(q&&i.lineWidth(C),z=C)}function xe(C,ce,ie){C?($(i.POLYGON_OFFSET_FILL),(k!==ce||H!==ie)&&(i.polygonOffset(ce,ie),k=ce,H=ie)):fe(i.POLYGON_OFFSET_FILL)}function ot(C){C?$(i.SCISSOR_TEST):fe(i.SCISSOR_TEST)}function be(C){C===void 0&&(C=i.TEXTURE0+Z-1),te!==C&&(i.activeTexture(C),te=C)}function Le(C,ce,ie){ie===void 0&&(te===null?ie=i.TEXTURE0+Z-1:ie=te);let se=re[ie];se===void 0&&(se={type:void 0,texture:void 0},re[ie]=se),(se.type!==C||se.texture!==ce)&&(te!==ie&&(i.activeTexture(ie),te=ie),i.bindTexture(C,ce||X[C]),se.type=C,se.texture=ce)}function M(){let C=re[te];C!==void 0&&C.type!==void 0&&(i.bindTexture(C.type,null),C.type=void 0,C.texture=void 0)}function g(){try{i.compressedTexImage2D(...arguments)}catch(C){C("WebGLState:",C)}}function U(){try{i.compressedTexImage3D(...arguments)}catch(C){C("WebGLState:",C)}}function W(){try{i.texSubImage2D(...arguments)}catch(C){C("WebGLState:",C)}}function J(){try{i.texSubImage3D(...arguments)}catch(C){C("WebGLState:",C)}}function V(){try{i.compressedTexSubImage2D(...arguments)}catch(C){C("WebGLState:",C)}}function _e(){try{i.compressedTexSubImage3D(...arguments)}catch(C){C("WebGLState:",C)}}function oe(){try{i.texStorage2D(...arguments)}catch(C){C("WebGLState:",C)}}function Se(){try{i.texStorage3D(...arguments)}catch(C){C("WebGLState:",C)}}function ge(){try{i.texImage2D(...arguments)}catch(C){C("WebGLState:",C)}}function K(){try{i.texImage3D(...arguments)}catch(C){C("WebGLState:",C)}}function ee(C){$e.equals(C)===!1&&(i.scissor(C.x,C.y,C.z,C.w),$e.copy(C))}function Ee(C){et.equals(C)===!1&&(i.viewport(C.x,C.y,C.z,C.w),et.copy(C))}function we(C,ce){let ie=l.get(ce);ie===void 0&&(ie=new WeakMap,l.set(ce,ie));let se=ie.get(C);se===void 0&&(se=i.getUniformBlockIndex(ce,C.name),ie.set(C,se))}function he(C,ce){let se=l.get(ce).get(C);c.get(ce)!==se&&(i.uniformBlockBinding(ce,se,C.__bindingPointIndex),c.set(ce,se))}function Re(){i.disable(i.BLEND),i.disable(i.CULL_FACE),i.disable(i.DEPTH_TEST),i.disable(i.POLYGON_OFFSET_FILL),i.disable(i.SCISSOR_TEST),i.disable(i.STENCIL_TEST),i.disable(i.SAMPLE_ALPHA_TO_COVERAGE),i.blendEquation(i.FUNC_ADD),i.blendFunc(i.ONE,i.ZERO),i.blendFuncSeparate(i.ONE,i.ZERO,i.ONE,i.ZERO),i.blendColor(0,0,0,0),i.colorMask(!0,!0,!0,!0),i.clearColor(0,0,0,0),i.depthMask(!0),i.depthFunc(i.LESS),a.setReversed(!1),i.clearDepth(1),i.stencilMask(4294967295),i.stencilFunc(i.ALWAYS,0,4294967295),i.stencilOp(i.KEEP,i.KEEP,i.KEEP),i.clearStencil(0),i.cullFace(i.BACK),i.frontFace(i.CCW),i.polygonOffset(0,0),i.activeTexture(i.TEXTURE0),i.bindFramebuffer(i.FRAMEBUFFER,null),i.bindFramebuffer(i.DRAW_FRAMEBUFFER,null),i.bindFramebuffer(i.READ_FRAMEBUFFER,null),i.useProgram(null),i.lineWidth(1),i.scissor(0,0,i.canvas.width,i.canvas.height),i.viewport(0,0,i.canvas.width,i.canvas.height),h={},te=null,re={},u={},f=new WeakMap,p=[],x=null,_=!1,m=null,d=null,w=null,T=null,A=null,R=null,S=null,I=new Ze(0,0,0),B=0,b=!1,y=null,P=null,z=null,k=null,H=null,$e.set(0,0,i.canvas.width,i.canvas.height),et.set(0,0,i.canvas.width,i.canvas.height),r.reset(),a.reset(),o.reset()}return{buffers:{color:r,depth:a,stencil:o},enable:$,disable:fe,bindFramebuffer:De,drawBuffers:ve,useProgram:ze,setBlending:at,setMaterial:E,setFlipSided:Ve,setCullFace:ke,setLineWidth:nt,setPolygonOffset:xe,setScissorTest:ot,activeTexture:be,bindTexture:Le,unbindTexture:M,compressedTexImage2D:g,compressedTexImage3D:U,texImage2D:ge,texImage3D:K,updateUBOMapping:we,uniformBlockBinding:he,texStorage2D:oe,texStorage3D:Se,texSubImage2D:W,texSubImage3D:J,compressedTexSubImage2D:V,compressedTexSubImage3D:_e,scissor:ee,viewport:Ee,reset:Re}}function $d(i,e,t,n,s,r,a){let o=e.has("WEBGL_multisampled_render_to_texture")?e.get("WEBGL_multisampled_render_to_texture"):null,c=typeof navigator>"u"?!1:/OculusBrowser/g.test(navigator.userAgent),l=new Ye,h=new WeakMap,u,f=new WeakMap,p=!1;try{p=typeof OffscreenCanvas<"u"&&new OffscreenCanvas(1,1).getContext("2d")!==null}catch{}function x(M,g){return p?new OffscreenCanvas(M,g):Bi("canvas")}function _(M,g,U){let W=1,J=Le(M);if((J.width>U||J.height>U)&&(W=U/Math.max(J.width,J.height)),W<1)if(typeof HTMLImageElement<"u"&&M instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&M instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&M instanceof ImageBitmap||typeof VideoFrame<"u"&&M instanceof VideoFrame){let V=Math.floor(W*J.width),_e=Math.floor(W*J.height);u===void 0&&(u=x(V,_e));let oe=g?x(V,_e):u;return oe.width=V,oe.height=_e,oe.getContext("2d").drawImage(M,0,0,V,_e),Ie("WebGLRenderer: Texture has been resized from ("+J.width+"x"+J.height+") to ("+V+"x"+_e+")."),oe}else return"data"in M&&Ie("WebGLRenderer: Image in DataTexture is too big ("+J.width+"x"+J.height+")."),M;return M}function m(M){return M.generateMipmaps}function d(M){i.generateMipmap(M)}function w(M){return M.isWebGLCubeRenderTarget?i.TEXTURE_CUBE_MAP:M.isWebGL3DRenderTarget?i.TEXTURE_3D:M.isWebGLArrayRenderTarget||M.isCompressedArrayTexture?i.TEXTURE_2D_ARRAY:i.TEXTURE_2D}function T(M,g,U,W,J=!1){if(M!==null){if(i[M]!==void 0)return i[M];Ie("WebGLRenderer: Attempt to use non-existing WebGL internal format '"+M+"'")}let V=g;if(g===i.RED&&(U===i.FLOAT&&(V=i.R32F),U===i.HALF_FLOAT&&(V=i.R16F),U===i.UNSIGNED_BYTE&&(V=i.R8)),g===i.RED_INTEGER&&(U===i.UNSIGNED_BYTE&&(V=i.R8UI),U===i.UNSIGNED_SHORT&&(V=i.R16UI),U===i.UNSIGNED_INT&&(V=i.R32UI),U===i.BYTE&&(V=i.R8I),U===i.SHORT&&(V=i.R16I),U===i.INT&&(V=i.R32I)),g===i.RG&&(U===i.FLOAT&&(V=i.RG32F),U===i.HALF_FLOAT&&(V=i.RG16F),U===i.UNSIGNED_BYTE&&(V=i.RG8)),g===i.RG_INTEGER&&(U===i.UNSIGNED_BYTE&&(V=i.RG8UI),U===i.UNSIGNED_SHORT&&(V=i.RG16UI),U===i.UNSIGNED_INT&&(V=i.RG32UI),U===i.BYTE&&(V=i.RG8I),U===i.SHORT&&(V=i.RG16I),U===i.INT&&(V=i.RG32I)),g===i.RGB_INTEGER&&(U===i.UNSIGNED_BYTE&&(V=i.RGB8UI),U===i.UNSIGNED_SHORT&&(V=i.RGB16UI),U===i.UNSIGNED_INT&&(V=i.RGB32UI),U===i.BYTE&&(V=i.RGB8I),U===i.SHORT&&(V=i.RGB16I),U===i.INT&&(V=i.RGB32I)),g===i.RGBA_INTEGER&&(U===i.UNSIGNED_BYTE&&(V=i.RGBA8UI),U===i.UNSIGNED_SHORT&&(V=i.RGBA16UI),U===i.UNSIGNED_INT&&(V=i.RGBA32UI),U===i.BYTE&&(V=i.RGBA8I),U===i.SHORT&&(V=i.RGBA16I),U===i.INT&&(V=i.RGBA32I)),g===i.RGB&&(U===i.UNSIGNED_INT_5_9_9_9_REV&&(V=i.RGB9_E5),U===i.UNSIGNED_INT_10F_11F_11F_REV&&(V=i.R11F_G11F_B10F)),g===i.RGBA){let _e=J?ls:Xe.getTransfer(W);U===i.FLOAT&&(V=i.RGBA32F),U===i.HALF_FLOAT&&(V=i.RGBA16F),U===i.UNSIGNED_BYTE&&(V=_e===Je?i.SRGB8_ALPHA8:i.RGBA8),U===i.UNSIGNED_SHORT_4_4_4_4&&(V=i.RGBA4),U===i.UNSIGNED_SHORT_5_5_5_1&&(V=i.RGB5_A1)}return(V===i.R16F||V===i.R32F||V===i.RG16F||V===i.RG32F||V===i.RGBA16F||V===i.RGBA32F)&&e.get("EXT_color_buffer_float"),V}function A(M,g){let U;return M?g===null||g===Yn||g===Zi?U=i.DEPTH24_STENCIL8:g===Ot?U=i.DEPTH32F_STENCIL8:g===Yi&&(U=i.DEPTH24_STENCIL8,Ie("DepthTexture: 16 bit depth attachment is not supported with stencil. Using 24-bit attachment.")):g===null||g===Yn||g===Zi?U=i.DEPTH_COMPONENT24:g===Ot?U=i.DEPTH_COMPONENT32F:g===Yi&&(U=i.DEPTH_COMPONENT16),U}function R(M,g){return m(M)===!0||M.isFramebufferTexture&&M.minFilter!==Ft&&M.minFilter!==It?Math.log2(Math.max(g.width,g.height))+1:M.mipmaps!==void 0&&M.mipmaps.length>0?M.mipmaps.length:M.isCompressedTexture&&Array.isArray(M.image)?g.mipmaps.length:1}function S(M){let g=M.target;g.removeEventListener("dispose",S),B(g),g.isVideoTexture&&h.delete(g)}function I(M){let g=M.target;g.removeEventListener("dispose",I),y(g)}function B(M){let g=n.get(M);if(g.__webglInit===void 0)return;let U=M.source,W=f.get(U);if(W){let J=W[g.__cacheKey];J.usedTimes--,J.usedTimes===0&&b(M),Object.keys(W).length===0&&f.delete(U)}n.remove(M)}function b(M){let g=n.get(M);i.deleteTexture(g.__webglTexture);let U=M.source,W=f.get(U);delete W[g.__cacheKey],a.memory.textures--}function y(M){let g=n.get(M);if(M.depthTexture&&(M.depthTexture.dispose(),n.remove(M.depthTexture)),M.isWebGLCubeRenderTarget)for(let W=0;W<6;W++){if(Array.isArray(g.__webglFramebuffer[W]))for(let J=0;J<g.__webglFramebuffer[W].length;J++)i.deleteFramebuffer(g.__webglFramebuffer[W][J]);else i.deleteFramebuffer(g.__webglFramebuffer[W]);g.__webglDepthbuffer&&i.deleteRenderbuffer(g.__webglDepthbuffer[W])}else{if(Array.isArray(g.__webglFramebuffer))for(let W=0;W<g.__webglFramebuffer.length;W++)i.deleteFramebuffer(g.__webglFramebuffer[W]);else i.deleteFramebuffer(g.__webglFramebuffer);if(g.__webglDepthbuffer&&i.deleteRenderbuffer(g.__webglDepthbuffer),g.__webglMultisampledFramebuffer&&i.deleteFramebuffer(g.__webglMultisampledFramebuffer),g.__webglColorRenderbuffer)for(let W=0;W<g.__webglColorRenderbuffer.length;W++)g.__webglColorRenderbuffer[W]&&i.deleteRenderbuffer(g.__webglColorRenderbuffer[W]);g.__webglDepthRenderbuffer&&i.deleteRenderbuffer(g.__webglDepthRenderbuffer)}let U=M.textures;for(let W=0,J=U.length;W<J;W++){let V=n.get(U[W]);V.__webglTexture&&(i.deleteTexture(V.__webglTexture),a.memory.textures--),n.remove(U[W])}n.remove(M)}let P=0;function z(){P=0}function k(){let M=P;return M>=s.maxTextures&&Ie("WebGLTextures: Trying to use "+M+" texture units while this GPU supports only "+s.maxTextures),P+=1,M}function H(M){let g=[];return g.push(M.wrapS),g.push(M.wrapT),g.push(M.wrapR||0),g.push(M.magFilter),g.push(M.minFilter),g.push(M.anisotropy),g.push(M.internalFormat),g.push(M.format),g.push(M.type),g.push(M.generateMipmaps),g.push(M.premultiplyAlpha),g.push(M.flipY),g.push(M.unpackAlignment),g.push(M.colorSpace),g.join()}function Z(M,g){let U=n.get(M);if(M.isVideoTexture&&ot(M),M.isRenderTargetTexture===!1&&M.isExternalTexture!==!0&&M.version>0&&U.__version!==M.version){let W=M.image;if(W===null)Ie("WebGLRenderer: Texture marked for update but no image data found.");else if(W.complete===!1)Ie("WebGLRenderer: Texture marked for update but image is incomplete");else{X(U,M,g);return}}else M.isExternalTexture&&(U.__webglTexture=M.sourceTexture?M.sourceTexture:null);t.bindTexture(i.TEXTURE_2D,U.__webglTexture,i.TEXTURE0+g)}function q(M,g){let U=n.get(M);if(M.isRenderTargetTexture===!1&&M.version>0&&U.__version!==M.version){X(U,M,g);return}else M.isExternalTexture&&(U.__webglTexture=M.sourceTexture?M.sourceTexture:null);t.bindTexture(i.TEXTURE_2D_ARRAY,U.__webglTexture,i.TEXTURE0+g)}function ne(M,g){let U=n.get(M);if(M.isRenderTargetTexture===!1&&M.version>0&&U.__version!==M.version){X(U,M,g);return}t.bindTexture(i.TEXTURE_3D,U.__webglTexture,i.TEXTURE0+g)}function G(M,g){let U=n.get(M);if(M.version>0&&U.__version!==M.version){$(U,M,g);return}t.bindTexture(i.TEXTURE_CUBE_MAP,U.__webglTexture,i.TEXTURE0+g)}let te={[cr]:i.REPEAT,[rn]:i.CLAMP_TO_EDGE,[lr]:i.MIRRORED_REPEAT},re={[Ft]:i.NEAREST,[lc]:i.NEAREST_MIPMAP_NEAREST,[Ts]:i.NEAREST_MIPMAP_LINEAR,[It]:i.LINEAR,[Br]:i.LINEAR_MIPMAP_NEAREST,[dn]:i.LINEAR_MIPMAP_LINEAR},Me={[pc]:i.NEVER,[yc]:i.ALWAYS,[mc]:i.LESS,[Eo]:i.LEQUAL,[xc]:i.EQUAL,[vc]:i.GEQUAL,[gc]:i.GREATER,[_c]:i.NOTEQUAL};function We(M,g){if(g.type===Ot&&e.has("OES_texture_float_linear")===!1&&(g.magFilter===It||g.magFilter===Br||g.magFilter===Ts||g.magFilter===dn||g.minFilter===It||g.minFilter===Br||g.minFilter===Ts||g.minFilter===dn)&&Ie("WebGLRenderer: Unable to use linear filtering with floating point textures. OES_texture_float_linear not supported on this device."),i.texParameteri(M,i.TEXTURE_WRAP_S,te[g.wrapS]),i.texParameteri(M,i.TEXTURE_WRAP_T,te[g.wrapT]),(M===i.TEXTURE_3D||M===i.TEXTURE_2D_ARRAY)&&i.texParameteri(M,i.TEXTURE_WRAP_R,te[g.wrapR]),i.texParameteri(M,i.TEXTURE_MAG_FILTER,re[g.magFilter]),i.texParameteri(M,i.TEXTURE_MIN_FILTER,re[g.minFilter]),g.compareFunction&&(i.texParameteri(M,i.TEXTURE_COMPARE_MODE,i.COMPARE_REF_TO_TEXTURE),i.texParameteri(M,i.TEXTURE_COMPARE_FUNC,Me[g.compareFunction])),e.has("EXT_texture_filter_anisotropic")===!0){if(g.magFilter===Ft||g.minFilter!==Ts&&g.minFilter!==dn||g.type===Ot&&e.has("OES_texture_float_linear")===!1)return;if(g.anisotropy>1||n.get(g).__currentAnisotropy){let U=e.get("EXT_texture_filter_anisotropic");i.texParameterf(M,U.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(g.anisotropy,s.getMaxAnisotropy())),n.get(g).__currentAnisotropy=g.anisotropy}}}function $e(M,g){let U=!1;M.__webglInit===void 0&&(M.__webglInit=!0,g.addEventListener("dispose",S));let W=g.source,J=f.get(W);J===void 0&&(J={},f.set(W,J));let V=H(g);if(V!==M.__cacheKey){J[V]===void 0&&(J[V]={texture:i.createTexture(),usedTimes:0},a.memory.textures++,U=!0),J[V].usedTimes++;let _e=J[M.__cacheKey];_e!==void 0&&(J[M.__cacheKey].usedTimes--,_e.usedTimes===0&&b(g)),M.__cacheKey=V,M.__webglTexture=J[V].texture}return U}function et(M,g,U){return Math.floor(Math.floor(M/U)/g)}function tt(M,g,U,W){let V=M.updateRanges;if(V.length===0)t.texSubImage2D(i.TEXTURE_2D,0,0,0,g.width,g.height,U,W,g.data);else{V.sort((K,ee)=>K.start-ee.start);let _e=0;for(let K=1;K<V.length;K++){let ee=V[_e],Ee=V[K],we=ee.start+ee.count,he=et(Ee.start,g.width,4),Re=et(ee.start,g.width,4);Ee.start<=we+1&&he===Re&&et(Ee.start+Ee.count-1,g.width,4)===he?ee.count=Math.max(ee.count,Ee.start+Ee.count-ee.start):(++_e,V[_e]=Ee)}V.length=_e+1;let oe=i.getParameter(i.UNPACK_ROW_LENGTH),Se=i.getParameter(i.UNPACK_SKIP_PIXELS),ge=i.getParameter(i.UNPACK_SKIP_ROWS);i.pixelStorei(i.UNPACK_ROW_LENGTH,g.width);for(let K=0,ee=V.length;K<ee;K++){let Ee=V[K],we=Math.floor(Ee.start/4),he=Math.ceil(Ee.count/4),Re=we%g.width,C=Math.floor(we/g.width),ce=he,ie=1;i.pixelStorei(i.UNPACK_SKIP_PIXELS,Re),i.pixelStorei(i.UNPACK_SKIP_ROWS,C),t.texSubImage2D(i.TEXTURE_2D,0,Re,C,ce,ie,U,W,g.data)}M.clearUpdateRanges(),i.pixelStorei(i.UNPACK_ROW_LENGTH,oe),i.pixelStorei(i.UNPACK_SKIP_PIXELS,Se),i.pixelStorei(i.UNPACK_SKIP_ROWS,ge)}}function X(M,g,U){let W=i.TEXTURE_2D;(g.isDataArrayTexture||g.isCompressedArrayTexture)&&(W=i.TEXTURE_2D_ARRAY),g.isData3DTexture&&(W=i.TEXTURE_3D);let J=$e(M,g),V=g.source;t.bindTexture(W,M.__webglTexture,i.TEXTURE0+U);let _e=n.get(V);if(V.version!==_e.__version||J===!0){t.activeTexture(i.TEXTURE0+U);let oe=Xe.getPrimaries(Xe.workingColorSpace),Se=g.colorSpace===Cn?null:Xe.getPrimaries(g.colorSpace),ge=g.colorSpace===Cn||oe===Se?i.NONE:i.BROWSER_DEFAULT_WEBGL;i.pixelStorei(i.UNPACK_FLIP_Y_WEBGL,g.flipY),i.pixelStorei(i.UNPACK_PREMULTIPLY_ALPHA_WEBGL,g.premultiplyAlpha),i.pixelStorei(i.UNPACK_ALIGNMENT,g.unpackAlignment),i.pixelStorei(i.UNPACK_COLORSPACE_CONVERSION_WEBGL,ge);let K=_(g.image,!1,s.maxTextureSize);K=be(g,K);let ee=r.convert(g.format,g.colorSpace),Ee=r.convert(g.type),we=T(g.internalFormat,ee,Ee,g.colorSpace,g.isVideoTexture);We(W,g);let he,Re=g.mipmaps,C=g.isVideoTexture!==!0,ce=_e.__version===void 0||J===!0,ie=V.dataReady,se=R(g,K);if(g.isDepthTexture)we=A(g.format===Ji,g.type),ce&&(C?t.texStorage2D(i.TEXTURE_2D,1,we,K.width,K.height):t.texImage2D(i.TEXTURE_2D,0,we,K.width,K.height,0,ee,Ee,null));else if(g.isDataTexture)if(Re.length>0){C&&ce&&t.texStorage2D(i.TEXTURE_2D,se,we,Re[0].width,Re[0].height);for(let Q=0,Y=Re.length;Q<Y;Q++)he=Re[Q],C?ie&&t.texSubImage2D(i.TEXTURE_2D,Q,0,0,he.width,he.height,ee,Ee,he.data):t.texImage2D(i.TEXTURE_2D,Q,we,he.width,he.height,0,ee,Ee,he.data);g.generateMipmaps=!1}else C?(ce&&t.texStorage2D(i.TEXTURE_2D,se,we,K.width,K.height),ie&&tt(g,K,ee,Ee)):t.texImage2D(i.TEXTURE_2D,0,we,K.width,K.height,0,ee,Ee,K.data);else if(g.isCompressedTexture)if(g.isCompressedArrayTexture){C&&ce&&t.texStorage3D(i.TEXTURE_2D_ARRAY,se,we,Re[0].width,Re[0].height,K.depth);for(let Q=0,Y=Re.length;Q<Y;Q++)if(he=Re[Q],g.format!==Tt)if(ee!==null)if(C){if(ie)if(g.layerUpdates.size>0){let pe=No(he.width,he.height,g.format,g.type);for(let Pe of g.layerUpdates){let st=he.data.subarray(Pe*pe/he.data.BYTES_PER_ELEMENT,(Pe+1)*pe/he.data.BYTES_PER_ELEMENT);t.compressedTexSubImage3D(i.TEXTURE_2D_ARRAY,Q,0,0,Pe,he.width,he.height,1,ee,st)}g.clearLayerUpdates()}else t.compressedTexSubImage3D(i.TEXTURE_2D_ARRAY,Q,0,0,0,he.width,he.height,K.depth,ee,he.data)}else t.compressedTexImage3D(i.TEXTURE_2D_ARRAY,Q,we,he.width,he.height,K.depth,0,he.data,0,0);else Ie("WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()");else C?ie&&t.texSubImage3D(i.TEXTURE_2D_ARRAY,Q,0,0,0,he.width,he.height,K.depth,ee,Ee,he.data):t.texImage3D(i.TEXTURE_2D_ARRAY,Q,we,he.width,he.height,K.depth,0,ee,Ee,he.data)}else{C&&ce&&t.texStorage2D(i.TEXTURE_2D,se,we,Re[0].width,Re[0].height);for(let Q=0,Y=Re.length;Q<Y;Q++)he=Re[Q],g.format!==Tt?ee!==null?C?ie&&t.compressedTexSubImage2D(i.TEXTURE_2D,Q,0,0,he.width,he.height,ee,he.data):t.compressedTexImage2D(i.TEXTURE_2D,Q,we,he.width,he.height,0,he.data):Ie("WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()"):C?ie&&t.texSubImage2D(i.TEXTURE_2D,Q,0,0,he.width,he.height,ee,Ee,he.data):t.texImage2D(i.TEXTURE_2D,Q,we,he.width,he.height,0,ee,Ee,he.data)}else if(g.isDataArrayTexture)if(C){if(ce&&t.texStorage3D(i.TEXTURE_2D_ARRAY,se,we,K.width,K.height,K.depth),ie)if(g.layerUpdates.size>0){let Q=No(K.width,K.height,g.format,g.type);for(let Y of g.layerUpdates){let pe=K.data.subarray(Y*Q/K.data.BYTES_PER_ELEMENT,(Y+1)*Q/K.data.BYTES_PER_ELEMENT);t.texSubImage3D(i.TEXTURE_2D_ARRAY,0,0,0,Y,K.width,K.height,1,ee,Ee,pe)}g.clearLayerUpdates()}else t.texSubImage3D(i.TEXTURE_2D_ARRAY,0,0,0,0,K.width,K.height,K.depth,ee,Ee,K.data)}else t.texImage3D(i.TEXTURE_2D_ARRAY,0,we,K.width,K.height,K.depth,0,ee,Ee,K.data);else if(g.isData3DTexture)C?(ce&&t.texStorage3D(i.TEXTURE_3D,se,we,K.width,K.height,K.depth),ie&&t.texSubImage3D(i.TEXTURE_3D,0,0,0,0,K.width,K.height,K.depth,ee,Ee,K.data)):t.texImage3D(i.TEXTURE_3D,0,we,K.width,K.height,K.depth,0,ee,Ee,K.data);else if(g.isFramebufferTexture){if(ce)if(C)t.texStorage2D(i.TEXTURE_2D,se,we,K.width,K.height);else{let Q=K.width,Y=K.height;for(let pe=0;pe<se;pe++)t.texImage2D(i.TEXTURE_2D,pe,we,Q,Y,0,ee,Ee,null),Q>>=1,Y>>=1}}else if(Re.length>0){if(C&&ce){let Q=Le(Re[0]);t.texStorage2D(i.TEXTURE_2D,se,we,Q.width,Q.height)}for(let Q=0,Y=Re.length;Q<Y;Q++)he=Re[Q],C?ie&&t.texSubImage2D(i.TEXTURE_2D,Q,0,0,ee,Ee,he):t.texImage2D(i.TEXTURE_2D,Q,we,ee,Ee,he);g.generateMipmaps=!1}else if(C){if(ce){let Q=Le(K);t.texStorage2D(i.TEXTURE_2D,se,we,Q.width,Q.height)}ie&&t.texSubImage2D(i.TEXTURE_2D,0,0,0,ee,Ee,K)}else t.texImage2D(i.TEXTURE_2D,0,we,ee,Ee,K);m(g)&&d(W),_e.__version=V.version,g.onUpdate&&g.onUpdate(g)}M.__version=g.version}function $(M,g,U){if(g.image.length!==6)return;let W=$e(M,g),J=g.source;t.bindTexture(i.TEXTURE_CUBE_MAP,M.__webglTexture,i.TEXTURE0+U);let V=n.get(J);if(J.version!==V.__version||W===!0){t.activeTexture(i.TEXTURE0+U);let _e=Xe.getPrimaries(Xe.workingColorSpace),oe=g.colorSpace===Cn?null:Xe.getPrimaries(g.colorSpace),Se=g.colorSpace===Cn||_e===oe?i.NONE:i.BROWSER_DEFAULT_WEBGL;i.pixelStorei(i.UNPACK_FLIP_Y_WEBGL,g.flipY),i.pixelStorei(i.UNPACK_PREMULTIPLY_ALPHA_WEBGL,g.premultiplyAlpha),i.pixelStorei(i.UNPACK_ALIGNMENT,g.unpackAlignment),i.pixelStorei(i.UNPACK_COLORSPACE_CONVERSION_WEBGL,Se);let ge=g.isCompressedTexture||g.image[0].isCompressedTexture,K=g.image[0]&&g.image[0].isDataTexture,ee=[];for(let Y=0;Y<6;Y++)!ge&&!K?ee[Y]=_(g.image[Y],!0,s.maxCubemapSize):ee[Y]=K?g.image[Y].image:g.image[Y],ee[Y]=be(g,ee[Y]);let Ee=ee[0],we=r.convert(g.format,g.colorSpace),he=r.convert(g.type),Re=T(g.internalFormat,we,he,g.colorSpace),C=g.isVideoTexture!==!0,ce=V.__version===void 0||W===!0,ie=J.dataReady,se=R(g,Ee);We(i.TEXTURE_CUBE_MAP,g);let Q;if(ge){C&&ce&&t.texStorage2D(i.TEXTURE_CUBE_MAP,se,Re,Ee.width,Ee.height);for(let Y=0;Y<6;Y++){Q=ee[Y].mipmaps;for(let pe=0;pe<Q.length;pe++){let Pe=Q[pe];g.format!==Tt?we!==null?C?ie&&t.compressedTexSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,pe,0,0,Pe.width,Pe.height,we,Pe.data):t.compressedTexImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,pe,Re,Pe.width,Pe.height,0,Pe.data):Ie("WebGLRenderer: Attempt to load unsupported compressed texture format in .setTextureCube()"):C?ie&&t.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,pe,0,0,Pe.width,Pe.height,we,he,Pe.data):t.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,pe,Re,Pe.width,Pe.height,0,we,he,Pe.data)}}}else{if(Q=g.mipmaps,C&&ce){Q.length>0&&se++;let Y=Le(ee[0]);t.texStorage2D(i.TEXTURE_CUBE_MAP,se,Re,Y.width,Y.height)}for(let Y=0;Y<6;Y++)if(K){C?ie&&t.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,0,0,0,ee[Y].width,ee[Y].height,we,he,ee[Y].data):t.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,0,Re,ee[Y].width,ee[Y].height,0,we,he,ee[Y].data);for(let pe=0;pe<Q.length;pe++){let st=Q[pe].image[Y].image;C?ie&&t.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,pe+1,0,0,st.width,st.height,we,he,st.data):t.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,pe+1,Re,st.width,st.height,0,we,he,st.data)}}else{C?ie&&t.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,0,0,0,we,he,ee[Y]):t.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,0,Re,we,he,ee[Y]);for(let pe=0;pe<Q.length;pe++){let Pe=Q[pe];C?ie&&t.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,pe+1,0,0,we,he,Pe.image[Y]):t.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,pe+1,Re,we,he,Pe.image[Y])}}}m(g)&&d(i.TEXTURE_CUBE_MAP),V.__version=J.version,g.onUpdate&&g.onUpdate(g)}M.__version=g.version}function fe(M,g,U,W,J,V){let _e=r.convert(U.format,U.colorSpace),oe=r.convert(U.type),Se=T(U.internalFormat,_e,oe,U.colorSpace),ge=n.get(g),K=n.get(U);if(K.__renderTarget=g,!ge.__hasExternalTextures){let ee=Math.max(1,g.width>>V),Ee=Math.max(1,g.height>>V);J===i.TEXTURE_3D||J===i.TEXTURE_2D_ARRAY?t.texImage3D(J,V,Se,ee,Ee,g.depth,0,_e,oe,null):t.texImage2D(J,V,Se,ee,Ee,0,_e,oe,null)}t.bindFramebuffer(i.FRAMEBUFFER,M),xe(g)?o.framebufferTexture2DMultisampleEXT(i.FRAMEBUFFER,W,J,K.__webglTexture,0,nt(g)):(J===i.TEXTURE_2D||J>=i.TEXTURE_CUBE_MAP_POSITIVE_X&&J<=i.TEXTURE_CUBE_MAP_NEGATIVE_Z)&&i.framebufferTexture2D(i.FRAMEBUFFER,W,J,K.__webglTexture,V),t.bindFramebuffer(i.FRAMEBUFFER,null)}function De(M,g,U){if(i.bindRenderbuffer(i.RENDERBUFFER,M),g.depthBuffer){let W=g.depthTexture,J=W&&W.isDepthTexture?W.type:null,V=A(g.stencilBuffer,J),_e=g.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,oe=nt(g);xe(g)?o.renderbufferStorageMultisampleEXT(i.RENDERBUFFER,oe,V,g.width,g.height):U?i.renderbufferStorageMultisample(i.RENDERBUFFER,oe,V,g.width,g.height):i.renderbufferStorage(i.RENDERBUFFER,V,g.width,g.height),i.framebufferRenderbuffer(i.FRAMEBUFFER,_e,i.RENDERBUFFER,M)}else{let W=g.textures;for(let J=0;J<W.length;J++){let V=W[J],_e=r.convert(V.format,V.colorSpace),oe=r.convert(V.type),Se=T(V.internalFormat,_e,oe,V.colorSpace),ge=nt(g);U&&xe(g)===!1?i.renderbufferStorageMultisample(i.RENDERBUFFER,ge,Se,g.width,g.height):xe(g)?o.renderbufferStorageMultisampleEXT(i.RENDERBUFFER,ge,Se,g.width,g.height):i.renderbufferStorage(i.RENDERBUFFER,Se,g.width,g.height)}}i.bindRenderbuffer(i.RENDERBUFFER,null)}function ve(M,g){if(g&&g.isWebGLCubeRenderTarget)throw new Error("Depth Texture with cube render targets is not supported");if(t.bindFramebuffer(i.FRAMEBUFFER,M),!(g.depthTexture&&g.depthTexture.isDepthTexture))throw new Error("renderTarget.depthTexture must be an instance of THREE.DepthTexture");let W=n.get(g.depthTexture);W.__renderTarget=g,(!W.__webglTexture||g.depthTexture.image.width!==g.width||g.depthTexture.image.height!==g.height)&&(g.depthTexture.image.width=g.width,g.depthTexture.image.height=g.height,g.depthTexture.needsUpdate=!0),Z(g.depthTexture,0);let J=W.__webglTexture,V=nt(g);if(g.depthTexture.format===Oi)xe(g)?o.framebufferTexture2DMultisampleEXT(i.FRAMEBUFFER,i.DEPTH_ATTACHMENT,i.TEXTURE_2D,J,0,V):i.framebufferTexture2D(i.FRAMEBUFFER,i.DEPTH_ATTACHMENT,i.TEXTURE_2D,J,0);else if(g.depthTexture.format===Ji)xe(g)?o.framebufferTexture2DMultisampleEXT(i.FRAMEBUFFER,i.DEPTH_STENCIL_ATTACHMENT,i.TEXTURE_2D,J,0,V):i.framebufferTexture2D(i.FRAMEBUFFER,i.DEPTH_STENCIL_ATTACHMENT,i.TEXTURE_2D,J,0);else throw new Error("Unknown depthTexture format")}function ze(M){let g=n.get(M),U=M.isWebGLCubeRenderTarget===!0;if(g.__boundDepthTexture!==M.depthTexture){let W=M.depthTexture;if(g.__depthDisposeCallback&&g.__depthDisposeCallback(),W){let J=()=>{delete g.__boundDepthTexture,delete g.__depthDisposeCallback,W.removeEventListener("dispose",J)};W.addEventListener("dispose",J),g.__depthDisposeCallback=J}g.__boundDepthTexture=W}if(M.depthTexture&&!g.__autoAllocateDepthBuffer){if(U)throw new Error("target.depthTexture not supported in Cube render targets");let W=M.texture.mipmaps;W&&W.length>0?ve(g.__webglFramebuffer[0],M):ve(g.__webglFramebuffer,M)}else if(U){g.__webglDepthbuffer=[];for(let W=0;W<6;W++)if(t.bindFramebuffer(i.FRAMEBUFFER,g.__webglFramebuffer[W]),g.__webglDepthbuffer[W]===void 0)g.__webglDepthbuffer[W]=i.createRenderbuffer(),De(g.__webglDepthbuffer[W],M,!1);else{let J=M.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,V=g.__webglDepthbuffer[W];i.bindRenderbuffer(i.RENDERBUFFER,V),i.framebufferRenderbuffer(i.FRAMEBUFFER,J,i.RENDERBUFFER,V)}}else{let W=M.texture.mipmaps;if(W&&W.length>0?t.bindFramebuffer(i.FRAMEBUFFER,g.__webglFramebuffer[0]):t.bindFramebuffer(i.FRAMEBUFFER,g.__webglFramebuffer),g.__webglDepthbuffer===void 0)g.__webglDepthbuffer=i.createRenderbuffer(),De(g.__webglDepthbuffer,M,!1);else{let J=M.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,V=g.__webglDepthbuffer;i.bindRenderbuffer(i.RENDERBUFFER,V),i.framebufferRenderbuffer(i.FRAMEBUFFER,J,i.RENDERBUFFER,V)}}t.bindFramebuffer(i.FRAMEBUFFER,null)}function vt(M,g,U){let W=n.get(M);g!==void 0&&fe(W.__webglFramebuffer,M,M.texture,i.COLOR_ATTACHMENT0,i.TEXTURE_2D,0),U!==void 0&&ze(M)}function Oe(M){let g=M.texture,U=n.get(M),W=n.get(g);M.addEventListener("dispose",I);let J=M.textures,V=M.isWebGLCubeRenderTarget===!0,_e=J.length>1;if(_e||(W.__webglTexture===void 0&&(W.__webglTexture=i.createTexture()),W.__version=g.version,a.memory.textures++),V){U.__webglFramebuffer=[];for(let oe=0;oe<6;oe++)if(g.mipmaps&&g.mipmaps.length>0){U.__webglFramebuffer[oe]=[];for(let Se=0;Se<g.mipmaps.length;Se++)U.__webglFramebuffer[oe][Se]=i.createFramebuffer()}else U.__webglFramebuffer[oe]=i.createFramebuffer()}else{if(g.mipmaps&&g.mipmaps.length>0){U.__webglFramebuffer=[];for(let oe=0;oe<g.mipmaps.length;oe++)U.__webglFramebuffer[oe]=i.createFramebuffer()}else U.__webglFramebuffer=i.createFramebuffer();if(_e)for(let oe=0,Se=J.length;oe<Se;oe++){let ge=n.get(J[oe]);ge.__webglTexture===void 0&&(ge.__webglTexture=i.createTexture(),a.memory.textures++)}if(M.samples>0&&xe(M)===!1){U.__webglMultisampledFramebuffer=i.createFramebuffer(),U.__webglColorRenderbuffer=[],t.bindFramebuffer(i.FRAMEBUFFER,U.__webglMultisampledFramebuffer);for(let oe=0;oe<J.length;oe++){let Se=J[oe];U.__webglColorRenderbuffer[oe]=i.createRenderbuffer(),i.bindRenderbuffer(i.RENDERBUFFER,U.__webglColorRenderbuffer[oe]);let ge=r.convert(Se.format,Se.colorSpace),K=r.convert(Se.type),ee=T(Se.internalFormat,ge,K,Se.colorSpace,M.isXRRenderTarget===!0),Ee=nt(M);i.renderbufferStorageMultisample(i.RENDERBUFFER,Ee,ee,M.width,M.height),i.framebufferRenderbuffer(i.FRAMEBUFFER,i.COLOR_ATTACHMENT0+oe,i.RENDERBUFFER,U.__webglColorRenderbuffer[oe])}i.bindRenderbuffer(i.RENDERBUFFER,null),M.depthBuffer&&(U.__webglDepthRenderbuffer=i.createRenderbuffer(),De(U.__webglDepthRenderbuffer,M,!0)),t.bindFramebuffer(i.FRAMEBUFFER,null)}}if(V){t.bindTexture(i.TEXTURE_CUBE_MAP,W.__webglTexture),We(i.TEXTURE_CUBE_MAP,g);for(let oe=0;oe<6;oe++)if(g.mipmaps&&g.mipmaps.length>0)for(let Se=0;Se<g.mipmaps.length;Se++)fe(U.__webglFramebuffer[oe][Se],M,g,i.COLOR_ATTACHMENT0,i.TEXTURE_CUBE_MAP_POSITIVE_X+oe,Se);else fe(U.__webglFramebuffer[oe],M,g,i.COLOR_ATTACHMENT0,i.TEXTURE_CUBE_MAP_POSITIVE_X+oe,0);m(g)&&d(i.TEXTURE_CUBE_MAP),t.unbindTexture()}else if(_e){for(let oe=0,Se=J.length;oe<Se;oe++){let ge=J[oe],K=n.get(ge),ee=i.TEXTURE_2D;(M.isWebGL3DRenderTarget||M.isWebGLArrayRenderTarget)&&(ee=M.isWebGL3DRenderTarget?i.TEXTURE_3D:i.TEXTURE_2D_ARRAY),t.bindTexture(ee,K.__webglTexture),We(ee,ge),fe(U.__webglFramebuffer,M,ge,i.COLOR_ATTACHMENT0+oe,ee,0),m(ge)&&d(ee)}t.unbindTexture()}else{let oe=i.TEXTURE_2D;if((M.isWebGL3DRenderTarget||M.isWebGLArrayRenderTarget)&&(oe=M.isWebGL3DRenderTarget?i.TEXTURE_3D:i.TEXTURE_2D_ARRAY),t.bindTexture(oe,W.__webglTexture),We(oe,g),g.mipmaps&&g.mipmaps.length>0)for(let Se=0;Se<g.mipmaps.length;Se++)fe(U.__webglFramebuffer[Se],M,g,i.COLOR_ATTACHMENT0,oe,Se);else fe(U.__webglFramebuffer,M,g,i.COLOR_ATTACHMENT0,oe,0);m(g)&&d(oe),t.unbindTexture()}M.depthBuffer&&ze(M)}function at(M){let g=M.textures;for(let U=0,W=g.length;U<W;U++){let J=g[U];if(m(J)){let V=w(M),_e=n.get(J).__webglTexture;t.bindTexture(V,_e),d(V),t.unbindTexture()}}}let E=[],Ve=[];function ke(M){if(M.samples>0){if(xe(M)===!1){let g=M.textures,U=M.width,W=M.height,J=i.COLOR_BUFFER_BIT,V=M.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,_e=n.get(M),oe=g.length>1;if(oe)for(let ge=0;ge<g.length;ge++)t.bindFramebuffer(i.FRAMEBUFFER,_e.__webglMultisampledFramebuffer),i.framebufferRenderbuffer(i.FRAMEBUFFER,i.COLOR_ATTACHMENT0+ge,i.RENDERBUFFER,null),t.bindFramebuffer(i.FRAMEBUFFER,_e.__webglFramebuffer),i.framebufferTexture2D(i.DRAW_FRAMEBUFFER,i.COLOR_ATTACHMENT0+ge,i.TEXTURE_2D,null,0);t.bindFramebuffer(i.READ_FRAMEBUFFER,_e.__webglMultisampledFramebuffer);let Se=M.texture.mipmaps;Se&&Se.length>0?t.bindFramebuffer(i.DRAW_FRAMEBUFFER,_e.__webglFramebuffer[0]):t.bindFramebuffer(i.DRAW_FRAMEBUFFER,_e.__webglFramebuffer);for(let ge=0;ge<g.length;ge++){if(M.resolveDepthBuffer&&(M.depthBuffer&&(J|=i.DEPTH_BUFFER_BIT),M.stencilBuffer&&M.resolveStencilBuffer&&(J|=i.STENCIL_BUFFER_BIT)),oe){i.framebufferRenderbuffer(i.READ_FRAMEBUFFER,i.COLOR_ATTACHMENT0,i.RENDERBUFFER,_e.__webglColorRenderbuffer[ge]);let K=n.get(g[ge]).__webglTexture;i.framebufferTexture2D(i.DRAW_FRAMEBUFFER,i.COLOR_ATTACHMENT0,i.TEXTURE_2D,K,0)}i.blitFramebuffer(0,0,U,W,0,0,U,W,J,i.NEAREST),c===!0&&(E.length=0,Ve.length=0,E.push(i.COLOR_ATTACHMENT0+ge),M.depthBuffer&&M.resolveDepthBuffer===!1&&(E.push(V),Ve.push(V),i.invalidateFramebuffer(i.DRAW_FRAMEBUFFER,Ve)),i.invalidateFramebuffer(i.READ_FRAMEBUFFER,E))}if(t.bindFramebuffer(i.READ_FRAMEBUFFER,null),t.bindFramebuffer(i.DRAW_FRAMEBUFFER,null),oe)for(let ge=0;ge<g.length;ge++){t.bindFramebuffer(i.FRAMEBUFFER,_e.__webglMultisampledFramebuffer),i.framebufferRenderbuffer(i.FRAMEBUFFER,i.COLOR_ATTACHMENT0+ge,i.RENDERBUFFER,_e.__webglColorRenderbuffer[ge]);let K=n.get(g[ge]).__webglTexture;t.bindFramebuffer(i.FRAMEBUFFER,_e.__webglFramebuffer),i.framebufferTexture2D(i.DRAW_FRAMEBUFFER,i.COLOR_ATTACHMENT0+ge,i.TEXTURE_2D,K,0)}t.bindFramebuffer(i.DRAW_FRAMEBUFFER,_e.__webglMultisampledFramebuffer)}else if(M.depthBuffer&&M.resolveDepthBuffer===!1&&c){let g=M.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT;i.invalidateFramebuffer(i.DRAW_FRAMEBUFFER,[g])}}}function nt(M){return Math.min(s.maxSamples,M.samples)}function xe(M){let g=n.get(M);return M.samples>0&&e.has("WEBGL_multisampled_render_to_texture")===!0&&g.__useRenderToTexture!==!1}function ot(M){let g=a.render.frame;h.get(M)!==g&&(h.set(M,g),M.update())}function be(M,g){let U=M.colorSpace,W=M.format,J=M.type;return M.isCompressedTexture===!0||M.isVideoTexture===!0||U!==ri&&U!==Cn&&(Xe.getTransfer(U)===Je?(W!==Tt||J!==fn)&&Ie("WebGLTextures: sRGB encoded textures have to use RGBAFormat and UnsignedByteType."):Be("WebGLTextures: Unsupported texture color space:",U)),g}function Le(M){return typeof HTMLImageElement<"u"&&M instanceof HTMLImageElement?(l.width=M.naturalWidth||M.width,l.height=M.naturalHeight||M.height):typeof VideoFrame<"u"&&M instanceof VideoFrame?(l.width=M.displayWidth,l.height=M.displayHeight):(l.width=M.width,l.height=M.height),l}this.allocateTextureUnit=k,this.resetTextureUnits=z,this.setTexture2D=Z,this.setTexture2DArray=q,this.setTexture3D=ne,this.setTextureCube=G,this.rebindTextures=vt,this.setupRenderTarget=Oe,this.updateRenderTargetMipmap=at,this.updateMultisampleRenderTarget=ke,this.setupDepthRenderbuffer=ze,this.setupFrameBufferTexture=fe,this.useMultisampledRTT=xe}function Kd(i,e){function t(n,s=Cn){let r,a=Xe.getTransfer(s);if(n===fn)return i.UNSIGNED_BYTE;if(n===Vr)return i.UNSIGNED_SHORT_4_4_4_4;if(n===kr)return i.UNSIGNED_SHORT_5_5_5_1;if(n===Mo)return i.UNSIGNED_INT_5_9_9_9_REV;if(n===So)return i.UNSIGNED_INT_10F_11F_11F_REV;if(n===yo)return i.BYTE;if(n===bo)return i.SHORT;if(n===Yi)return i.UNSIGNED_SHORT;if(n===zr)return i.INT;if(n===Yn)return i.UNSIGNED_INT;if(n===Ot)return i.FLOAT;if(n===ui)return i.HALF_FLOAT;if(n===To)return i.ALPHA;if(n===wo)return i.RGB;if(n===Tt)return i.RGBA;if(n===Oi)return i.DEPTH_COMPONENT;if(n===Ji)return i.DEPTH_STENCIL;if(n===Ao)return i.RED;if(n===Gr)return i.RED_INTEGER;if(n===Hr)return i.RG;if(n===Wr)return i.RG_INTEGER;if(n===Xr)return i.RGBA_INTEGER;if(n===ws||n===As||n===Es||n===Cs)if(a===Je)if(r=e.get("WEBGL_compressed_texture_s3tc_srgb"),r!==null){if(n===ws)return r.COMPRESSED_SRGB_S3TC_DXT1_EXT;if(n===As)return r.COMPRESSED_SRGB_ALPHA_S3TC_DXT1_EXT;if(n===Es)return r.COMPRESSED_SRGB_ALPHA_S3TC_DXT3_EXT;if(n===Cs)return r.COMPRESSED_SRGB_ALPHA_S3TC_DXT5_EXT}else return null;else if(r=e.get("WEBGL_compressed_texture_s3tc"),r!==null){if(n===ws)return r.COMPRESSED_RGB_S3TC_DXT1_EXT;if(n===As)return r.COMPRESSED_RGBA_S3TC_DXT1_EXT;if(n===Es)return r.COMPRESSED_RGBA_S3TC_DXT3_EXT;if(n===Cs)return r.COMPRESSED_RGBA_S3TC_DXT5_EXT}else return null;if(n===qr||n===Yr||n===Zr||n===Jr)if(r=e.get("WEBGL_compressed_texture_pvrtc"),r!==null){if(n===qr)return r.COMPRESSED_RGB_PVRTC_4BPPV1_IMG;if(n===Yr)return r.COMPRESSED_RGB_PVRTC_2BPPV1_IMG;if(n===Zr)return r.COMPRESSED_RGBA_PVRTC_4BPPV1_IMG;if(n===Jr)return r.COMPRESSED_RGBA_PVRTC_2BPPV1_IMG}else return null;if(n===$r||n===Kr||n===Qr)if(r=e.get("WEBGL_compressed_texture_etc"),r!==null){if(n===$r||n===Kr)return a===Je?r.COMPRESSED_SRGB8_ETC2:r.COMPRESSED_RGB8_ETC2;if(n===Qr)return a===Je?r.COMPRESSED_SRGB8_ALPHA8_ETC2_EAC:r.COMPRESSED_RGBA8_ETC2_EAC}else return null;if(n===jr||n===ea||n===ta||n===na||n===ia||n===sa||n===ra||n===aa||n===oa||n===ca||n===la||n===ha||n===ua||n===da)if(r=e.get("WEBGL_compressed_texture_astc"),r!==null){if(n===jr)return a===Je?r.COMPRESSED_SRGB8_ALPHA8_ASTC_4x4_KHR:r.COMPRESSED_RGBA_ASTC_4x4_KHR;if(n===ea)return a===Je?r.COMPRESSED_SRGB8_ALPHA8_ASTC_5x4_KHR:r.COMPRESSED_RGBA_ASTC_5x4_KHR;if(n===ta)return a===Je?r.COMPRESSED_SRGB8_ALPHA8_ASTC_5x5_KHR:r.COMPRESSED_RGBA_ASTC_5x5_KHR;if(n===na)return a===Je?r.COMPRESSED_SRGB8_ALPHA8_ASTC_6x5_KHR:r.COMPRESSED_RGBA_ASTC_6x5_KHR;if(n===ia)return a===Je?r.COMPRESSED_SRGB8_ALPHA8_ASTC_6x6_KHR:r.COMPRESSED_RGBA_ASTC_6x6_KHR;if(n===sa)return a===Je?r.COMPRESSED_SRGB8_ALPHA8_ASTC_8x5_KHR:r.COMPRESSED_RGBA_ASTC_8x5_KHR;if(n===ra)return a===Je?r.COMPRESSED_SRGB8_ALPHA8_ASTC_8x6_KHR:r.COMPRESSED_RGBA_ASTC_8x6_KHR;if(n===aa)return a===Je?r.COMPRESSED_SRGB8_ALPHA8_ASTC_8x8_KHR:r.COMPRESSED_RGBA_ASTC_8x8_KHR;if(n===oa)return a===Je?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x5_KHR:r.COMPRESSED_RGBA_ASTC_10x5_KHR;if(n===ca)return a===Je?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x6_KHR:r.COMPRESSED_RGBA_ASTC_10x6_KHR;if(n===la)return a===Je?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x8_KHR:r.COMPRESSED_RGBA_ASTC_10x8_KHR;if(n===ha)return a===Je?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x10_KHR:r.COMPRESSED_RGBA_ASTC_10x10_KHR;if(n===ua)return a===Je?r.COMPRESSED_SRGB8_ALPHA8_ASTC_12x10_KHR:r.COMPRESSED_RGBA_ASTC_12x10_KHR;if(n===da)return a===Je?r.COMPRESSED_SRGB8_ALPHA8_ASTC_12x12_KHR:r.COMPRESSED_RGBA_ASTC_12x12_KHR}else return null;if(n===fa||n===pa||n===ma)if(r=e.get("EXT_texture_compression_bptc"),r!==null){if(n===fa)return a===Je?r.COMPRESSED_SRGB_ALPHA_BPTC_UNORM_EXT:r.COMPRESSED_RGBA_BPTC_UNORM_EXT;if(n===pa)return r.COMPRESSED_RGB_BPTC_SIGNED_FLOAT_EXT;if(n===ma)return r.COMPRESSED_RGB_BPTC_UNSIGNED_FLOAT_EXT}else return null;if(n===xa||n===ga||n===_a||n===va)if(r=e.get("EXT_texture_compression_rgtc"),r!==null){if(n===xa)return r.COMPRESSED_RED_RGTC1_EXT;if(n===ga)return r.COMPRESSED_SIGNED_RED_RGTC1_EXT;if(n===_a)return r.COMPRESSED_RED_GREEN_RGTC2_EXT;if(n===va)return r.COMPRESSED_SIGNED_RED_GREEN_RGTC2_EXT}else return null;return n===Zi?i.UNSIGNED_INT_24_8:i[n]!==void 0?i[n]:null}return{convert:t}}var Qd=`
void main() {

	gl_Position = vec4( position, 1.0 );

}`,jd=`
uniform sampler2DArray depthColor;
uniform float depthWidth;
uniform float depthHeight;

void main() {

	vec2 coord = vec2( gl_FragCoord.x / depthWidth, gl_FragCoord.y / depthHeight );

	if ( coord.x >= 1.0 ) {

		gl_FragDepth = texture( depthColor, vec3( coord.x - 1.0, coord.y, 1 ) ).r;

	} else {

		gl_FragDepth = texture( depthColor, vec3( coord.x, coord.y, 0 ) ).r;

	}

}`,Yo=class{constructor(){this.texture=null,this.mesh=null,this.depthNear=0,this.depthFar=0}init(e,t){if(this.texture===null){let n=new ys(e.texture);(e.depthNear!==t.depthNear||e.depthFar!==t.depthFar)&&(this.depthNear=e.depthNear,this.depthFar=e.depthFar),this.texture=n}}getMesh(e){if(this.texture!==null&&this.mesh===null){let t=e.cameras[0].viewport,n=new _t({vertexShader:Qd,fragmentShader:jd,uniforms:{depthColor:{value:this.texture},depthWidth:{value:t.z},depthHeight:{value:t.w}}});this.mesh=new yt(new An(20,20),n)}return this.mesh}reset(){this.texture=null,this.mesh=null}getDepthTexture(){return this.texture}},Zo=class extends Tn{constructor(e,t){super();let n=this,s=null,r=1,a=null,o="local-floor",c=1,l=null,h=null,u=null,f=null,p=null,x=null,_=typeof XRWebGLBinding<"u",m=new Yo,d={},w=t.getContextAttributes(),T=null,A=null,R=[],S=[],I=new Ye,B=null,b=new Nt;b.viewport=new it;let y=new Nt;y.viewport=new it;let P=[b,y],z=new Cr,k=null,H=null;this.cameraAutoUpdate=!0,this.enabled=!1,this.isPresenting=!1,this.getController=function(X){let $=R[X];return $===void 0&&($=new Wi,R[X]=$),$.getTargetRaySpace()},this.getControllerGrip=function(X){let $=R[X];return $===void 0&&($=new Wi,R[X]=$),$.getGripSpace()},this.getHand=function(X){let $=R[X];return $===void 0&&($=new Wi,R[X]=$),$.getHandSpace()};function Z(X){let $=S.indexOf(X.inputSource);if($===-1)return;let fe=R[$];fe!==void 0&&(fe.update(X.inputSource,X.frame,l||a),fe.dispatchEvent({type:X.type,data:X.inputSource}))}function q(){s.removeEventListener("select",Z),s.removeEventListener("selectstart",Z),s.removeEventListener("selectend",Z),s.removeEventListener("squeeze",Z),s.removeEventListener("squeezestart",Z),s.removeEventListener("squeezeend",Z),s.removeEventListener("end",q),s.removeEventListener("inputsourceschange",ne);for(let X=0;X<R.length;X++){let $=S[X];$!==null&&(S[X]=null,R[X].disconnect($))}k=null,H=null,m.reset();for(let X in d)delete d[X];e.setRenderTarget(T),p=null,f=null,u=null,s=null,A=null,tt.stop(),n.isPresenting=!1,e.setPixelRatio(B),e.setSize(I.width,I.height,!1),n.dispatchEvent({type:"sessionend"})}this.setFramebufferScaleFactor=function(X){r=X,n.isPresenting===!0&&Ie("WebXRManager: Cannot change framebuffer scale while presenting.")},this.setReferenceSpaceType=function(X){o=X,n.isPresenting===!0&&Ie("WebXRManager: Cannot change reference space type while presenting.")},this.getReferenceSpace=function(){return l||a},this.setReferenceSpace=function(X){l=X},this.getBaseLayer=function(){return f!==null?f:p},this.getBinding=function(){return u===null&&_&&(u=new XRWebGLBinding(s,t)),u},this.getFrame=function(){return x},this.getSession=function(){return s},this.setSession=async function(X){if(s=X,s!==null){if(T=e.getRenderTarget(),s.addEventListener("select",Z),s.addEventListener("selectstart",Z),s.addEventListener("selectend",Z),s.addEventListener("squeeze",Z),s.addEventListener("squeezestart",Z),s.addEventListener("squeezeend",Z),s.addEventListener("end",q),s.addEventListener("inputsourceschange",ne),w.xrCompatible!==!0&&await t.makeXRCompatible(),B=e.getPixelRatio(),e.getSize(I),_&&"createProjectionLayer"in XRWebGLBinding.prototype){let fe=null,De=null,ve=null;w.depth&&(ve=w.stencil?t.DEPTH24_STENCIL8:t.DEPTH_COMPONENT24,fe=w.stencil?Ji:Oi,De=w.stencil?Zi:Yn);let ze={colorFormat:t.RGBA8,depthFormat:ve,scaleFactor:r};u=this.getBinding(),f=u.createProjectionLayer(ze),s.updateRenderState({layers:[f]}),e.setPixelRatio(1),e.setSize(f.textureWidth,f.textureHeight,!1),A=new on(f.textureWidth,f.textureHeight,{format:Tt,type:fn,depthTexture:new vs(f.textureWidth,f.textureHeight,De,void 0,void 0,void 0,void 0,void 0,void 0,fe),stencilBuffer:w.stencil,colorSpace:e.outputColorSpace,samples:w.antialias?4:0,resolveDepthBuffer:f.ignoreDepthValues===!1,resolveStencilBuffer:f.ignoreDepthValues===!1})}else{let fe={antialias:w.antialias,alpha:!0,depth:w.depth,stencil:w.stencil,framebufferScaleFactor:r};p=new XRWebGLLayer(s,t,fe),s.updateRenderState({baseLayer:p}),e.setPixelRatio(1),e.setSize(p.framebufferWidth,p.framebufferHeight,!1),A=new on(p.framebufferWidth,p.framebufferHeight,{format:Tt,type:fn,colorSpace:e.outputColorSpace,stencilBuffer:w.stencil,resolveDepthBuffer:p.ignoreDepthValues===!1,resolveStencilBuffer:p.ignoreDepthValues===!1})}A.isXRRenderTarget=!0,this.setFoveation(c),l=null,a=await s.requestReferenceSpace(o),tt.setContext(s),tt.start(),n.isPresenting=!0,n.dispatchEvent({type:"sessionstart"})}},this.getEnvironmentBlendMode=function(){if(s!==null)return s.environmentBlendMode},this.getDepthTexture=function(){return m.getDepthTexture()};function ne(X){for(let $=0;$<X.removed.length;$++){let fe=X.removed[$],De=S.indexOf(fe);De>=0&&(S[De]=null,R[De].disconnect(fe))}for(let $=0;$<X.added.length;$++){let fe=X.added[$],De=S.indexOf(fe);if(De===-1){for(let ze=0;ze<R.length;ze++)if(ze>=S.length){S.push(fe),De=ze;break}else if(S[ze]===null){S[ze]=fe,De=ze;break}if(De===-1)break}let ve=R[De];ve&&ve.connect(fe)}}let G=new F,te=new F;function re(X,$,fe){G.setFromMatrixPosition($.matrixWorld),te.setFromMatrixPosition(fe.matrixWorld);let De=G.distanceTo(te),ve=$.projectionMatrix.elements,ze=fe.projectionMatrix.elements,vt=ve[14]/(ve[10]-1),Oe=ve[14]/(ve[10]+1),at=(ve[9]+1)/ve[5],E=(ve[9]-1)/ve[5],Ve=(ve[8]-1)/ve[0],ke=(ze[8]+1)/ze[0],nt=vt*Ve,xe=vt*ke,ot=De/(-Ve+ke),be=ot*-Ve;if($.matrixWorld.decompose(X.position,X.quaternion,X.scale),X.translateX(be),X.translateZ(ot),X.matrixWorld.compose(X.position,X.quaternion,X.scale),X.matrixWorldInverse.copy(X.matrixWorld).invert(),ve[10]===-1)X.projectionMatrix.copy($.projectionMatrix),X.projectionMatrixInverse.copy($.projectionMatrixInverse);else{let Le=vt+ot,M=Oe+ot,g=nt-be,U=xe+(De-be),W=at*Oe/M*Le,J=E*Oe/M*Le;X.projectionMatrix.makePerspective(g,U,W,J,Le,M),X.projectionMatrixInverse.copy(X.projectionMatrix).invert()}}function Me(X,$){$===null?X.matrixWorld.copy(X.matrix):X.matrixWorld.multiplyMatrices($.matrixWorld,X.matrix),X.matrixWorldInverse.copy(X.matrixWorld).invert()}this.updateCamera=function(X){if(s===null)return;let $=X.near,fe=X.far;m.texture!==null&&(m.depthNear>0&&($=m.depthNear),m.depthFar>0&&(fe=m.depthFar)),z.near=y.near=b.near=$,z.far=y.far=b.far=fe,(k!==z.near||H!==z.far)&&(s.updateRenderState({depthNear:z.near,depthFar:z.far}),k=z.near,H=z.far),z.layers.mask=X.layers.mask|6,b.layers.mask=z.layers.mask&3,y.layers.mask=z.layers.mask&5;let De=X.parent,ve=z.cameras;Me(z,De);for(let ze=0;ze<ve.length;ze++)Me(ve[ze],De);ve.length===2?re(z,b,y):z.projectionMatrix.copy(b.projectionMatrix),We(X,z,De)};function We(X,$,fe){fe===null?X.matrix.copy($.matrixWorld):(X.matrix.copy(fe.matrixWorld),X.matrix.invert(),X.matrix.multiply($.matrixWorld)),X.matrix.decompose(X.position,X.quaternion,X.scale),X.updateMatrixWorld(!0),X.projectionMatrix.copy($.projectionMatrix),X.projectionMatrixInverse.copy($.projectionMatrixInverse),X.isPerspectiveCamera&&(X.fov=ki*2*Math.atan(1/X.projectionMatrix.elements[5]),X.zoom=1)}this.getCamera=function(){return z},this.getFoveation=function(){if(!(f===null&&p===null))return c},this.setFoveation=function(X){c=X,f!==null&&(f.fixedFoveation=X),p!==null&&p.fixedFoveation!==void 0&&(p.fixedFoveation=X)},this.hasDepthSensing=function(){return m.texture!==null},this.getDepthSensingMesh=function(){return m.getMesh(z)},this.getCameraTexture=function(X){return d[X]};let $e=null;function et(X,$){if(h=$.getViewerPose(l||a),x=$,h!==null){let fe=h.views;p!==null&&(e.setRenderTargetFramebuffer(A,p.framebuffer),e.setRenderTarget(A));let De=!1;fe.length!==z.cameras.length&&(z.cameras.length=0,De=!0);for(let Oe=0;Oe<fe.length;Oe++){let at=fe[Oe],E=null;if(p!==null)E=p.getViewport(at);else{let ke=u.getViewSubImage(f,at);E=ke.viewport,Oe===0&&(e.setRenderTargetTextures(A,ke.colorTexture,ke.depthStencilTexture),e.setRenderTarget(A))}let Ve=P[Oe];Ve===void 0&&(Ve=new Nt,Ve.layers.enable(Oe),Ve.viewport=new it,P[Oe]=Ve),Ve.matrix.fromArray(at.transform.matrix),Ve.matrix.decompose(Ve.position,Ve.quaternion,Ve.scale),Ve.projectionMatrix.fromArray(at.projectionMatrix),Ve.projectionMatrixInverse.copy(Ve.projectionMatrix).invert(),Ve.viewport.set(E.x,E.y,E.width,E.height),Oe===0&&(z.matrix.copy(Ve.matrix),z.matrix.decompose(z.position,z.quaternion,z.scale)),De===!0&&z.cameras.push(Ve)}let ve=s.enabledFeatures;if(ve&&ve.includes("depth-sensing")&&s.depthUsage=="gpu-optimized"&&_){u=n.getBinding();let Oe=u.getDepthInformation(fe[0]);Oe&&Oe.isValid&&Oe.texture&&m.init(Oe,s.renderState)}if(ve&&ve.includes("camera-access")&&_){e.state.unbindTexture(),u=n.getBinding();for(let Oe=0;Oe<fe.length;Oe++){let at=fe[Oe].camera;if(at){let E=d[at];E||(E=new ys,d[at]=E);let Ve=u.getCameraImage(at);E.sourceTexture=Ve}}}}for(let fe=0;fe<R.length;fe++){let De=S[fe],ve=R[fe];De!==null&&ve!==void 0&&ve.update(De,$,l||a)}$e&&$e(X,$),$.detectedPlanes&&n.dispatchEvent({type:"planesdetected",data:$}),x=null}let tt=new Zc;tt.setAnimationLoop(et),this.setAnimationLoop=function(X){$e=X},this.dispose=function(){}}},pi=new ln,ef=new ht;function tf(i,e){function t(m,d){m.matrixAutoUpdate===!0&&m.updateMatrix(),d.value.copy(m.matrix)}function n(m,d){d.color.getRGB(m.fogColor.value,Lo(i)),d.isFog?(m.fogNear.value=d.near,m.fogFar.value=d.far):d.isFogExp2&&(m.fogDensity.value=d.density)}function s(m,d,w,T,A){d.isMeshBasicMaterial||d.isMeshLambertMaterial?r(m,d):d.isMeshToonMaterial?(r(m,d),u(m,d)):d.isMeshPhongMaterial?(r(m,d),h(m,d)):d.isMeshStandardMaterial?(r(m,d),f(m,d),d.isMeshPhysicalMaterial&&p(m,d,A)):d.isMeshMatcapMaterial?(r(m,d),x(m,d)):d.isMeshDepthMaterial?r(m,d):d.isMeshDistanceMaterial?(r(m,d),_(m,d)):d.isMeshNormalMaterial?r(m,d):d.isLineBasicMaterial?(a(m,d),d.isLineDashedMaterial&&o(m,d)):d.isPointsMaterial?c(m,d,w,T):d.isSpriteMaterial?l(m,d):d.isShadowMaterial?(m.color.value.copy(d.color),m.opacity.value=d.opacity):d.isShaderMaterial&&(d.uniformsNeedUpdate=!1)}function r(m,d){m.opacity.value=d.opacity,d.color&&m.diffuse.value.copy(d.color),d.emissive&&m.emissive.value.copy(d.emissive).multiplyScalar(d.emissiveIntensity),d.map&&(m.map.value=d.map,t(d.map,m.mapTransform)),d.alphaMap&&(m.alphaMap.value=d.alphaMap,t(d.alphaMap,m.alphaMapTransform)),d.bumpMap&&(m.bumpMap.value=d.bumpMap,t(d.bumpMap,m.bumpMapTransform),m.bumpScale.value=d.bumpScale,d.side===Lt&&(m.bumpScale.value*=-1)),d.normalMap&&(m.normalMap.value=d.normalMap,t(d.normalMap,m.normalMapTransform),m.normalScale.value.copy(d.normalScale),d.side===Lt&&m.normalScale.value.negate()),d.displacementMap&&(m.displacementMap.value=d.displacementMap,t(d.displacementMap,m.displacementMapTransform),m.displacementScale.value=d.displacementScale,m.displacementBias.value=d.displacementBias),d.emissiveMap&&(m.emissiveMap.value=d.emissiveMap,t(d.emissiveMap,m.emissiveMapTransform)),d.specularMap&&(m.specularMap.value=d.specularMap,t(d.specularMap,m.specularMapTransform)),d.alphaTest>0&&(m.alphaTest.value=d.alphaTest);let w=e.get(d),T=w.envMap,A=w.envMapRotation;T&&(m.envMap.value=T,pi.copy(A),pi.x*=-1,pi.y*=-1,pi.z*=-1,T.isCubeTexture&&T.isRenderTargetTexture===!1&&(pi.y*=-1,pi.z*=-1),m.envMapRotation.value.setFromMatrix4(ef.makeRotationFromEuler(pi)),m.flipEnvMap.value=T.isCubeTexture&&T.isRenderTargetTexture===!1?-1:1,m.reflectivity.value=d.reflectivity,m.ior.value=d.ior,m.refractionRatio.value=d.refractionRatio),d.lightMap&&(m.lightMap.value=d.lightMap,m.lightMapIntensity.value=d.lightMapIntensity,t(d.lightMap,m.lightMapTransform)),d.aoMap&&(m.aoMap.value=d.aoMap,m.aoMapIntensity.value=d.aoMapIntensity,t(d.aoMap,m.aoMapTransform))}function a(m,d){m.diffuse.value.copy(d.color),m.opacity.value=d.opacity,d.map&&(m.map.value=d.map,t(d.map,m.mapTransform))}function o(m,d){m.dashSize.value=d.dashSize,m.totalSize.value=d.dashSize+d.gapSize,m.scale.value=d.scale}function c(m,d,w,T){m.diffuse.value.copy(d.color),m.opacity.value=d.opacity,m.size.value=d.size*w,m.scale.value=T*.5,d.map&&(m.map.value=d.map,t(d.map,m.uvTransform)),d.alphaMap&&(m.alphaMap.value=d.alphaMap,t(d.alphaMap,m.alphaMapTransform)),d.alphaTest>0&&(m.alphaTest.value=d.alphaTest)}function l(m,d){m.diffuse.value.copy(d.color),m.opacity.value=d.opacity,m.rotation.value=d.rotation,d.map&&(m.map.value=d.map,t(d.map,m.mapTransform)),d.alphaMap&&(m.alphaMap.value=d.alphaMap,t(d.alphaMap,m.alphaMapTransform)),d.alphaTest>0&&(m.alphaTest.value=d.alphaTest)}function h(m,d){m.specular.value.copy(d.specular),m.shininess.value=Math.max(d.shininess,1e-4)}function u(m,d){d.gradientMap&&(m.gradientMap.value=d.gradientMap)}function f(m,d){m.metalness.value=d.metalness,d.metalnessMap&&(m.metalnessMap.value=d.metalnessMap,t(d.metalnessMap,m.metalnessMapTransform)),m.roughness.value=d.roughness,d.roughnessMap&&(m.roughnessMap.value=d.roughnessMap,t(d.roughnessMap,m.roughnessMapTransform)),d.envMap&&(m.envMapIntensity.value=d.envMapIntensity)}function p(m,d,w){m.ior.value=d.ior,d.sheen>0&&(m.sheenColor.value.copy(d.sheenColor).multiplyScalar(d.sheen),m.sheenRoughness.value=d.sheenRoughness,d.sheenColorMap&&(m.sheenColorMap.value=d.sheenColorMap,t(d.sheenColorMap,m.sheenColorMapTransform)),d.sheenRoughnessMap&&(m.sheenRoughnessMap.value=d.sheenRoughnessMap,t(d.sheenRoughnessMap,m.sheenRoughnessMapTransform))),d.clearcoat>0&&(m.clearcoat.value=d.clearcoat,m.clearcoatRoughness.value=d.clearcoatRoughness,d.clearcoatMap&&(m.clearcoatMap.value=d.clearcoatMap,t(d.clearcoatMap,m.clearcoatMapTransform)),d.clearcoatRoughnessMap&&(m.clearcoatRoughnessMap.value=d.clearcoatRoughnessMap,t(d.clearcoatRoughnessMap,m.clearcoatRoughnessMapTransform)),d.clearcoatNormalMap&&(m.clearcoatNormalMap.value=d.clearcoatNormalMap,t(d.clearcoatNormalMap,m.clearcoatNormalMapTransform),m.clearcoatNormalScale.value.copy(d.clearcoatNormalScale),d.side===Lt&&m.clearcoatNormalScale.value.negate())),d.dispersion>0&&(m.dispersion.value=d.dispersion),d.iridescence>0&&(m.iridescence.value=d.iridescence,m.iridescenceIOR.value=d.iridescenceIOR,m.iridescenceThicknessMinimum.value=d.iridescenceThicknessRange[0],m.iridescenceThicknessMaximum.value=d.iridescenceThicknessRange[1],d.iridescenceMap&&(m.iridescenceMap.value=d.iridescenceMap,t(d.iridescenceMap,m.iridescenceMapTransform)),d.iridescenceThicknessMap&&(m.iridescenceThicknessMap.value=d.iridescenceThicknessMap,t(d.iridescenceThicknessMap,m.iridescenceThicknessMapTransform))),d.transmission>0&&(m.transmission.value=d.transmission,m.transmissionSamplerMap.value=w.texture,m.transmissionSamplerSize.value.set(w.width,w.height),d.transmissionMap&&(m.transmissionMap.value=d.transmissionMap,t(d.transmissionMap,m.transmissionMapTransform)),m.thickness.value=d.thickness,d.thicknessMap&&(m.thicknessMap.value=d.thicknessMap,t(d.thicknessMap,m.thicknessMapTransform)),m.attenuationDistance.value=d.attenuationDistance,m.attenuationColor.value.copy(d.attenuationColor)),d.anisotropy>0&&(m.anisotropyVector.value.set(d.anisotropy*Math.cos(d.anisotropyRotation),d.anisotropy*Math.sin(d.anisotropyRotation)),d.anisotropyMap&&(m.anisotropyMap.value=d.anisotropyMap,t(d.anisotropyMap,m.anisotropyMapTransform))),m.specularIntensity.value=d.specularIntensity,m.specularColor.value.copy(d.specularColor),d.specularColorMap&&(m.specularColorMap.value=d.specularColorMap,t(d.specularColorMap,m.specularColorMapTransform)),d.specularIntensityMap&&(m.specularIntensityMap.value=d.specularIntensityMap,t(d.specularIntensityMap,m.specularIntensityMapTransform))}function x(m,d){d.matcap&&(m.matcap.value=d.matcap)}function _(m,d){let w=e.get(d).light;m.referencePosition.value.setFromMatrixPosition(w.matrixWorld),m.nearDistance.value=w.shadow.camera.near,m.farDistance.value=w.shadow.camera.far}return{refreshFogUniforms:n,refreshMaterialUniforms:s}}function nf(i,e,t,n){let s={},r={},a=[],o=i.getParameter(i.MAX_UNIFORM_BUFFER_BINDINGS);function c(w,T){let A=T.program;n.uniformBlockBinding(w,A)}function l(w,T){let A=s[w.id];A===void 0&&(x(w),A=h(w),s[w.id]=A,w.addEventListener("dispose",m));let R=T.program;n.updateUBOMapping(w,R);let S=e.render.frame;r[w.id]!==S&&(f(w),r[w.id]=S)}function h(w){let T=u();w.__bindingPointIndex=T;let A=i.createBuffer(),R=w.__size,S=w.usage;return i.bindBuffer(i.UNIFORM_BUFFER,A),i.bufferData(i.UNIFORM_BUFFER,R,S),i.bindBuffer(i.UNIFORM_BUFFER,null),i.bindBufferBase(i.UNIFORM_BUFFER,T,A),A}function u(){for(let w=0;w<o;w++)if(a.indexOf(w)===-1)return a.push(w),w;return Be("WebGLRenderer: Maximum number of simultaneously usable uniforms groups reached."),0}function f(w){let T=s[w.id],A=w.uniforms,R=w.__cache;i.bindBuffer(i.UNIFORM_BUFFER,T);for(let S=0,I=A.length;S<I;S++){let B=Array.isArray(A[S])?A[S]:[A[S]];for(let b=0,y=B.length;b<y;b++){let P=B[b];if(p(P,S,b,R)===!0){let z=P.__offset,k=Array.isArray(P.value)?P.value:[P.value],H=0;for(let Z=0;Z<k.length;Z++){let q=k[Z],ne=_(q);typeof q=="number"||typeof q=="boolean"?(P.__data[0]=q,i.bufferSubData(i.UNIFORM_BUFFER,z+H,P.__data)):q.isMatrix3?(P.__data[0]=q.elements[0],P.__data[1]=q.elements[1],P.__data[2]=q.elements[2],P.__data[3]=0,P.__data[4]=q.elements[3],P.__data[5]=q.elements[4],P.__data[6]=q.elements[5],P.__data[7]=0,P.__data[8]=q.elements[6],P.__data[9]=q.elements[7],P.__data[10]=q.elements[8],P.__data[11]=0):(q.toArray(P.__data,H),H+=ne.storage/Float32Array.BYTES_PER_ELEMENT)}i.bufferSubData(i.UNIFORM_BUFFER,z,P.__data)}}}i.bindBuffer(i.UNIFORM_BUFFER,null)}function p(w,T,A,R){let S=w.value,I=T+"_"+A;if(R[I]===void 0)return typeof S=="number"||typeof S=="boolean"?R[I]=S:R[I]=S.clone(),!0;{let B=R[I];if(typeof S=="number"||typeof S=="boolean"){if(B!==S)return R[I]=S,!0}else if(B.equals(S)===!1)return B.copy(S),!0}return!1}function x(w){let T=w.uniforms,A=0,R=16;for(let I=0,B=T.length;I<B;I++){let b=Array.isArray(T[I])?T[I]:[T[I]];for(let y=0,P=b.length;y<P;y++){let z=b[y],k=Array.isArray(z.value)?z.value:[z.value];for(let H=0,Z=k.length;H<Z;H++){let q=k[H],ne=_(q),G=A%R,te=G%ne.boundary,re=G+te;A+=te,re!==0&&R-re<ne.storage&&(A+=R-re),z.__data=new Float32Array(ne.storage/Float32Array.BYTES_PER_ELEMENT),z.__offset=A,A+=ne.storage}}}let S=A%R;return S>0&&(A+=R-S),w.__size=A,w.__cache={},this}function _(w){let T={boundary:0,storage:0};return typeof w=="number"||typeof w=="boolean"?(T.boundary=4,T.storage=4):w.isVector2?(T.boundary=8,T.storage=8):w.isVector3||w.isColor?(T.boundary=16,T.storage=12):w.isVector4?(T.boundary=16,T.storage=16):w.isMatrix3?(T.boundary=48,T.storage=48):w.isMatrix4?(T.boundary=64,T.storage=64):w.isTexture?Ie("WebGLRenderer: Texture samplers can not be part of an uniforms group."):Ie("WebGLRenderer: Unsupported uniform value type.",w),T}function m(w){let T=w.target;T.removeEventListener("dispose",m);let A=a.indexOf(T.__bindingPointIndex);a.splice(A,1),i.deleteBuffer(s[T.id]),delete s[T.id],delete r[T.id]}function d(){for(let w in s)i.deleteBuffer(s[w]);a=[],s={},r={}}return{bind:c,update:l,dispose:d}}var sf=new Uint16Array([11481,15204,11534,15171,11808,15015,12385,14843,12894,14716,13396,14600,13693,14483,13976,14366,14237,14171,14405,13961,14511,13770,14605,13598,14687,13444,14760,13305,14822,13066,14876,12857,14923,12675,14963,12517,14997,12379,15025,12230,15049,12023,15070,11843,15086,11687,15100,11551,15111,11433,15120,11330,15127,11217,15132,11060,15135,10922,15138,10801,15139,10695,15139,10600,13012,14923,13020,14917,13064,14886,13176,14800,13349,14666,13513,14526,13724,14398,13960,14230,14200,14020,14383,13827,14488,13651,14583,13491,14667,13348,14740,13132,14803,12908,14856,12713,14901,12542,14938,12394,14968,12241,14992,12017,15010,11822,15024,11654,15034,11507,15041,11380,15044,11269,15044,11081,15042,10913,15037,10764,15031,10635,15023,10520,15014,10419,15003,10330,13657,14676,13658,14673,13670,14660,13698,14622,13750,14547,13834,14442,13956,14317,14112,14093,14291,13889,14407,13704,14499,13538,14586,13389,14664,13201,14733,12966,14792,12758,14842,12577,14882,12418,14915,12272,14940,12033,14959,11826,14972,11646,14980,11490,14983,11355,14983,11212,14979,11008,14971,10830,14961,10675,14950,10540,14936,10420,14923,10315,14909,10204,14894,10041,14089,14460,14090,14459,14096,14452,14112,14431,14141,14388,14186,14305,14252,14130,14341,13941,14399,13756,14467,13585,14539,13430,14610,13272,14677,13026,14737,12808,14790,12617,14833,12449,14869,12303,14896,12065,14916,11845,14929,11655,14937,11490,14939,11347,14936,11184,14930,10970,14921,10783,14912,10621,14900,10480,14885,10356,14867,10247,14848,10062,14827,9894,14805,9745,14400,14208,14400,14206,14402,14198,14406,14174,14415,14122,14427,14035,14444,13913,14469,13767,14504,13613,14548,13463,14598,13324,14651,13082,14704,12858,14752,12658,14795,12483,14831,12330,14860,12106,14881,11875,14895,11675,14903,11501,14905,11351,14903,11178,14900,10953,14892,10757,14880,10589,14865,10442,14847,10313,14827,10162,14805,9965,14782,9792,14757,9642,14731,9507,14562,13883,14562,13883,14563,13877,14566,13862,14570,13830,14576,13773,14584,13689,14595,13582,14613,13461,14637,13336,14668,13120,14704,12897,14741,12695,14776,12516,14808,12358,14835,12150,14856,11910,14870,11701,14878,11519,14882,11361,14884,11187,14880,10951,14871,10748,14858,10572,14842,10418,14823,10286,14801,10099,14777,9897,14751,9722,14725,9567,14696,9430,14666,9309,14702,13604,14702,13604,14702,13600,14703,13591,14705,13570,14707,13533,14709,13477,14712,13400,14718,13305,14727,13106,14743,12907,14762,12716,14784,12539,14807,12380,14827,12190,14844,11943,14855,11727,14863,11539,14870,11376,14871,11204,14868,10960,14858,10748,14845,10565,14829,10406,14809,10269,14786,10058,14761,9852,14734,9671,14705,9512,14674,9374,14641,9253,14608,9076,14821,13366,14821,13365,14821,13364,14821,13358,14821,13344,14821,13320,14819,13252,14817,13145,14815,13011,14814,12858,14817,12698,14823,12539,14832,12389,14841,12214,14850,11968,14856,11750,14861,11558,14866,11390,14867,11226,14862,10972,14853,10754,14840,10565,14823,10401,14803,10259,14780,10032,14754,9820,14725,9635,14694,9473,14661,9333,14627,9203,14593,8988,14557,8798,14923,13014,14922,13014,14922,13012,14922,13004,14920,12987,14919,12957,14915,12907,14909,12834,14902,12738,14894,12623,14888,12498,14883,12370,14880,12203,14878,11970,14875,11759,14873,11569,14874,11401,14872,11243,14865,10986,14855,10762,14842,10568,14825,10401,14804,10255,14781,10017,14754,9799,14725,9611,14692,9445,14658,9301,14623,9139,14587,8920,14548,8729,14509,8562,15008,12672,15008,12672,15008,12671,15007,12667,15005,12656,15001,12637,14997,12605,14989,12556,14978,12490,14966,12407,14953,12313,14940,12136,14927,11934,14914,11742,14903,11563,14896,11401,14889,11247,14879,10992,14866,10767,14851,10570,14833,10400,14812,10252,14789,10007,14761,9784,14731,9592,14698,9424,14663,9279,14627,9088,14588,8868,14548,8676,14508,8508,14467,8360,15080,12386,15080,12386,15079,12385,15078,12383,15076,12378,15072,12367,15066,12347,15057,12315,15045,12253,15030,12138,15012,11998,14993,11845,14972,11685,14951,11530,14935,11383,14920,11228,14904,10981,14887,10762,14870,10567,14850,10397,14827,10248,14803,9997,14774,9771,14743,9578,14710,9407,14674,9259,14637,9048,14596,8826,14555,8632,14514,8464,14471,8317,14427,8182,15139,12008,15139,12008,15138,12008,15137,12007,15135,12003,15130,11990,15124,11969,15115,11929,15102,11872,15086,11794,15064,11693,15041,11581,15013,11459,14987,11336,14966,11170,14944,10944,14921,10738,14898,10552,14875,10387,14850,10239,14824,9983,14794,9758,14762,9563,14728,9392,14692,9244,14653,9014,14611,8791,14569,8597,14526,8427,14481,8281,14436,8110,14391,7885,15188,11617,15188,11617,15187,11617,15186,11618,15183,11617,15179,11612,15173,11601,15163,11581,15150,11546,15133,11495,15110,11427,15083,11346,15051,11246,15024,11057,14996,10868,14967,10687,14938,10517,14911,10362,14882,10206,14853,9956,14821,9737,14787,9543,14752,9375,14715,9228,14675,8980,14632,8760,14589,8565,14544,8395,14498,8248,14451,8049,14404,7824,14357,7630,15228,11298,15228,11298,15227,11299,15226,11301,15223,11303,15219,11302,15213,11299,15204,11290,15191,11271,15174,11217,15150,11129,15119,11015,15087,10886,15057,10744,15024,10599,14990,10455,14957,10318,14924,10143,14891,9911,14856,9701,14820,9516,14782,9352,14744,9200,14703,8946,14659,8725,14615,8533,14568,8366,14521,8220,14472,7992,14423,7770,14374,7578,14315,7408,15260,10819,15260,10819,15259,10822,15258,10826,15256,10832,15251,10836,15246,10841,15237,10838,15225,10821,15207,10788,15183,10734,15151,10660,15120,10571,15087,10469,15049,10359,15012,10249,14974,10041,14937,9837,14900,9647,14860,9475,14820,9320,14779,9147,14736,8902,14691,8688,14646,8499,14598,8335,14549,8189,14499,7940,14448,7720,14397,7529,14347,7363,14256,7218,15285,10410,15285,10411,15285,10413,15284,10418,15282,10425,15278,10434,15272,10442,15264,10449,15252,10445,15235,10433,15210,10403,15179,10358,15149,10301,15113,10218,15073,10059,15033,9894,14991,9726,14951,9565,14909,9413,14865,9273,14822,9073,14777,8845,14730,8641,14682,8459,14633,8300,14583,8129,14531,7883,14479,7670,14426,7482,14373,7321,14305,7176,14201,6939,15305,9939,15305,9940,15305,9945,15304,9955,15302,9967,15298,9989,15293,10010,15286,10033,15274,10044,15258,10045,15233,10022,15205,9975,15174,9903,15136,9808,15095,9697,15053,9578,15009,9451,14965,9327,14918,9198,14871,8973,14825,8766,14775,8579,14725,8408,14675,8259,14622,8058,14569,7821,14515,7615,14460,7435,14405,7276,14350,7108,14256,6866,14149,6653,15321,9444,15321,9445,15321,9448,15320,9458,15317,9470,15314,9490,15310,9515,15302,9540,15292,9562,15276,9579,15251,9577,15226,9559,15195,9519,15156,9463,15116,9389,15071,9304,15025,9208,14978,9023,14927,8838,14878,8661,14827,8496,14774,8344,14722,8206,14667,7973,14612,7749,14556,7555,14499,7382,14443,7229,14385,7025,14322,6791,14210,6588,14100,6409,15333,8920,15333,8921,15332,8927,15332,8943,15329,8965,15326,9002,15322,9048,15316,9106,15307,9162,15291,9204,15267,9221,15244,9221,15212,9196,15175,9134,15133,9043,15088,8930,15040,8801,14990,8665,14938,8526,14886,8391,14830,8261,14775,8087,14719,7866,14661,7664,14603,7482,14544,7322,14485,7178,14426,6936,14367,6713,14281,6517,14166,6348,14054,6198,15341,8360,15341,8361,15341,8366,15341,8379,15339,8399,15336,8431,15332,8473,15326,8527,15318,8585,15302,8632,15281,8670,15258,8690,15227,8690,15191,8664,15149,8612,15104,8543,15055,8456,15001,8360,14948,8259,14892,8122,14834,7923,14776,7734,14716,7558,14656,7397,14595,7250,14534,7070,14472,6835,14410,6628,14350,6443,14243,6283,14125,6135,14010,5889,15348,7715,15348,7717,15348,7725,15347,7745,15345,7780,15343,7836,15339,7905,15334,8e3,15326,8103,15310,8193,15293,8239,15270,8270,15240,8287,15204,8283,15163,8260,15118,8223,15067,8143,15014,8014,14958,7873,14899,7723,14839,7573,14778,7430,14715,7293,14652,7164,14588,6931,14524,6720,14460,6531,14396,6362,14330,6210,14207,6015,14086,5781,13969,5576,15352,7114,15352,7116,15352,7128,15352,7159,15350,7195,15348,7237,15345,7299,15340,7374,15332,7457,15317,7544,15301,7633,15280,7703,15251,7754,15216,7775,15176,7767,15131,7733,15079,7670,15026,7588,14967,7492,14906,7387,14844,7278,14779,7171,14714,6965,14648,6770,14581,6587,14515,6420,14448,6269,14382,6123,14299,5881,14172,5665,14049,5477,13929,5310,15355,6329,15355,6330,15355,6339,15355,6362,15353,6410,15351,6472,15349,6572,15344,6688,15337,6835,15323,6985,15309,7142,15287,7220,15260,7277,15226,7310,15188,7326,15142,7318,15090,7285,15036,7239,14976,7177,14914,7045,14849,6892,14782,6736,14714,6581,14645,6433,14576,6293,14506,6164,14438,5946,14369,5733,14270,5540,14140,5369,14014,5216,13892,5043,15357,5483,15357,5484,15357,5496,15357,5528,15356,5597,15354,5692,15351,5835,15347,6011,15339,6195,15328,6317,15314,6446,15293,6566,15268,6668,15235,6746,15197,6796,15152,6811,15101,6790,15046,6748,14985,6673,14921,6583,14854,6479,14785,6371,14714,6259,14643,6149,14571,5946,14499,5750,14428,5567,14358,5401,14242,5250,14109,5111,13980,4870,13856,4657,15359,4555,15359,4557,15358,4573,15358,4633,15357,4715,15355,4841,15353,5061,15349,5216,15342,5391,15331,5577,15318,5770,15299,5967,15274,6150,15243,6223,15206,6280,15161,6310,15111,6317,15055,6300,14994,6262,14928,6208,14860,6141,14788,5994,14715,5838,14641,5684,14566,5529,14492,5384,14418,5247,14346,5121,14216,4892,14079,4682,13948,4496,13822,4330,15359,3498,15359,3501,15359,3520,15359,3598,15358,3719,15356,3860,15355,4137,15351,4305,15344,4563,15334,4809,15321,5116,15303,5273,15280,5418,15250,5547,15214,5653,15170,5722,15120,5761,15064,5763,15002,5733,14935,5673,14865,5597,14792,5504,14716,5400,14640,5294,14563,5185,14486,5041,14410,4841,14335,4655,14191,4482,14051,4325,13918,4183,13790,4012,15360,2282,15360,2285,15360,2306,15360,2401,15359,2547,15357,2748,15355,3103,15352,3349,15345,3675,15336,4020,15324,4272,15307,4496,15285,4716,15255,4908,15220,5086,15178,5170,15128,5214,15072,5234,15010,5231,14943,5206,14871,5166,14796,5102,14718,4971,14639,4833,14559,4687,14480,4541,14402,4401,14315,4268,14167,4142,14025,3958,13888,3747,13759,3556,15360,923,15360,925,15360,946,15360,1052,15359,1214,15357,1494,15356,1892,15352,2274,15346,2663,15338,3099,15326,3393,15309,3679,15288,3980,15260,4183,15226,4325,15185,4437,15136,4517,15080,4570,15018,4591,14950,4581,14877,4545,14800,4485,14720,4411,14638,4325,14556,4231,14475,4136,14395,3988,14297,3803,14145,3628,13999,3465,13861,3314,13729,3177,15360,263,15360,264,15360,272,15360,325,15359,407,15358,548,15356,780,15352,1144,15347,1580,15339,2099,15328,2425,15312,2795,15292,3133,15264,3329,15232,3517,15191,3689,15143,3819,15088,3923,15025,3978,14956,3999,14882,3979,14804,3931,14722,3855,14639,3756,14554,3645,14470,3529,14388,3409,14279,3289,14124,3173,13975,3055,13834,2848,13701,2658,15360,49,15360,49,15360,52,15360,75,15359,111,15358,201,15356,283,15353,519,15348,726,15340,1045,15329,1415,15314,1795,15295,2173,15269,2410,15237,2649,15197,2866,15150,3054,15095,3140,15032,3196,14963,3228,14888,3236,14808,3224,14725,3191,14639,3146,14553,3088,14466,2976,14382,2836,14262,2692,14103,2549,13952,2409,13808,2278,13674,2154,15360,4,15360,4,15360,4,15360,13,15359,33,15358,59,15357,112,15353,199,15348,302,15341,456,15331,628,15316,827,15297,1082,15272,1332,15241,1601,15202,1851,15156,2069,15101,2172,15039,2256,14970,2314,14894,2348,14813,2358,14728,2344,14640,2311,14551,2263,14463,2203,14376,2133,14247,2059,14084,1915,13930,1761,13784,1609,13648,1464,15360,0,15360,0,15360,0,15360,3,15359,18,15358,26,15357,53,15354,80,15348,97,15341,165,15332,238,15318,326,15299,427,15275,529,15245,654,15207,771,15161,885,15108,994,15046,1089,14976,1170,14900,1229,14817,1266,14731,1284,14641,1282,14550,1260,14460,1223,14370,1174,14232,1116,14066,1050,13909,981,13761,910,13623,839]),Rn=null;function rf(){return Rn===null&&(Rn=new Wn(sf,32,32,Hr,ui),Rn.minFilter=It,Rn.magFilter=It,Rn.wrapS=rn,Rn.wrapT=rn,Rn.generateMipmaps=!1,Rn.needsUpdate=!0),Rn}var Sa=class{constructor(e={}){let{canvas:t=bc(),context:n=null,depth:s=!0,stencil:r=!1,alpha:a=!1,antialias:o=!1,premultipliedAlpha:c=!0,preserveDrawingBuffer:l=!1,powerPreference:h="default",failIfMajorPerformanceCaveat:u=!1,reversedDepthBuffer:f=!1}=e;this.isWebGLRenderer=!0;let p;if(n!==null){if(typeof WebGLRenderingContext<"u"&&n instanceof WebGLRenderingContext)throw new Error("THREE.WebGLRenderer: WebGL 1 is not supported since r163.");p=n.getContextAttributes().alpha}else p=a;let x=new Set([Xr,Wr,Gr]),_=new Set([fn,Yn,Yi,Zi,Vr,kr]),m=new Uint32Array(4),d=new Int32Array(4),w=null,T=null,A=[],R=[];this.domElement=t,this.debug={checkShaderErrors:!0,onShaderError:null},this.autoClear=!0,this.autoClearColor=!0,this.autoClearDepth=!0,this.autoClearStencil=!0,this.sortObjects=!0,this.clippingPlanes=[],this.localClippingEnabled=!1,this.toneMapping=En,this.toneMappingExposure=1,this.transmissionResolutionScale=1;let S=this,I=!1;this._outputColorSpace=Rt;let B=0,b=0,y=null,P=-1,z=null,k=new it,H=new it,Z=null,q=new Ze(0),ne=0,G=t.width,te=t.height,re=1,Me=null,We=null,$e=new it(0,0,G,te),et=new it(0,0,G,te),tt=!1,X=new _s,$=!1,fe=!1,De=new ht,ve=new F,ze=new it,vt={background:null,fog:null,environment:null,overrideMaterial:null,isScene:!0},Oe=!1;function at(){return y===null?re:1}let E=n;function Ve(v,L){return t.getContext(v,L)}try{let v={alpha:!0,depth:s,stencil:r,antialias:o,premultipliedAlpha:c,preserveDrawingBuffer:l,powerPreference:h,failIfMajorPerformanceCaveat:u};if("setAttribute"in t&&t.setAttribute("data-engine",`three.js r${"181"}`),t.addEventListener("webglcontextlost",Q,!1),t.addEventListener("webglcontextrestored",Y,!1),t.addEventListener("webglcontextcreationerror",pe,!1),E===null){let L="webgl2";if(E=Ve(L,v),E===null)throw Ve(L)?new Error("Error creating WebGL context with your selected attributes."):new Error("Error creating WebGL context.")}}catch(v){throw v("WebGLRenderer: "+v.message),v}let ke,nt,xe,ot,be,Le,M,g,U,W,J,V,_e,oe,Se,ge,K,ee,Ee,we,he,Re,C,ce;function ie(){ke=new y2(E),ke.init(),Re=new Kd(E,ke),nt=new u2(E,ke,e,Re),xe=new Jd(E,ke),nt.reversedDepthBuffer&&f&&xe.buffers.depth.setReversed(!0),ot=new S2(E),be=new Fd,Le=new $d(E,ke,xe,be,nt,Re,ot),M=new f2(S),g=new v2(S),U=new E0(E),C=new l2(E,U),W=new b2(E,U,ot,C),J=new w2(E,W,U,ot),Ee=new T2(E,nt,Le),ge=new d2(be),V=new Nd(S,M,g,ke,nt,C,ge),_e=new tf(S,be),oe=new Bd,Se=new Wd(ke),ee=new c2(S,M,g,xe,J,p,c),K=new Yd(S,J,nt),ce=new nf(E,ot,nt,xe),we=new h2(E,ke,ot),he=new M2(E,ke,ot),ot.programs=V.programs,S.capabilities=nt,S.extensions=ke,S.properties=be,S.renderLists=oe,S.shadowMap=K,S.state=xe,S.info=ot}ie();let se=new Zo(S,E);this.xr=se,this.getContext=function(){return E},this.getContextAttributes=function(){return E.getContextAttributes()},this.forceContextLoss=function(){let v=ke.get("WEBGL_lose_context");v&&v.loseContext()},this.forceContextRestore=function(){let v=ke.get("WEBGL_lose_context");v&&v.restoreContext()},this.getPixelRatio=function(){return re},this.setPixelRatio=function(v){v!==void 0&&(re=v,this.setSize(G,te,!1))},this.getSize=function(v){return v.set(G,te)},this.setSize=function(v,L,N=!0){if(se.isPresenting){Ie("WebGLRenderer: Can't change size while VR device is presenting.");return}G=v,te=L,t.width=Math.floor(v*re),t.height=Math.floor(L*re),N===!0&&(t.style.width=v+"px",t.style.height=L+"px"),this.setViewport(0,0,v,L)},this.getDrawingBufferSize=function(v){return v.set(G*re,te*re).floor()},this.setDrawingBufferSize=function(v,L,N){G=v,te=L,re=N,t.width=Math.floor(v*N),t.height=Math.floor(L*N),this.setViewport(0,0,v,L)},this.getCurrentViewport=function(v){return v.copy(k)},this.getViewport=function(v){return v.copy($e)},this.setViewport=function(v,L,N,O){v.isVector4?$e.set(v.x,v.y,v.z,v.w):$e.set(v,L,N,O),xe.viewport(k.copy($e).multiplyScalar(re).round())},this.getScissor=function(v){return v.copy(et)},this.setScissor=function(v,L,N,O){v.isVector4?et.set(v.x,v.y,v.z,v.w):et.set(v,L,N,O),xe.scissor(H.copy(et).multiplyScalar(re).round())},this.getScissorTest=function(){return tt},this.setScissorTest=function(v){xe.setScissorTest(tt=v)},this.setOpaqueSort=function(v){Me=v},this.setTransparentSort=function(v){We=v},this.getClearColor=function(v){return v.copy(ee.getClearColor())},this.setClearColor=function(){ee.setClearColor(...arguments)},this.getClearAlpha=function(){return ee.getClearAlpha()},this.setClearAlpha=function(){ee.setClearAlpha(...arguments)},this.clear=function(v=!0,L=!0,N=!0){let O=0;if(v){let D=!1;if(y!==null){let j=y.texture.format;D=x.has(j)}if(D){let j=y.texture.type,le=_.has(j),me=ee.getClearColor(),ue=ee.getClearAlpha(),Ae=me.r,Ce=me.g,ye=me.b;le?(m[0]=Ae,m[1]=Ce,m[2]=ye,m[3]=ue,E.clearBufferuiv(E.COLOR,0,m)):(d[0]=Ae,d[1]=Ce,d[2]=ye,d[3]=ue,E.clearBufferiv(E.COLOR,0,d))}else O|=E.COLOR_BUFFER_BIT}L&&(O|=E.DEPTH_BUFFER_BIT),N&&(O|=E.STENCIL_BUFFER_BIT,this.state.buffers.stencil.setMask(4294967295)),E.clear(O)},this.clearColor=function(){this.clear(!0,!1,!1)},this.clearDepth=function(){this.clear(!1,!0,!1)},this.clearStencil=function(){this.clear(!1,!1,!0)},this.dispose=function(){t.removeEventListener("webglcontextlost",Q,!1),t.removeEventListener("webglcontextrestored",Y,!1),t.removeEventListener("webglcontextcreationerror",pe,!1),ee.dispose(),oe.dispose(),Se.dispose(),be.dispose(),M.dispose(),g.dispose(),J.dispose(),C.dispose(),ce.dispose(),V.dispose(),se.dispose(),se.removeEventListener("sessionstart",c1),se.removeEventListener("sessionend",l1),Jn.stop()};function Q(v){v.preventDefault(),Io("WebGLRenderer: Context Lost."),I=!0}function Y(){Io("WebGLRenderer: Context Restored."),I=!1;let v=ot.autoReset,L=K.enabled,N=K.autoUpdate,O=K.needsUpdate,D=K.type;ie(),ot.autoReset=v,K.enabled=L,K.autoUpdate=N,K.needsUpdate=O,K.type=D}function pe(v){Be("WebGLRenderer: A WebGL context could not be created. Reason: ",v.statusMessage)}function Pe(v){let L=v.target;L.removeEventListener("dispose",Pe),st(L)}function st(v){Ke(v),be.remove(v)}function Ke(v){let L=be.get(v).programs;L!==void 0&&(L.forEach(function(N){V.releaseProgram(N)}),v.isShaderMaterial&&V.releaseShaderCache(v))}this.renderBufferDirect=function(v,L,N,O,D,j){L===null&&(L=vt);let le=D.isMesh&&D.matrixWorld.determinant()<0,me=El(v,L,N,O,D);xe.setMaterial(O,le);let ue=N.index,Ae=1;if(O.wireframe===!0){if(ue=W.getWireframeAttribute(N),ue===void 0)return;Ae=2}let Ce=N.drawRange,ye=N.attributes.position,Ge=Ce.start*Ae,Qe=(Ce.start+Ce.count)*Ae;j!==null&&(Ge=Math.max(Ge,j.start*Ae),Qe=Math.min(Qe,(j.start+j.count)*Ae)),ue!==null?(Ge=Math.max(Ge,0),Qe=Math.min(Qe,ue.count)):ye!=null&&(Ge=Math.max(Ge,0),Qe=Math.min(Qe,ye.count));let ut=Qe-Ge;if(ut<0||ut===1/0)return;C.setup(D,O,me,N,ue);let dt,je=we;if(ue!==null&&(dt=U.get(ue),je=he,je.setIndex(dt)),D.isMesh)O.wireframe===!0?(xe.setLineWidth(O.wireframeLinewidth*at()),je.setMode(E.LINES)):je.setMode(E.TRIANGLES);else if(D.isLine){let Te=O.linewidth;Te===void 0&&(Te=1),xe.setLineWidth(Te*at()),D.isLineSegments?je.setMode(E.LINES):D.isLineLoop?je.setMode(E.LINE_LOOP):je.setMode(E.LINE_STRIP)}else D.isPoints?je.setMode(E.POINTS):D.isSprite&&je.setMode(E.TRIANGLES);if(D.isBatchedMesh)if(D._multiDrawInstances!==null)Vi("WebGLRenderer: renderMultiDrawInstances has been deprecated and will be removed in r184. Append to renderMultiDraw arguments and use indirection."),je.renderMultiDrawInstances(D._multiDrawStarts,D._multiDrawCounts,D._multiDrawCount,D._multiDrawInstances);else if(ke.get("WEBGL_multi_draw"))je.renderMultiDraw(D._multiDrawStarts,D._multiDrawCounts,D._multiDrawCount);else{let Te=D._multiDrawStarts,ct=D._multiDrawCounts,qe=D._multiDrawCount,Bt=ue?U.get(ue).bytesPerElement:1,bi=be.get(O).currentProgram.getUniforms();for(let zt=0;zt<qe;zt++)bi.setValue(E,"_gl_DrawID",zt),je.render(Te[zt]/Bt,ct[zt])}else if(D.isInstancedMesh)je.renderInstances(Ge,ut,D.count);else if(N.isInstancedBufferGeometry){let Te=N._maxInstanceCount!==void 0?N._maxInstanceCount:1/0,ct=Math.min(N.instanceCount,Te);je.renderInstances(Ge,ut,ct)}else je.render(Ge,ut)};function nn(v,L,N){v.transparent===!0&&v.side===St&&v.forceSinglePass===!1?(v.side=Lt,v.needsUpdate=!0,zs(v,L,N),v.side=Sn,v.needsUpdate=!0,zs(v,L,N),v.side=St):zs(v,L,N)}this.compile=function(v,L,N=null){N===null&&(N=v),T=Se.get(N),T.init(L),R.push(T),N.traverseVisible(function(D){D.isLight&&D.layers.test(L.layers)&&(T.pushLight(D),D.castShadow&&T.pushShadow(D))}),v!==N&&v.traverseVisible(function(D){D.isLight&&D.layers.test(L.layers)&&(T.pushLight(D),D.castShadow&&T.pushShadow(D))}),T.setupLights();let O=new Set;return v.traverse(function(D){if(!(D.isMesh||D.isPoints||D.isLine||D.isSprite))return;let j=D.material;if(j)if(Array.isArray(j))for(let le=0;le<j.length;le++){let me=j[le];nn(me,N,D),O.add(me)}else nn(j,N,D),O.add(j)}),T=R.pop(),O},this.compileAsync=function(v,L,N=null){let O=this.compile(v,L,N);return new Promise(D=>{function j(){if(O.forEach(function(le){be.get(le).currentProgram.isReady()&&O.delete(le)}),O.size===0){D(v);return}setTimeout(j,10)}ke.get("KHR_parallel_shader_compile")!==null?j():setTimeout(j,10)})};let $t=null;function Al(v){$t&&$t(v)}function c1(){Jn.stop()}function l1(){Jn.start()}let Jn=new Zc;Jn.setAnimationLoop(Al),typeof self<"u"&&Jn.setContext(self),this.setAnimationLoop=function(v){$t=v,se.setAnimationLoop(v),v===null?Jn.stop():Jn.start()},se.addEventListener("sessionstart",c1),se.addEventListener("sessionend",l1),this.render=function(v,L){if(L!==void 0&&L.isCamera!==!0){Be("WebGLRenderer.render: camera is not an instance of THREE.Camera.");return}if(I===!0)return;if(v.matrixWorldAutoUpdate===!0&&v.updateMatrixWorld(),L.parent===null&&L.matrixWorldAutoUpdate===!0&&L.updateMatrixWorld(),se.enabled===!0&&se.isPresenting===!0&&(se.cameraAutoUpdate===!0&&se.updateCamera(L),L=se.getCamera()),v.isScene===!0&&v.onBeforeRender(S,v,L,y),T=Se.get(v,R.length),T.init(L),R.push(T),De.multiplyMatrices(L.projectionMatrix,L.matrixWorldInverse),X.setFromProjectionMatrix(De,en,L.reversedDepth),fe=this.localClippingEnabled,$=ge.init(this.clippingPlanes,fe),w=oe.get(v,A.length),w.init(),A.push(w),se.enabled===!0&&se.isPresenting===!0){let j=S.xr.getDepthSensingMesh();j!==null&&Oa(j,L,-1/0,S.sortObjects)}Oa(v,L,0,S.sortObjects),w.finish(),S.sortObjects===!0&&w.sort(Me,We),Oe=se.enabled===!1||se.isPresenting===!1||se.hasDepthSensing()===!1,Oe&&ee.addToRenderList(w,v),this.info.render.frame++,$===!0&&ge.beginShadows();let N=T.state.shadowsArray;K.render(N,v,L),$===!0&&ge.endShadows(),this.info.autoReset===!0&&this.info.reset();let O=w.opaque,D=w.transmissive;if(T.setupLights(),L.isArrayCamera){let j=L.cameras;if(D.length>0)for(let le=0,me=j.length;le<me;le++){let ue=j[le];u1(O,D,v,ue)}Oe&&ee.render(v);for(let le=0,me=j.length;le<me;le++){let ue=j[le];h1(w,v,ue,ue.viewport)}}else D.length>0&&u1(O,D,v,L),Oe&&ee.render(v),h1(w,v,L);y!==null&&b===0&&(Le.updateMultisampleRenderTarget(y),Le.updateRenderTargetMipmap(y)),v.isScene===!0&&v.onAfterRender(S,v,L),C.resetDefaultState(),P=-1,z=null,R.pop(),R.length>0?(T=R[R.length-1],$===!0&&ge.setGlobalState(S.clippingPlanes,T.state.camera)):T=null,A.pop(),A.length>0?w=A[A.length-1]:w=null};function Oa(v,L,N,O){if(v.visible===!1)return;if(v.layers.test(L.layers)){if(v.isGroup)N=v.renderOrder;else if(v.isLOD)v.autoUpdate===!0&&v.update(L);else if(v.isLight)T.pushLight(v),v.castShadow&&T.pushShadow(v);else if(v.isSprite){if(!v.frustumCulled||X.intersectsSprite(v)){O&&ze.setFromMatrixPosition(v.matrixWorld).applyMatrix4(De);let le=J.update(v),me=v.material;me.visible&&w.push(v,le,me,N,ze.z,null)}}else if((v.isMesh||v.isLine||v.isPoints)&&(!v.frustumCulled||X.intersectsObject(v))){let le=J.update(v),me=v.material;if(O&&(v.boundingSphere!==void 0?(v.boundingSphere===null&&v.computeBoundingSphere(),ze.copy(v.boundingSphere.center)):(le.boundingSphere===null&&le.computeBoundingSphere(),ze.copy(le.boundingSphere.center)),ze.applyMatrix4(v.matrixWorld).applyMatrix4(De)),Array.isArray(me)){let ue=le.groups;for(let Ae=0,Ce=ue.length;Ae<Ce;Ae++){let ye=ue[Ae],Ge=me[ye.materialIndex];Ge&&Ge.visible&&w.push(v,le,Ge,N,ze.z,ye)}}else me.visible&&w.push(v,le,me,N,ze.z,null)}}let j=v.children;for(let le=0,me=j.length;le<me;le++)Oa(j[le],L,N,O)}function h1(v,L,N,O){let{opaque:D,transmissive:j,transparent:le}=v;T.setupLightsView(N),$===!0&&ge.setGlobalState(S.clippingPlanes,N),O&&xe.viewport(k.copy(O)),D.length>0&&Bs(D,L,N),j.length>0&&Bs(j,L,N),le.length>0&&Bs(le,L,N),xe.buffers.depth.setTest(!0),xe.buffers.depth.setMask(!0),xe.buffers.color.setMask(!0),xe.setPolygonOffset(!1)}function u1(v,L,N,O){if((N.isScene===!0?N.overrideMaterial:null)!==null)return;T.state.transmissionRenderTarget[O.id]===void 0&&(T.state.transmissionRenderTarget[O.id]=new on(1,1,{generateMipmaps:!0,type:ke.has("EXT_color_buffer_half_float")||ke.has("EXT_color_buffer_float")?ui:fn,minFilter:dn,samples:4,stencilBuffer:r,resolveDepthBuffer:!1,resolveStencilBuffer:!1,colorSpace:Xe.workingColorSpace}));let j=T.state.transmissionRenderTarget[O.id],le=O.viewport||k;j.setSize(le.z*S.transmissionResolutionScale,le.w*S.transmissionResolutionScale);let me=S.getRenderTarget(),ue=S.getActiveCubeFace(),Ae=S.getActiveMipmapLevel();S.setRenderTarget(j),S.getClearColor(q),ne=S.getClearAlpha(),ne<1&&S.setClearColor(16777215,.5),S.clear(),Oe&&ee.render(N);let Ce=S.toneMapping;S.toneMapping=En;let ye=O.viewport;if(O.viewport!==void 0&&(O.viewport=void 0),T.setupLightsView(O),$===!0&&ge.setGlobalState(S.clippingPlanes,O),Bs(v,N,O),Le.updateMultisampleRenderTarget(j),Le.updateRenderTargetMipmap(j),ke.has("WEBGL_multisampled_render_to_texture")===!1){let Ge=!1;for(let Qe=0,ut=L.length;Qe<ut;Qe++){let dt=L[Qe],{object:je,geometry:Te,material:ct,group:qe}=dt;if(ct.side===St&&je.layers.test(O.layers)){let Bt=ct.side;ct.side=Lt,ct.needsUpdate=!0,d1(je,N,O,Te,ct,qe),ct.side=Bt,ct.needsUpdate=!0,Ge=!0}}Ge===!0&&(Le.updateMultisampleRenderTarget(j),Le.updateRenderTargetMipmap(j))}S.setRenderTarget(me,ue,Ae),S.setClearColor(q,ne),ye!==void 0&&(O.viewport=ye),S.toneMapping=Ce}function Bs(v,L,N){let O=L.isScene===!0?L.overrideMaterial:null;for(let D=0,j=v.length;D<j;D++){let le=v[D],{object:me,geometry:ue,group:Ae}=le,Ce=le.material;Ce.allowOverride===!0&&O!==null&&(Ce=O),me.layers.test(N.layers)&&d1(me,L,N,ue,Ce,Ae)}}function d1(v,L,N,O,D,j){v.onBeforeRender(S,L,N,O,D,j),v.modelViewMatrix.multiplyMatrices(N.matrixWorldInverse,v.matrixWorld),v.normalMatrix.getNormalMatrix(v.modelViewMatrix),D.onBeforeRender(S,L,N,O,v,j),D.transparent===!0&&D.side===St&&D.forceSinglePass===!1?(D.side=Lt,D.needsUpdate=!0,S.renderBufferDirect(N,L,O,D,v,j),D.side=Sn,D.needsUpdate=!0,S.renderBufferDirect(N,L,O,D,v,j),D.side=St):S.renderBufferDirect(N,L,O,D,v,j),v.onAfterRender(S,L,N,O,D,j)}function zs(v,L,N){L.isScene!==!0&&(L=vt);let O=be.get(v),D=T.state.lights,j=T.state.shadowsArray,le=D.state.version,me=V.getParameters(v,D.state,j,L,N),ue=V.getProgramCacheKey(me),Ae=O.programs;O.environment=v.isMeshStandardMaterial?L.environment:null,O.fog=L.fog,O.envMap=(v.isMeshStandardMaterial?g:M).get(v.envMap||O.environment),O.envMapRotation=O.environment!==null&&v.envMap===null?L.environmentRotation:v.envMapRotation,Ae===void 0&&(v.addEventListener("dispose",Pe),Ae=new Map,O.programs=Ae);let Ce=Ae.get(ue);if(Ce!==void 0){if(O.currentProgram===Ce&&O.lightsStateVersion===le)return p1(v,me),Ce}else me.uniforms=V.getUniforms(v),v.onBeforeCompile(me,S),Ce=V.acquireProgram(me,ue),Ae.set(ue,Ce),O.uniforms=me.uniforms;let ye=O.uniforms;return(!v.isShaderMaterial&&!v.isRawShaderMaterial||v.clipping===!0)&&(ye.clippingPlanes=ge.uniform),p1(v,me),O.needsLights=Rl(v),O.lightsStateVersion=le,O.needsLights&&(ye.ambientLightColor.value=D.state.ambient,ye.lightProbe.value=D.state.probe,ye.directionalLights.value=D.state.directional,ye.directionalLightShadows.value=D.state.directionalShadow,ye.spotLights.value=D.state.spot,ye.spotLightShadows.value=D.state.spotShadow,ye.rectAreaLights.value=D.state.rectArea,ye.ltc_1.value=D.state.rectAreaLTC1,ye.ltc_2.value=D.state.rectAreaLTC2,ye.pointLights.value=D.state.point,ye.pointLightShadows.value=D.state.pointShadow,ye.hemisphereLights.value=D.state.hemi,ye.directionalShadowMap.value=D.state.directionalShadowMap,ye.directionalShadowMatrix.value=D.state.directionalShadowMatrix,ye.spotShadowMap.value=D.state.spotShadowMap,ye.spotLightMatrix.value=D.state.spotLightMatrix,ye.spotLightMap.value=D.state.spotLightMap,ye.pointShadowMap.value=D.state.pointShadowMap,ye.pointShadowMatrix.value=D.state.pointShadowMatrix),O.currentProgram=Ce,O.uniformsList=null,Ce}function f1(v){if(v.uniformsList===null){let L=v.currentProgram.getUniforms();v.uniformsList=Qi.seqWithValue(L.seq,v.uniforms)}return v.uniformsList}function p1(v,L){let N=be.get(v);N.outputColorSpace=L.outputColorSpace,N.batching=L.batching,N.batchingColor=L.batchingColor,N.instancing=L.instancing,N.instancingColor=L.instancingColor,N.instancingMorph=L.instancingMorph,N.skinning=L.skinning,N.morphTargets=L.morphTargets,N.morphNormals=L.morphNormals,N.morphColors=L.morphColors,N.morphTargetsCount=L.morphTargetsCount,N.numClippingPlanes=L.numClippingPlanes,N.numIntersection=L.numClipIntersection,N.vertexAlphas=L.vertexAlphas,N.vertexTangents=L.vertexTangents,N.toneMapping=L.toneMapping}function El(v,L,N,O,D){L.isScene!==!0&&(L=vt),Le.resetTextureUnits();let j=L.fog,le=O.isMeshStandardMaterial?L.environment:null,me=y===null?S.outputColorSpace:y.isXRRenderTarget===!0?y.texture.colorSpace:ri,ue=(O.isMeshStandardMaterial?g:M).get(O.envMap||le),Ae=O.vertexColors===!0&&!!N.attributes.color&&N.attributes.color.itemSize===4,Ce=!!N.attributes.tangent&&(!!O.normalMap||O.anisotropy>0),ye=!!N.morphAttributes.position,Ge=!!N.morphAttributes.normal,Qe=!!N.morphAttributes.color,ut=En;O.toneMapped&&(y===null||y.isXRRenderTarget===!0)&&(ut=S.toneMapping);let dt=N.morphAttributes.position||N.morphAttributes.normal||N.morphAttributes.color,je=dt!==void 0?dt.length:0,Te=be.get(O),ct=T.state.lights;if($===!0&&(fe===!0||v!==z)){let Et=v===z&&O.id===P;ge.setState(O,v,Et)}let qe=!1;O.version===Te.__version?(Te.needsLights&&Te.lightsStateVersion!==ct.state.version||Te.outputColorSpace!==me||D.isBatchedMesh&&Te.batching===!1||!D.isBatchedMesh&&Te.batching===!0||D.isBatchedMesh&&Te.batchingColor===!0&&D.colorTexture===null||D.isBatchedMesh&&Te.batchingColor===!1&&D.colorTexture!==null||D.isInstancedMesh&&Te.instancing===!1||!D.isInstancedMesh&&Te.instancing===!0||D.isSkinnedMesh&&Te.skinning===!1||!D.isSkinnedMesh&&Te.skinning===!0||D.isInstancedMesh&&Te.instancingColor===!0&&D.instanceColor===null||D.isInstancedMesh&&Te.instancingColor===!1&&D.instanceColor!==null||D.isInstancedMesh&&Te.instancingMorph===!0&&D.morphTexture===null||D.isInstancedMesh&&Te.instancingMorph===!1&&D.morphTexture!==null||Te.envMap!==ue||O.fog===!0&&Te.fog!==j||Te.numClippingPlanes!==void 0&&(Te.numClippingPlanes!==ge.numPlanes||Te.numIntersection!==ge.numIntersection)||Te.vertexAlphas!==Ae||Te.vertexTangents!==Ce||Te.morphTargets!==ye||Te.morphNormals!==Ge||Te.morphColors!==Qe||Te.toneMapping!==ut||Te.morphTargetsCount!==je)&&(qe=!0):(qe=!0,Te.__version=O.version);let Bt=Te.currentProgram;qe===!0&&(Bt=zs(O,L,D));let bi=!1,zt=!1,ts=!1,lt=Bt.getUniforms(),Dt=Te.uniforms;if(xe.useProgram(Bt.program)&&(bi=!0,zt=!0,ts=!0),O.id!==P&&(P=O.id,zt=!0),bi||z!==v){xe.buffers.depth.getReversed()&&v.reversedDepth!==!0&&(v._reversedDepth=!0,v.updateProjectionMatrix()),lt.setValue(E,"projectionMatrix",v.projectionMatrix),lt.setValue(E,"viewMatrix",v.matrixWorldInverse);let Ut=lt.map.cameraPosition;Ut!==void 0&&Ut.setValue(E,ve.setFromMatrixPosition(v.matrixWorld)),nt.logarithmicDepthBuffer&&lt.setValue(E,"logDepthBufFC",2/(Math.log(v.far+1)/Math.LN2)),(O.isMeshPhongMaterial||O.isMeshToonMaterial||O.isMeshLambertMaterial||O.isMeshBasicMaterial||O.isMeshStandardMaterial||O.isShaderMaterial)&&lt.setValue(E,"isOrthographic",v.isOrthographicCamera===!0),z!==v&&(z=v,zt=!0,ts=!0)}if(D.isSkinnedMesh){lt.setOptional(E,D,"bindMatrix"),lt.setOptional(E,D,"bindMatrixInverse");let Et=D.skeleton;Et&&(Et.boneTexture===null&&Et.computeBoneTexture(),lt.setValue(E,"boneTexture",Et.boneTexture,Le))}D.isBatchedMesh&&(lt.setOptional(E,D,"batchingTexture"),lt.setValue(E,"batchingTexture",D._matricesTexture,Le),lt.setOptional(E,D,"batchingIdTexture"),lt.setValue(E,"batchingIdTexture",D._indirectTexture,Le),lt.setOptional(E,D,"batchingColorTexture"),D._colorsTexture!==null&&lt.setValue(E,"batchingColorTexture",D._colorsTexture,Le));let qt=N.morphAttributes;if((qt.position!==void 0||qt.normal!==void 0||qt.color!==void 0)&&Ee.update(D,N,Bt),(zt||Te.receiveShadow!==D.receiveShadow)&&(Te.receiveShadow=D.receiveShadow,lt.setValue(E,"receiveShadow",D.receiveShadow)),O.isMeshGouraudMaterial&&O.envMap!==null&&(Dt.envMap.value=ue,Dt.flipEnvMap.value=ue.isCubeTexture&&ue.isRenderTargetTexture===!1?-1:1),O.isMeshStandardMaterial&&O.envMap===null&&L.environment!==null&&(Dt.envMapIntensity.value=L.environmentIntensity),Dt.dfgLUT!==void 0&&(Dt.dfgLUT.value=rf()),zt&&(lt.setValue(E,"toneMappingExposure",S.toneMappingExposure),Te.needsLights&&Cl(Dt,ts),j&&O.fog===!0&&_e.refreshFogUniforms(Dt,j),_e.refreshMaterialUniforms(Dt,O,re,te,T.state.transmissionRenderTarget[v.id]),Qi.upload(E,f1(Te),Dt,Le)),O.isShaderMaterial&&O.uniformsNeedUpdate===!0&&(Qi.upload(E,f1(Te),Dt,Le),O.uniformsNeedUpdate=!1),O.isSpriteMaterial&&lt.setValue(E,"center",D.center),lt.setValue(E,"modelViewMatrix",D.modelViewMatrix),lt.setValue(E,"normalMatrix",D.normalMatrix),lt.setValue(E,"modelMatrix",D.matrixWorld),O.isShaderMaterial||O.isRawShaderMaterial){let Et=O.uniformsGroups;for(let Ut=0,Ba=Et.length;Ut<Ba;Ut++){let $n=Et[Ut];ce.update($n,Bt),ce.bind($n,Bt)}}return Bt}function Cl(v,L){v.ambientLightColor.needsUpdate=L,v.lightProbe.needsUpdate=L,v.directionalLights.needsUpdate=L,v.directionalLightShadows.needsUpdate=L,v.pointLights.needsUpdate=L,v.pointLightShadows.needsUpdate=L,v.spotLights.needsUpdate=L,v.spotLightShadows.needsUpdate=L,v.rectAreaLights.needsUpdate=L,v.hemisphereLights.needsUpdate=L}function Rl(v){return v.isMeshLambertMaterial||v.isMeshToonMaterial||v.isMeshPhongMaterial||v.isMeshStandardMaterial||v.isShadowMaterial||v.isShaderMaterial&&v.lights===!0}this.getActiveCubeFace=function(){return B},this.getActiveMipmapLevel=function(){return b},this.getRenderTarget=function(){return y},this.setRenderTargetTextures=function(v,L,N){let O=be.get(v);O.__autoAllocateDepthBuffer=v.resolveDepthBuffer===!1,O.__autoAllocateDepthBuffer===!1&&(O.__useRenderToTexture=!1),be.get(v.texture).__webglTexture=L,be.get(v.depthTexture).__webglTexture=O.__autoAllocateDepthBuffer?void 0:N,O.__hasExternalTextures=!0},this.setRenderTargetFramebuffer=function(v,L){let N=be.get(v);N.__webglFramebuffer=L,N.__useDefaultFramebuffer=L===void 0};let Il=E.createFramebuffer();this.setRenderTarget=function(v,L=0,N=0){y=v,B=L,b=N;let O=!0,D=null,j=!1,le=!1;if(v){let ue=be.get(v);if(ue.__useDefaultFramebuffer!==void 0)xe.bindFramebuffer(E.FRAMEBUFFER,null),O=!1;else if(ue.__webglFramebuffer===void 0)Le.setupRenderTarget(v);else if(ue.__hasExternalTextures)Le.rebindTextures(v,be.get(v.texture).__webglTexture,be.get(v.depthTexture).__webglTexture);else if(v.depthBuffer){let ye=v.depthTexture;if(ue.__boundDepthTexture!==ye){if(ye!==null&&be.has(ye)&&(v.width!==ye.image.width||v.height!==ye.image.height))throw new Error("WebGLRenderTarget: Attached DepthTexture is initialized to the incorrect size.");Le.setupDepthRenderbuffer(v)}}let Ae=v.texture;(Ae.isData3DTexture||Ae.isDataArrayTexture||Ae.isCompressedArrayTexture)&&(le=!0);let Ce=be.get(v).__webglFramebuffer;v.isWebGLCubeRenderTarget?(Array.isArray(Ce[L])?D=Ce[L][N]:D=Ce[L],j=!0):v.samples>0&&Le.useMultisampledRTT(v)===!1?D=be.get(v).__webglMultisampledFramebuffer:Array.isArray(Ce)?D=Ce[N]:D=Ce,k.copy(v.viewport),H.copy(v.scissor),Z=v.scissorTest}else k.copy($e).multiplyScalar(re).floor(),H.copy(et).multiplyScalar(re).floor(),Z=tt;if(N!==0&&(D=Il),xe.bindFramebuffer(E.FRAMEBUFFER,D)&&O&&xe.drawBuffers(v,D),xe.viewport(k),xe.scissor(H),xe.setScissorTest(Z),j){let ue=be.get(v.texture);E.framebufferTexture2D(E.FRAMEBUFFER,E.COLOR_ATTACHMENT0,E.TEXTURE_CUBE_MAP_POSITIVE_X+L,ue.__webglTexture,N)}else if(le){let ue=L;for(let Ae=0;Ae<v.textures.length;Ae++){let Ce=be.get(v.textures[Ae]);E.framebufferTextureLayer(E.FRAMEBUFFER,E.COLOR_ATTACHMENT0+Ae,Ce.__webglTexture,N,ue)}}else if(v!==null&&N!==0){let ue=be.get(v.texture);E.framebufferTexture2D(E.FRAMEBUFFER,E.COLOR_ATTACHMENT0,E.TEXTURE_2D,ue.__webglTexture,N)}P=-1},this.readRenderTargetPixels=function(v,L,N,O,D,j,le,me=0){if(!(v&&v.isWebGLRenderTarget)){Be("WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");return}let ue=be.get(v).__webglFramebuffer;if(v.isWebGLCubeRenderTarget&&le!==void 0&&(ue=ue[le]),ue){xe.bindFramebuffer(E.FRAMEBUFFER,ue);try{let Ae=v.textures[me],Ce=Ae.format,ye=Ae.type;if(!nt.textureFormatReadable(Ce)){Be("WebGLRenderer.readRenderTargetPixels: renderTarget is not in RGBA or implementation defined format.");return}if(!nt.textureTypeReadable(ye)){Be("WebGLRenderer.readRenderTargetPixels: renderTarget is not in UnsignedByteType or implementation defined type.");return}L>=0&&L<=v.width-O&&N>=0&&N<=v.height-D&&(v.textures.length>1&&E.readBuffer(E.COLOR_ATTACHMENT0+me),E.readPixels(L,N,O,D,Re.convert(Ce),Re.convert(ye),j))}finally{let Ae=y!==null?be.get(y).__webglFramebuffer:null;xe.bindFramebuffer(E.FRAMEBUFFER,Ae)}}},this.readRenderTargetPixelsAsync=async function(v,L,N,O,D,j,le,me=0){if(!(v&&v.isWebGLRenderTarget))throw new Error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");let ue=be.get(v).__webglFramebuffer;if(v.isWebGLCubeRenderTarget&&le!==void 0&&(ue=ue[le]),ue)if(L>=0&&L<=v.width-O&&N>=0&&N<=v.height-D){xe.bindFramebuffer(E.FRAMEBUFFER,ue);let Ae=v.textures[me],Ce=Ae.format,ye=Ae.type;if(!nt.textureFormatReadable(Ce))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in RGBA or implementation defined format.");if(!nt.textureTypeReadable(ye))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in UnsignedByteType or implementation defined type.");let Ge=E.createBuffer();E.bindBuffer(E.PIXEL_PACK_BUFFER,Ge),E.bufferData(E.PIXEL_PACK_BUFFER,j.byteLength,E.STREAM_READ),v.textures.length>1&&E.readBuffer(E.COLOR_ATTACHMENT0+me),E.readPixels(L,N,O,D,Re.convert(Ce),Re.convert(ye),0);let Qe=y!==null?be.get(y).__webglFramebuffer:null;xe.bindFramebuffer(E.FRAMEBUFFER,Qe);let ut=E.fenceSync(E.SYNC_GPU_COMMANDS_COMPLETE,0);return E.flush(),await Mc(E,ut,4),E.bindBuffer(E.PIXEL_PACK_BUFFER,Ge),E.getBufferSubData(E.PIXEL_PACK_BUFFER,0,j),E.deleteBuffer(Ge),E.deleteSync(ut),j}else throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: requested read bounds are out of range.")},this.copyFramebufferToTexture=function(v,L=null,N=0){let O=Math.pow(2,-N),D=Math.floor(v.image.width*O),j=Math.floor(v.image.height*O),le=L!==null?L.x:0,me=L!==null?L.y:0;Le.setTexture2D(v,0),E.copyTexSubImage2D(E.TEXTURE_2D,N,0,0,le,me,D,j),xe.unbindTexture()};let Pl=E.createFramebuffer(),Ll=E.createFramebuffer();this.copyTextureToTexture=function(v,L,N=null,O=null,D=0,j=null){j===null&&(D!==0?(Vi("WebGLRenderer: copyTextureToTexture function signature has changed to support src and dst mipmap levels."),j=D,D=0):j=0);let le,me,ue,Ae,Ce,ye,Ge,Qe,ut,dt=v.isCompressedTexture?v.mipmaps[j]:v.image;if(N!==null)le=N.max.x-N.min.x,me=N.max.y-N.min.y,ue=N.isBox3?N.max.z-N.min.z:1,Ae=N.min.x,Ce=N.min.y,ye=N.isBox3?N.min.z:0;else{let qt=Math.pow(2,-D);le=Math.floor(dt.width*qt),me=Math.floor(dt.height*qt),v.isDataArrayTexture?ue=dt.depth:v.isData3DTexture?ue=Math.floor(dt.depth*qt):ue=1,Ae=0,Ce=0,ye=0}O!==null?(Ge=O.x,Qe=O.y,ut=O.z):(Ge=0,Qe=0,ut=0);let je=Re.convert(L.format),Te=Re.convert(L.type),ct;L.isData3DTexture?(Le.setTexture3D(L,0),ct=E.TEXTURE_3D):L.isDataArrayTexture||L.isCompressedArrayTexture?(Le.setTexture2DArray(L,0),ct=E.TEXTURE_2D_ARRAY):(Le.setTexture2D(L,0),ct=E.TEXTURE_2D),E.pixelStorei(E.UNPACK_FLIP_Y_WEBGL,L.flipY),E.pixelStorei(E.UNPACK_PREMULTIPLY_ALPHA_WEBGL,L.premultiplyAlpha),E.pixelStorei(E.UNPACK_ALIGNMENT,L.unpackAlignment);let qe=E.getParameter(E.UNPACK_ROW_LENGTH),Bt=E.getParameter(E.UNPACK_IMAGE_HEIGHT),bi=E.getParameter(E.UNPACK_SKIP_PIXELS),zt=E.getParameter(E.UNPACK_SKIP_ROWS),ts=E.getParameter(E.UNPACK_SKIP_IMAGES);E.pixelStorei(E.UNPACK_ROW_LENGTH,dt.width),E.pixelStorei(E.UNPACK_IMAGE_HEIGHT,dt.height),E.pixelStorei(E.UNPACK_SKIP_PIXELS,Ae),E.pixelStorei(E.UNPACK_SKIP_ROWS,Ce),E.pixelStorei(E.UNPACK_SKIP_IMAGES,ye);let lt=v.isDataArrayTexture||v.isData3DTexture,Dt=L.isDataArrayTexture||L.isData3DTexture;if(v.isDepthTexture){let qt=be.get(v),Et=be.get(L),Ut=be.get(qt.__renderTarget),Ba=be.get(Et.__renderTarget);xe.bindFramebuffer(E.READ_FRAMEBUFFER,Ut.__webglFramebuffer),xe.bindFramebuffer(E.DRAW_FRAMEBUFFER,Ba.__webglFramebuffer);for(let $n=0;$n<ue;$n++)lt&&(E.framebufferTextureLayer(E.READ_FRAMEBUFFER,E.COLOR_ATTACHMENT0,be.get(v).__webglTexture,D,ye+$n),E.framebufferTextureLayer(E.DRAW_FRAMEBUFFER,E.COLOR_ATTACHMENT0,be.get(L).__webglTexture,j,ut+$n)),E.blitFramebuffer(Ae,Ce,le,me,Ge,Qe,le,me,E.DEPTH_BUFFER_BIT,E.NEAREST);xe.bindFramebuffer(E.READ_FRAMEBUFFER,null),xe.bindFramebuffer(E.DRAW_FRAMEBUFFER,null)}else if(D!==0||v.isRenderTargetTexture||be.has(v)){let qt=be.get(v),Et=be.get(L);xe.bindFramebuffer(E.READ_FRAMEBUFFER,Pl),xe.bindFramebuffer(E.DRAW_FRAMEBUFFER,Ll);for(let Ut=0;Ut<ue;Ut++)lt?E.framebufferTextureLayer(E.READ_FRAMEBUFFER,E.COLOR_ATTACHMENT0,qt.__webglTexture,D,ye+Ut):E.framebufferTexture2D(E.READ_FRAMEBUFFER,E.COLOR_ATTACHMENT0,E.TEXTURE_2D,qt.__webglTexture,D),Dt?E.framebufferTextureLayer(E.DRAW_FRAMEBUFFER,E.COLOR_ATTACHMENT0,Et.__webglTexture,j,ut+Ut):E.framebufferTexture2D(E.DRAW_FRAMEBUFFER,E.COLOR_ATTACHMENT0,E.TEXTURE_2D,Et.__webglTexture,j),D!==0?E.blitFramebuffer(Ae,Ce,le,me,Ge,Qe,le,me,E.COLOR_BUFFER_BIT,E.NEAREST):Dt?E.copyTexSubImage3D(ct,j,Ge,Qe,ut+Ut,Ae,Ce,le,me):E.copyTexSubImage2D(ct,j,Ge,Qe,Ae,Ce,le,me);xe.bindFramebuffer(E.READ_FRAMEBUFFER,null),xe.bindFramebuffer(E.DRAW_FRAMEBUFFER,null)}else Dt?v.isDataTexture||v.isData3DTexture?E.texSubImage3D(ct,j,Ge,Qe,ut,le,me,ue,je,Te,dt.data):L.isCompressedArrayTexture?E.compressedTexSubImage3D(ct,j,Ge,Qe,ut,le,me,ue,je,dt.data):E.texSubImage3D(ct,j,Ge,Qe,ut,le,me,ue,je,Te,dt):v.isDataTexture?E.texSubImage2D(E.TEXTURE_2D,j,Ge,Qe,le,me,je,Te,dt.data):v.isCompressedTexture?E.compressedTexSubImage2D(E.TEXTURE_2D,j,Ge,Qe,dt.width,dt.height,je,dt.data):E.texSubImage2D(E.TEXTURE_2D,j,Ge,Qe,le,me,je,Te,dt);E.pixelStorei(E.UNPACK_ROW_LENGTH,qe),E.pixelStorei(E.UNPACK_IMAGE_HEIGHT,Bt),E.pixelStorei(E.UNPACK_SKIP_PIXELS,bi),E.pixelStorei(E.UNPACK_SKIP_ROWS,zt),E.pixelStorei(E.UNPACK_SKIP_IMAGES,ts),j===0&&L.generateMipmaps&&E.generateMipmap(ct),xe.unbindTexture()},this.initRenderTarget=function(v){be.get(v).__webglFramebuffer===void 0&&Le.setupRenderTarget(v)},this.initTexture=function(v){v.isCubeTexture?Le.setTextureCube(v,0):v.isData3DTexture?Le.setTexture3D(v,0):v.isDataArrayTexture||v.isCompressedArrayTexture?Le.setTexture2DArray(v,0):Le.setTexture2D(v,0),xe.unbindTexture()},this.resetState=function(){B=0,b=0,y=null,xe.reset(),C.reset()},typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}get coordinateSystem(){return en}get outputColorSpace(){return this._outputColorSpace}set outputColorSpace(e){this._outputColorSpace=e;let t=this.getContext();t.drawingBufferColorSpace=Xe._getDrawingBufferColorSpace(e),t.unpackColorSpace=Xe._getUnpackColorSpace()}};function Ea(i){let e=new Uint8Array(i);if(!(e[3]&64))return i;e[3]&=191;let t=new DataView(i).getUint32(0,!0),n=JSON.parse(new TextDecoder().decode(e.subarray(4,t))),{frames:s,count:r,groups:a}=n,o=a.flatMap(([h,u])=>[h*8,u*4]),c=new Uint8Array(Math.max(r*48*s,...o));function l(h,u,f){let p=h.BYTES_PER_ELEMENT,x=u*f*p;c.set(e.subarray(t,t+x));let _=new h(i,t,u*f);for(let m=0;m<f;m++){let d=m*u*p,w=0;if(p===4)for(let T=0;T<u;T++,d++)w=w+(c[d]|c[d+u]<<8|c[d+2*u]<<16|c[d+3*u]<<24)|0,_[T*f+m]=w;else if(p===2)for(let T=0;T<u;T++,d++)_[T*f+m]=w=w+(c[d]|c[d+u]<<8)&65535;else for(let T=0;T<u;T++,d++)_[T*f+m]=w=w+c[d]&255}t+=x}l(Uint32Array,s,r*12);for(let[h,u]of a)l(Uint16Array,h,4),l(Uint8Array,h,4),l(Uint32Array,u,1);if(t!==i.byteLength)throw Error("T\u1EC7p chuy\u1EC3n \u0111\u1ED9ng b\u1ECB thi\u1EBFu.");return i}var jc=[[[[119,882,-200],[-148,885,-288],[-200,918,-289],[100,1450,-286],[-288,1447,-277],[344,1605,238],[335,1640,246],[317,1686,219],[294,1696,278],[165,1489,518],[154,1709,510],[71,1736,506],[185,1715,466],[102,1698,538],[182,1692,504],[154,1707,512],[270,1655,425],[257,1677,425],[266,1670,420],[102,1695,539],[182,1689,506],[186,1678,507],[85,1664,552],[158,1637,524],[271,1652,426],[187,1674,507],[272,1647,426],[275,1637,422],[272,1635,426],[276,1630,421],[-113,1712,579],[-151,1722,579],[-152,1722,579],[-152,1720,581],[-161,1718,582],[-162,1720,580],[-148,1713,584],[-153,1719,582],[-162,1718,582],[-138,1625,604],[-597,1526,69],[-596,1529,67],[-587,1581,87],[-590,1596,129],[-601,1423,101],[-560,1587,419],[-580,1580,404],[-507,1564,477],[-583,1578,402],[-512,1562,475],[-600,1544,406],[-583,1521,431],[-655,1533,293],[-655,1533,293],[-647,1550,302],[-647,1551,302],[-603,1538,403],[-588,1516,429],[-590,1516,427],[-659,1504,288],[-657,1525,290],[-657,1526,289],[-614,1482,396],[-604,1473,409],[-658,1486,287],[-660,1496,283],[-604,1438,398],[-654,1444,274],[-656,1454,270],[-360,1436,621],[-363,1435,621],[-364,1437,620],[-364,1439,620],[-372,1441,616],[-364,1439,620],[-364,1420,620],[-372,1422,615],[-373,1420,614],[-364,1412,620],[-373,1415,614],[-230,1406,623],[-228,1406,623],[-144,1416,613],[-145,1416,614],[79,2004,57],[62,1996,92],[130,1981,-65],[-136,2033,101],[-126,2038,94],[-109,2061,53],[17,1933,-224],[-2,2054,30],[69,2030,6],[-21,2084,-90],[-43,2072,17],[-31,2085,-30],[-10,2065,-154],[135,1979,-8],[44,1972,-181],[0,2058,22],[70,2032,-4],[-23,2085,-98],[-41,2075,9],[-30,2087,-38],[-32,2087,-38],[-14,2064,-162],[-15,2064,-162],[136,1981,-19],[71,2033,-12],[-19,2062,-167],[-20,2062,-168],[70,2033,-19],[185,1922,-29],[183,1911,-66],[161,1950,-53],[-72,2024,-226],[-71,2028,-223],[-69,2031,-220],[-70,2032,-220],[112,1966,-108],[-65,2038,-211],[-187,2020,90],[-169,2044,50],[-170,2033,86],[-171,2033,86],[-151,2057,46],[-152,2057,45],[-117,2074,-15],[-142,2063,39],[-143,2062,38],[-279,1913,-194],[-275,1914,-199],[-255,1902,-232],[-64,1951,-260],[-251,1901,-235],[-132,1860,-291],[-133,1859,-291],[-66,1869,-288],[-47,2086,-104],[-73,2078,3],[-59,2090,-44],[-60,2090,-44],[-33,2065,-167],[-50,2085,-108],[-38,2063,-171],[-43,2061,-175],[-95,2023,-227],[-92,2026,-225],[-93,2026,-225],[-91,2030,-223],[-87,2064,-159],[-89,2033,-219],[-287,1960,-83],[-86,2066,-154],[-87,2037,-215],[-286,1962,-82],[-85,2040,-211],[-285,1963,-80],[-83,2071,-146],[-83,2042,-207],[-248,1994,-74],[-134,2060,-79],[-268,1981,-48],[-81,2073,-142],[-79,2074,-139],[-80,2084,-79],[-76,2076,-134],[-77,2085,-74],[-76,2086,-72],[285,1564,-186],[249,1499,-237],[293,1480,-213],[264,1520,-229],[298,1488,-208],[361,1626,-60],[358,1643,-40],[364,1622,-60],[386,1597,-23],[372,1626,7],[350,1532,-139],[388,1525,-79],[388,1593,-22],[374,1622,8],[389,1522,-78],[376,1485,-105],[399,1518,-41],[399,1512,82],[400,1539,54],[400,1511,-31],[400,1540,54],[-502,1555,-132],[-479,1472,-191],[-469,1499,-201],[-509,1454,-141],[-468,1497,-202],[-439,1485,-220],[-445,1518,-214],[-477,1467,-195],[-467,1494,-204],[-438,1481,-220],[215,22,66],[124,27,391],[126,29,392],[95,8,366],[113,59,398],[100,57,392],[238,18,354],[221,57,392],[208,59,397],[221,57,392],[221,4,365],[225,7,365],[160,0,365],[212,2,365],[242,14,333],[124,27,391],[109,2,365],[100,4,365],[211,4,78],[215,7,78],[214,22,65],[225,8,366],[225,7,365],[238,18,354],[221,57,392],[237,81,86],[238,18,354],[242,14,333],[243,15,311],[215,22,66],[245,25,333],[215,7,78],[225,8,366],[225,7,365],[238,18,354],[195,29,392],[242,14,333],[139,25,391],[221,57,392],[221,4,365],[160,0,365],[212,2,365],[242,14,333],[243,15,311],[109,2,365],[211,4,78],[215,7,78],[191,0,78],[214,22,65],[215,22,66],[-361,25,49],[-243,7,-179],[-140,18,-154],[-240,22,-190],[-257,59,-186],[-249,63,-192],[-240,22,-190],[-140,18,-154],[-187,14,-171],[-234,18,-189],[-238,22,-191],[-232,3,-175],[-240,4,-177],[-243,7,-179],[-143,4,-141],[-163,0,-148],[-362,18,72],[-354,8,87],[-354,7,86],[-243,7,-179],[-257,59,-186],[-268,0,43],[-341,2,91],[-362,18,72],[-359,15,50],[-358,14,50],[-351,15,30],[-350,4,87],[-354,7,86],[-232,3,-175],[-240,4,-177],[-243,7,-179],[-163,0,-148],[-341,2,91],[-336,27,120],[-335,29,122],[-354,8,87],[-350,4,87],[-354,7,86],[-359,57,113],[-257,59,-186],[-234,18,-189],[-238,22,-191]],[[-1931,1354,8],[-2202,1353,246],[-1579,961,130],[-2360,1001,384],[-2138,830,617],[-1573,829,169],[-1573,830,168],[-2054,1399,146],[-2345,1187,318],[-1817,1381,257],[-1816,1381,250],[-1984,1379,401],[-2230,1343,222],[-2024,1402,172],[-1928,1353,6],[-2200,1354,244],[-1577,958,135],[-2178,948,599],[-2257,835,521],[-1572,1039,622],[-1563,1048,609],[-1552,1061,591],[-1647,1065,682],[-1545,1068,578],[-1547,1064,582],[-1540,1075,566],[-1537,1080,556],[-1519,1029,476],[-1535,1084,550],[-1535,1086,547],[-1709,880,739],[-1582,773,597],[-1611,814,676],[-1833,750,738],[-1592,742,604],[-1748,785,753],[-1701,739,717],[-1729,807,748],[-1621,781,683],[-1625,776,685],[-1551,809,477],[-1808,1240,608],[-1727,1115,716],[-1714,1138,701],[-1605,1117,636],[-1608,1112,641],[-1808,1240,609],[-1674,1242,520],[-1604,1108,638],[-1722,1058,728],[-1603,1056,653],[-1633,985,685],[-2009,976,697],[-1804,971,770],[-2011,976,696],[-1884,925,753],[-1805,972,770],[-1815,977,768],[-1806,972,770],[-1788,995,763],[-1788,996,763],[-1670,975,712],[-1596,1305,285],[-1576,1287,286],[-1591,1303,280],[-1618,1312,291],[-1572,1285,281],[-1584,1299,273],[-1576,1293,263],[-1560,1272,263],[-1576,1293,261],[-1578,1293,254],[-1567,1273,244],[-1573,1274,231],[-1598,1296,216],[-1582,1275,216],[-1609,1297,201],[-1592,1276,200],[-1604,1277,184],[-1635,1299,170],[-1668,1344,212],[-1646,1330,207],[-1666,1343,218],[-1658,1338,238],[-1560,1271,259],[-1560,1271,258],[-1560,1270,257],[-2074,1293,576],[-2090,1278,597],[-2092,1256,616],[-2092,1276,599],[-2097,1274,600],[-2105,1251,618],[-2104,1271,601],[-2106,1247,618],[-2107,1326,505],[-2093,1340,487],[-2083,1327,515],[-2156,1252,569],[-2146,1273,558],[-2152,1256,570],[-1520,968,513],[-1518,972,507],[-1518,940,486],[-1517,942,483],[-1518,957,470],[-1619,683,611],[-1618,659,582],[-1686,609,621],[-1774,781,-175],[-1793,7,140],[-1793,6,139],[-1793,7,140],[-1793,7,140],[-1793,6,139],[-1803,2,-21],[-1800,1,-8],[-1800,1,-8],[-1807,0,1],[-1753,11,52],[-1753,34,41],[-1754,11,53],[-1754,11,52],[-1754,11,53],[-2456,742,271],[-2044,5,413],[-2044,5,414],[-2044,6,413],[-2043,5,413],[-2120,7,450],[-2119,7,450],[-2120,6,449],[-2119,7,450],[-2253,1,388],[-2268,0,364],[-2269,30,386],[-2265,3,380],[-2215,11,453],[-2215,11,453],[-2225,34,449],[-2219,23,453],[-2215,11,453],[-2215,11,453],[-2214,11,454],[-2402,1041,-880],[-2374,1026,-889],[-2506,1003,-962],[-2448,988,-985],[-2454,980,-994],[-2435,972,-996],[-2441,964,-1005],[-2418,959,-1002],[-2354,1005,-905],[-2418,958,-1002],[-2353,1003,-906],[-2417,957,-1003],[-2352,1003,-906],[-2364,876,-980],[-2417,956,-1003],[-2319,794,-931],[-2490,1,-908],[-2490,1,-908],[-2490,1,-908],[-2399,3,-844],[-2409,3,-856],[-2947,828,-509],[-2866,1044,-611],[-2914,996,-517],[-2916,1022,-563],[-2983,947,-636],[-2922,1016,-557],[-2953,814,-518],[-2987,941,-641],[-2964,970,-676],[-2891,1038,-576],[-2983,954,-647],[-2775,3,-437],[-2779,0,-452],[-2774,1002,-898],[-2744,999,-918],[-2740,1002,-912],[-2901,228,-1478],[-2944,125,-1428],[-2912,136,-1423],[-2896,149,-1424],[-2928,224,-1500],[-2928,220,-1499],[-2894,227,-1470],[-2920,219,-1492],[-3248,76,-1302],[-3293,104,-1273],[-3282,92,-1285],[-3257,78,-1304],[-3317,137,-1268],[-3298,107,-1277],[-3316,141,-1262],[-3315,136,-1263],[-3288,96,-1289],[-3264,81,-1309],[-3315,181,-1270],[-3319,142,-1274],[-3301,112,-1284],[-3318,145,-1268],[-3333,178,-1358],[-3292,100,-1296],[-3268,85,-1316],[-3320,156,-1393],[-3322,157,-1392],[-3334,184,-1367],[-3269,89,-1327],[-3323,167,-1403],[-3321,162,-1402],[-3323,163,-1401],[-3268,94,-1339],[-3320,174,-1415],[-3315,168,-1417],[-3320,170,-1413],[-3314,183,-1431],[-3311,181,-1433],[-3312,177,-1430],[-3308,177,-1433],[-3284,197,-1467],[-3282,193,-1467],[-3320,358,-1435],[-3320,359,-1429],[-3319,366,-1440],[-3298,431,-1505],[-3299,429,-1506],[-3296,432,-1509],[-3287,421,-1544],[-3287,420,-1544],[-3283,422,-1545],[-3285,418,-1547],[-3288,415,-1545],[-3283,414,-1548],[-3289,416,-1544],[-3281,419,-1548],[-3272,421,-1552],[-3273,417,-1553],[-3269,419,-1554],[-3270,417,-1555],[-3250,400,-1563],[-3247,406,-1563],[-3248,405,-1563],[-3185,388,-1562],[-3219,386,-1572],[-3219,385,-1572],[-3219,380,-1572],[-3155,364,-1567],[-3191,355,-1579],[-3188,361,-1578],[-3189,360,-1579],[-3189,355,-1579],[-3159,326,-1582],[-3157,331,-1582],[-3157,327,-1582],[-3127,295,-1579],[-3125,295,-1579],[-3086,69,-1406],[-3087,72,-1415],[-3092,71,-1412],[-3087,70,-1410],[-3094,139,-1507],[-3092,140,-1507],[-3094,75,-1421],[-3099,74,-1417],[-3103,143,-1512],[-3101,144,-1512],[-3103,79,-1426],[-3108,77,-1423],[-3119,148,-1515],[-3114,148,-1516],[-3118,82,-1428],[-3126,154,-1519],[-3129,87,-1432],[-3144,162,-1521],[-3139,161,-1522],[-3151,169,-1524],[-3166,181,-1526],[-3168,178,-1523],[-3161,105,-1442],[-3175,186,-1525],[-3203,210,-1523],[-3053,240,-1567],[-3051,241,-1568],[-3035,238,-1567],[-3034,243,-1568],[-3033,238,-1567],[-2995,154,-1488],[-3021,242,-1565],[-3021,240,-1565],[-3021,235,-1564],[-2984,241,-1542],[-2982,248,-1540],[-2987,152,-1483],[-3013,237,-1561],[-3013,233,-1560]],[[-296,-113,-1],[-295,-113,1],[-276,-146,-22],[-255,-160,-38],[-186,-202,73],[-152,-1157,-1],[-150,-1170,1],[-143,-1196,-1],[-117,-1262,-1],[-117,-1262,-1],[-110,-1275,-1],[-102,-1288,-1],[-46,363,25],[-44,368,-24],[-41,372,24],[-35,380,-22],[-35,380,22],[-34,378,-26],[-28,385,-18],[-21,365,-52],[-21,365,52],[-20,373,47],[-14,377,-47],[-12,374,-52],[-12,374,52],[-7,380,47],[-7,378,51],[-6,399,0],[-3,363,-56],[1,-1414,0],[0,-310,-135],[0,-310,135],[0,378,-52],[0,381,-47],[0,399,5],[4,399,-4],[5,399,3],[6,377,52],[7,380,-47],[7,380,47],[12,374,-52],[12,374,53],[14,377,47],[18,371,-51],[21,365,-52],[24,-1380,-6],[28,385,-18],[36,380,-22],[36,380,22],[41,372,-24],[41,372,24],[44,362,-29],[73,-1328,1],[82,-1275,-15],[87,-1262,16],[103,-1289,-1],[110,-1275,1],[128,-1236,-1],[138,-1210,-1],[147,-1183,1],[152,-1157,-1],[264,-152,32],[269,-156,-28],[287,-163,8],[296,-113,-1],[296,-113,1],[295,-113,1]],[[-1023,429,901],[-1022,444,900],[-1021,459,895],[-1010,527,879],[-1001,271,928],[-1002,271,928],[-1001,551,874],[-998,564,869],[-982,248,927],[-969,234,925],[-969,233,925],[-957,222,921],[-957,222,921],[-944,213,912],[-923,199,894],[-888,177,868],[-841,151,834],[-842,151,834],[-833,306,770],[-783,122,796],[-782,122,795],[-714,93,754],[-715,93,754],[-705,231,694],[-649,330,643],[-639,66,713],[-586,1494,597],[-585,1495,599],[-575,1482,575],[-568,1478,564],[-563,45,676],[-562,45,676],[-559,1468,552],[-541,1414,524],[-524,1376,684],[-515,189,598],[-513,1385,499],[-489,30,643],[-481,1353,474],[-459,1319,459],[-448,1266,451],[-448,1278,451],[-423,21,616],[-417,228,546],[-411,1198,760],[-383,133,554],[-291,0,569],[-290,0,569],[-290,0,569],[-275,2,585],[-264,33,564],[-251,1810,444],[-251,1820,487],[-249,1808,441],[-245,1817,447],[-235,1821,513],[-230,1805,419],[-227,1801,415],[-227,1824,517],[-223,1830,511],[-224,1838,461],[-222,11,639],[-215,1806,415],[-216,1810,418],[-212,81,572],[-202,15,658],[-197,133,555],[-198,1094,384],[-196,16,663],[-179,119,572],[-178,1852,503],[-168,1853,463],[-163,1841,536],[-156,1845,535],[-154,1841,435],[-152,1836,430],[-150,169,571],[-150,1848,533],[-151,1850,529],[-144,1865,481],[-140,1838,431],[-140,1842,435],[-138,195,571],[-138,1845,535],[-139,1864,487],[-136,1848,530],[-134,1835,429],[-134,1839,433],[-134,1863,477],[-134,1863,484],[-133,1841,536],[-130,1844,531],[-128,1846,527],[-126,33,729],[-127,1836,433],[-125,1839,533],[-127,1860,474],[-126,1860,481],[-124,33,728],[-123,1821,421],[-122,1842,528],[-120,246,570],[-121,1830,430],[-119,1183,747],[-119,1811,417],[-119,1854,470],[-118,1854,477],[-115,1797,412],[-115,1822,425],[-117,1834,530],[-114,1836,524],[-111,1847,466],[-111,1812,420],[-110,1847,472],[-109,37,742],[-109,1803,416],[-108,1841,506],[-106,1789,411],[-104,1771,406],[-100,1725,394],[-101,1785,413],[-99,1832,459],[-100,1837,503],[-93,1825,455],[-92,1715,394],[-93,1824,454],[-93,1830,499],[-88,1816,450],[-86,1822,494],[-83,1805,445],[-79,1790,439],[-75,47,770],[-63,1713,420],[-52,55,788],[5,75,832],[18,80,842],[28,83,849],[34,86,855],[40,89,859],[41,89,859],[72,1234,507],[100,182,837],[105,251,838],[121,1351,604],[124,224,827],[126,1333,546],[130,238,826],[142,279,815],[145,1338,582],[146,1382,561],[147,1385,563],[147,1385,564],[148,305,808],[153,332,804],[154,357,796]]],[[[-135,892,-273],[-213,958,-273],[-198,952,-275],[-225,956,-268],[341,1404,-265],[401,1418,-221],[545,1121,-196],[544,1118,-197],[390,1214,-276],[553,1125,-189],[552,1122,-190],[410,1183,-269],[396,1208,-275],[526,1188,-202],[443,1230,-258],[566,1138,-170],[531,1192,-196],[448,1229,-255],[582,1153,-139],[546,1204,-170],[592,1160,-117],[607,1300,0],[649,1205,27],[614,1309,49],[608,1303,5],[647,1257,67],[634,914,-50],[636,915,-48],[649,933,-27],[649,944,-29],[670,977,20],[669,988,18],[725,1105,265],[726,1110,273],[725,1113,275],[723,1121,269],[724,1113,279],[721,1122,273],[720,1115,287],[718,1116,289],[713,1117,293],[628,1120,345],[711,1118,294],[633,1015,350],[630,1017,352],[620,1020,357],[457,977,412],[683,1011,309],[687,1026,310],[582,833,-69],[584,837,-68],[604,849,-53],[631,883,-3],[717,1025,265],[719,1030,266],[718,1029,271],[720,1034,272],[718,1033,276],[717,1030,276],[719,1034,275],[714,1035,284],[-595,1619,-71],[-596,1569,-87],[-595,1570,-87],[-802,1649,147],[-829,1632,165],[-845,1629,233],[-822,1621,143],[-847,1621,244],[-820,1669,242],[-829,1632,165],[-822,1621,143],[-753,1607,52],[-755,1592,47],[-823,1618,143],[-848,1618,244],[-756,1589,47],[-820,1573,141],[-829,1622,165],[-848,1611,245],[-756,1582,47],[-756,1582,46],[-820,1567,141],[-824,1549,171],[-847,1605,245],[-673,1839,561],[-671,1840,560],[-678,1834,562],[-671,1839,562],[-727,1763,589],[-729,1756,591],[-675,1838,551],[-673,1839,560],[-671,1840,560],[-852,1672,476],[-853,1670,477],[-852,1669,486],[-851,1671,486],[-853,1662,486],[-853,1670,477],[-853,1662,486],[-853,1659,486],[-855,1562,476],[-853,1562,486],[-853,1548,477],[-855,1556,476],[-853,1556,486],[-852,1549,486],[-853,1556,486],[-852,1549,486],[-775,1630,597],[-772,1623,602],[-796,1605,570],[-825,1578,529],[-604,1826,622],[-591,1817,631],[-593,1814,634],[-594,1815,634],[-580,1805,635],[-609,1817,631],[-614,1819,628],[-706,1736,627],[-706,1736,627],[-657,1735,663],[-663,1746,655],[-669,1737,658],[-669,1739,657],[-791,1547,551],[-712,1640,663],[-711,1637,663],[-713,1640,662],[-711,1641,663],[-699,1644,669],[-698,1644,669],[-709,1640,664],[-709,1637,664],[-711,1641,663],[-720,1632,654],[-642,1731,665],[-632,1730,665],[-635,1721,668],[-629,1697,668],[-689,1636,671],[-675,1638,673],[-675,1641,673],[-689,1636,671],[-687,1636,671],[32,1943,229],[163,1959,64],[164,1958,61],[152,1944,118],[130,1974,95],[40,2002,141],[111,1942,173],[139,1941,147],[117,1970,124],[39,2001,144],[110,1940,176],[36,2017,117],[35,2023,105],[-70,2068,69],[4,2078,-135],[3,2078,-136],[-30,2092,-14],[-32,2092,-14],[-14,2094,-72],[0,2076,-142],[-1,2076,-143],[68,2036,22],[-31,2092,-20],[-16,2093,-79],[-4,2073,-150],[-14,2068,-162],[-15,2068,-162],[-19,2066,-167],[132,1992,-25],[190,1940,-56],[192,1938,-57],[219,1909,-37],[206,1923,-8],[219,1907,-43],[192,1933,-67],[179,1905,-113],[188,1933,-74],[-68,2033,-208],[-16,1938,-230],[-16,1942,-228],[-67,2039,-206],[-66,2042,-205],[-10,1953,-223],[-61,2049,-200],[-60,2050,-199],[-57,2051,-197],[-58,2051,-197],[-104,2069,59],[-131,1884,-240],[-65,1897,-240],[-250,1917,-178],[-15,2080,-142],[-38,2096,-81],[-59,2095,-24],[-58,2095,-23],[-18,2078,-149],[-39,2095,-87],[-59,2095,-29],[-33,2069,-167],[-43,2065,-175],[-87,2038,-206],[-87,2042,-205],[-86,2041,-205],[-85,2044,-203],[-133,1954,-227],[-84,2046,-202],[-131,1956,-227],[-82,2048,-201],[-81,2048,-201],[-129,1958,-227],[-80,2050,-200],[-80,2077,-138],[-232,1967,-149],[-78,2051,-199],[-245,2e3,-68],[-282,1970,-76],[-79,2078,-137],[-77,2079,-136],[-78,2089,-76],[-76,2080,-134],[-76,2090,-72],[351,1573,-191],[352,1572,-191],[407,1598,-87],[353,1572,-190],[-434,1518,-190],[-426,1535,-193],[214,22,65],[214,22,65],[215,7,78],[211,4,78],[124,27,391],[212,2,365],[124,27,391],[139,25,391],[195,29,392],[95,8,366],[109,2,365],[212,2,365],[100,57,392],[212,2,365],[221,4,365],[225,7,365],[160,0,260],[211,4,78],[212,2,365],[215,7,78],[211,4,78],[243,15,311],[238,18,354],[242,14,333],[221,4,365],[100,4,365],[109,2,365],[212,2,365],[221,4,365],[126,29,392],[238,18,354],[195,29,392],[221,4,365],[225,8,366],[225,7,365],[221,57,392],[208,59,397],[100,4,365],[191,0,78],[211,4,78],[-249,63,-192],[-257,59,-186],[-143,4,-141],[-240,22,-190],[-238,22,-191],[-234,18,-189],[-140,18,-154],[-187,14,-171],[-341,2,91],[-358,14,50],[-358,14,50],[-240,4,-177],[-163,0,-148],[-341,2,91],[-240,4,-177],[-163,0,-148],[-336,27,120],[-362,18,72],[-354,7,86],[-354,8,87],[-350,4,87],[-341,2,91],[-257,59,-186],[-243,7,-179],[-240,4,-177],[-232,3,-175],[-163,0,-148],[-240,22,-190],[-341,2,91],[-351,15,30],[-359,15,50],[-358,14,50],[-350,4,87]],[[-1588,830,20],[-2282,754,560],[-1597,679,29],[-1600,704,19],[-1594,686,33],[-2264,685,567],[-1591,696,34],[-1588,740,34],[-2230,890,598],[-2329,1115,419],[-1589,896,23],[-1919,1432,298],[-1952,1440,257],[-1580,887,37],[-1580,881,38],[-2229,883,599],[-2265,807,580],[-2276,810,573],[-2288,827,561],[-2296,1028,501],[-2289,827,560],[-1984,1387,-89],[-2284,1366,270],[-2275,1377,259],[-2290,1390,173],[-1590,1026,644],[-1572,1039,622],[-1563,1048,609],[-1552,1061,591],[-1647,1065,682],[-1545,1068,578],[-1547,1064,582],[-1537,1080,556],[-1519,1029,476],[-1535,1084,550],[-1535,1086,547],[-1836,703,730],[-1751,735,747],[-1705,690,708],[-1624,731,675],[-1629,726,677],[-1554,765,470],[-1588,714,595],[-1741,756,749],[-1721,778,743],[-1615,752,676],[-1619,747,678],[-1717,874,740],[-1595,872,661],[-1707,1214,671],[-1698,1235,652],[-1594,1213,579],[-1596,1209,584],[-1807,1320,560],[-1682,1320,458],[-1650,1172,646],[-1708,1216,670],[-1718,1218,668],[-1699,1237,650],[-1596,1216,577],[-1593,1205,581],[-1709,1172,686],[-1597,1170,601],[-1633,985,685],[-1807,969,771],[-1886,923,753],[-1808,970,771],[-1816,975,769],[-1790,993,764],[-1790,994,764],[-1673,971,715],[-1591,1303,280],[-1576,1293,263],[-1560,1272,263],[-1533,1065,331],[-1684,1375,122],[-1707,1386,139],[-1664,1357,121],[-1560,1271,259],[-1560,1268,251],[-1560,1266,248],[-1561,1263,242],[-2092,1276,599],[-2102,1252,617],[-2102,1272,601],[-2104,1248,618],[-2103,1234,621],[-2143,1358,508],[-2115,1387,471],[-2137,1376,489],[-2145,1355,508],[-1520,968,513],[-1518,972,507],[-1518,940,486],[-1517,942,483],[-1651,645,636],[-1647,612,606],[-1624,636,600],[-1614,658,604],[-1793,6,139],[-1793,7,140],[-1793,7,140],[-1793,6,139],[-1803,2,-21],[-1800,1,-8],[-1800,1,-8],[-1807,0,1],[-1753,11,52],[-1754,11,53],[-1754,11,52],[-1754,11,53],[-2455,703,290],[-2044,5,413],[-2044,5,414],[-2044,6,413],[-2043,5,413],[-2120,6,449],[-2120,7,450],[-2119,7,450],[-2119,7,450],[-2253,1,388],[-2268,0,364],[-2265,3,380],[-2215,11,453],[-2215,11,453],[-2219,23,453],[-2215,11,453],[-2215,11,453],[-2214,11,454],[-2352,880,-964],[-2506,1003,-962],[-2432,977,-990],[-2367,1020,-893],[-2374,1026,-889],[-2454,980,-994],[-2448,988,-985],[-2366,854,-986],[-2450,945,-1018],[-2369,834,-991],[-2490,1,-908],[-2490,1,-908],[-2399,3,-844],[-2409,3,-856],[-2866,1044,-611],[-2866,1044,-611],[-2983,954,-647],[-2922,1016,-557],[-2916,1022,-563],[-2891,1038,-576],[-2930,1006,-555],[-2938,994,-552],[-2948,882,-478],[-2999,815,-553],[-2999,920,-629],[-2939,993,-552],[-2948,881,-478],[-2999,813,-553],[-2775,3,-437],[-2779,0,-452],[-2774,999,-899],[-2745,997,-919],[-2688,1037,-837],[-3075,80,-1415],[-3069,82,-1416],[-3135,130,-1506],[-3094,104,-1463],[-3080,83,-1422],[-3144,135,-1510],[-3087,87,-1429],[-3182,162,-1525],[-3190,180,-1538],[-3202,196,-1542],[-3192,216,-1557],[-3357,506,-1499],[-3359,475,-1511],[-3366,492,-1505],[-3367,493,-1504],[-3350,513,-1505],[-3353,482,-1518],[-3359,499,-1511],[-3360,500,-1511],[-3339,509,-1512],[-3344,479,-1525],[-3349,496,-1519],[-3351,496,-1518],[-3322,508,-1511],[-3335,463,-1531],[-3313,403,-1541],[-3288,368,-1551],[-3248,333,-1563],[-3198,303,-1576],[-3206,320,-1576],[-3249,71,-1306],[-3282,71,-1263],[-3293,73,-1261],[-3362,122,-1350],[-3272,75,-1307],[-3301,75,-1262],[-3370,126,-1351],[-3310,82,-1262],[-3334,125,-1236],[-3279,78,-1312],[-3335,98,-1302],[-3307,78,-1265],[-3385,140,-1350],[-3375,131,-1356],[-3390,145,-1354],[-3376,137,-1364],[-3389,151,-1362],[-3390,152,-1362],[-3373,144,-1376],[-3283,92,-1341],[-3386,158,-1374],[-3387,159,-1373],[-3380,168,-1388],[-3368,176,-1407],[-3341,170,-1429],[-3334,194,-1450],[-3299,188,-1473],[-3058,234,-1596],[-3068,251,-1600],[-3036,236,-1600],[-3005,192,-1565],[-3e3,157,-1532],[-3046,253,-1604],[-3021,236,-1602],[-3030,253,-1606],[-3031,254,-1606],[-2981,159,-1532],[-3016,268,-1600],[-3019,269,-1601],[-3019,270,-1600],[-3014,236,-1601],[-2958,225,-1566],[-2984,193,-1564],[-3021,252,-1605],[-3023,253,-1606],[-2975,160,-1530],[-2996,230,-1591]],[[-45,421,-15],[0,443,15],[31,434,-15],[39,435,-6],[-21,439,-15],[39,435,8],[-271,-116,-13],[-38,435,10],[39,428,15],[-45,421,-15],[-270,-116,19],[272,-141,-19],[11,367,40],[-16,440,15],[-39,435,-8],[272,-158,23],[-53,415,-8],[-39,435,8],[39,428,15],[-39,435,-7],[0,367,-41],[48,417,-15],[-35,431,15],[-57,405,11],[270,-158,-29],[-38,435,-9],[-53,415,-8],[-11,442,15],[-39,435,7],[271,-116,-16],[267,-177,-35],[0,367,-41],[-21,439,-15],[11,442,15],[-11,442,15],[-38,435,-9],[38,435,10],[-257,-172,40],[52,414,-10],[48,417,-15],[31,434,-15],[11,442,15],[-26,437,-15],[57,406,9],[11,442,-15],[16,440,-15],[-271,-116,-13],[270,-116,19],[38,435,-10],[267,-177,35],[-39,435,-7],[-270,-116,-19],[-5,442,-15],[267,-177,35],[-50,413,15],[42,-299,-103],[11,367,40],[270,-158,-29],[0,367,-41],[267,-177,35],[0,443,15],[25,-321,103],[-39,-300,103],[38,435,-9],[-270,-116,-19],[5,442,-15],[-257,-172,-40],[50,413,15],[-5,442,-15],[39,435,-8],[270,-158,-29],[11,442,-15],[272,-158,23],[270,-116,19],[-45,421,-15],[-39,435,8],[-468,-1601,2],[-468,-1601,-3],[-318,-1526,33],[-450,-1572,26],[-94,-203,93],[-469,-1601,3],[209,-1130,-1],[221,-1092,1],[-446,-1566,29],[188,-1172,-1],[-469,-1601,2],[-469,-1601,2],[-463,-1592,-14],[-464,-1594,12],[-416,-1514,-44],[-466,-1596,10],[-461,-1572,-18],[-467,-1601,0],[99,-1295,-1],[209,-1130,-1],[10,-1378,-1],[28,-1364,-1],[-469,-1601,-3],[-469,-1601,-2],[221,-1092,1],[-469,-1601,3],[-108,-1459,1],[212,-1121,-1],[235,-998,-1],[163,-1212,-1],[231,-1042,-1],[188,-1172,-1],[233,-1025,1],[28,-1364,-1],[-459,-1587,-18],[-432,-1560,-32],[201,-1147,1],[-469,-1601,3],[127,-1262,1],[-8,-1392,1],[-108,-1459,1],[197,-1155,1],[212,-1121,-1],[94,-203,93],[88,-210,-96],[10,-1378,1],[-464,-1594,12],[-109,-1459,1],[-446,-1566,29],[-466,-1596,10],[-440,-1589,12],[163,-1212,-1],[99,-1295,-1],[183,-1180,1],[-468,-1596,-7],[-466,-1596,-10],[-469,-1601,-2],[-461,-1572,18],[-469,-1601,-3],[-383,-1572,-14],[-469,-1601,3],[-318,-1526,33],[-315,-1554,-1],[233,-1025,1],[-382,-1563,-24],[-464,-1594,12],[-466,-1596,-10],[-93,-202,-93],[10,-1378,-1],[-450,-1572,26],[-93,-202,-93],[212,-1121,-1],[-416,-1514,-44],[-450,-1572,26],[183,-1180,1],[-464,-1594,12],[-463,-1592,-14],[10,-1378,1],[-8,-1392,1],[-469,-1601,-2],[-382,-1563,-24],[-462,-1592,-14],[94,-203,93],[40,-1111,51],[91,-311,-94],[90,-314,94],[56,-1113,48],[62,-1104,-48]],[[-724,1302,400],[-459,2098,448],[-351,2071,470],[-351,2047,477],[-350,2076,486],[-415,2116,475],[-415,2116,474],[-350,2071,473],[-351,2043,499],[-415,2116,473],[-416,2111,460],[-410,2047,531],[-353,2055,501],[-371,2088,458],[-370,2098,486],[-367,2084,459],[-375,2091,457],[-379,2104,484],[-388,2109,483],[-384,2097,455],[-354,2073,495],[-358,2072,464],[-399,2102,454],[-393,2111,482],[-414,2113,482],[-350,2071,471],[-351,2077,488],[-416,2111,458],[-415,2110,457],[-425,2097,449],[-434,1521,699],[-466,1478,732],[-430,2096,448],[-755,2062,519],[-790,2054,517],[-761,2060,522],[-766,2059,523],[-791,2054,502],[-792,2052,520],[-793,2052,519],[-793,2052,518],[-794,2052,504],[-801,2038,497],[-769,2057,524],[-788,2048,526],[-1015,1445,494],[-794,2052,503],[-794,2052,502],[-1015,1445,494],[-643,2080,432],[-626,2069,427],[-897,1577,799],[-648,2081,434],[-672,2084,446],[-678,2091,474],[-612,2049,426],[-639,2077,431],[-685,2085,459],[-678,2090,473],[-677,2091,475],[-685,2086,461],[-658,2084,439],[-685,2086,460],[-678,2091,474],[-548,471,484],[-657,306,496],[-863,142,519],[-535,509,485],[-727,237,503],[-1137,29,533],[-559,446,487],[-544,480,484],[-1187,41,520],[-555,454,487],[-629,339,495],[-1221,0,553],[-1219,5,546],[-1222,0,554],[-593,389,489],[-573,421,489],[-1221,0,558],[-568,429,486],[-1220,0,558],[-1216,10,541],[-1214,15,537],[-1242,14,584],[-1242,14,579],[-1315,66,661],[-1373,113,723],[-1440,173,783],[-1513,245,837],[-1513,245,838],[-1585,326,893],[-1585,325,889],[-1585,325,890],[-1650,407,936],[-1708,484,963],[-1762,562,986],[-1877,729,995],[-1877,729,994],[-1854,753,1003],[-1873,729,985],[-1867,728,978],[-1877,727,990],[-1838,754,1013],[-1871,734,1001],[-1845,750,1012],[-1869,735,1003],[-1872,727,982],[-1855,741,968],[-1877,728,991],[-1859,705,999],[-1785,611,1013],[-1674,440,951],[-857,1415,424],[-763,209,509],[-1138,38,523],[-1221,0,553],[-1174,87,507],[-1219,0,556],[-1221,0,559],[-526,559,482],[-745,223,505],[-1068,47,539],[-1244,27,668],[-1257,53,762],[-1262,109,941],[-1263,109,942],[-1263,109,941],[-1227,217,1224],[-1196,267,1335],[-584,532,941],[-1192,274,1349],[-640,467,993],[-768,372,1091],[-1176,303,1349],[-1053,285,1268],[-1163,303,1351],[-1183,282,1352],[-566,558,923],[-1191,273,1348],[-545,606,896],[-667,441,1014],[-751,382,1079],[-862,331,1155],[-1193,273,1348],[-1161,281,1342],[-1186,280,1352],[-530,666,868],[-570,552,927],[-1158,309,1350],[-735,391,1066],[-1040,322,1288],[-1209,249,1295],[-1217,235,1265],[-1228,218,1224],[-1259,137,1022],[-1259,137,1021],[-724,487,452],[-663,1290,406],[-711,479,454],[-672,634,1009]]],[[[-227,933,-269],[-213,932,-272],[-251,931,-261],[-198,955,-274],[423,1613,173],[400,1668,220],[403,1664,159],[420,1557,131],[355,1628,461],[360,1613,461],[338,1656,457],[416,1604,369],[417,1595,363],[405,1627,375],[412,1620,367],[331,1674,444],[336,1666,450],[380,1674,325],[402,1636,366],[408,1630,358],[214,1763,442],[282,1762,351],[271,1773,347],[37,1727,593],[26,1726,596],[28,1725,598],[17,1728,593],[193,1628,643],[184,1635,646],[185,1632,647],[186,1630,648],[118,1658,648],[-61,1716,578],[100,1659,649],[104,1672,645],[105,1672,644],[98,1660,649],[101,1665,648],[102,1672,645],[103,1673,644],[-478,1548,351],[-451,1649,308],[-483,1604,289],[-442,1508,497],[-439,1525,508],[-361,1519,593],[-435,1539,515],[-435,1539,515],[-358,1529,598],[-432,1551,519],[-421,1564,531],[-265,1488,634],[-355,1536,600],[-417,1573,533],[-418,1573,533],[-310,1557,618],[-223,1514,648],[-264,1492,635],[-327,1580,602],[-353,1541,600],[-427,1566,522],[-415,1579,534],[-309,1560,618],[-223,1516,648],[-308,1601,591],[-326,1583,601],[-414,1582,533],[-403,1594,532],[6,1488,682],[1,1498,680],[-27,1404,678],[-36,1407,679],[78,2004,56],[-310,1913,121],[-308,1917,116],[-303,1923,109],[-132,2055,43],[-41,2079,-60],[-32,2078,-88],[-11,1998,-188],[-14,2021,-176],[-28,2071,-120],[-24,2061,-137],[-42,2079,-70],[-34,2078,-98],[-19,2018,-181],[-32,2069,-125],[-24,1993,-197],[-26,2016,-186],[-33,2058,-147],[-129,1966,-211],[-125,1944,-220],[-124,1969,-212],[-113,2019,-181],[-113,1951,-222],[-112,1976,-215],[-107,2023,-182],[-107,1955,-223],[-100,2039,-166],[-96,2030,-181],[-94,1987,-215],[-91,2033,-180],[-89,1966,-223],[-83,1969,-223],[-81,2050,-162],[-81,2038,-178],[-104,2051,-138],[-78,1995,-213],[-77,2040,-177],[-74,1973,-221],[-74,2054,-160],[-74,2042,-176],[-74,2063,-139],[-70,1975,-220],[-69,1998,-211],[-70,1999,-211],[-70,2055,-159],[-70,2043,-175],[-67,1976,-219],[-66,2e3,-210],[-67,2e3,-210],[-68,2056,-158],[-67,2044,-174],[-68,2065,-136],[-66,2066,-134],[86,1993,-112],[-118,2030,116],[-100,2043,95],[-91,2047,83],[-12,2061,26],[-9,2067,7],[-7,2070,-10],[12,2058,-65],[106,1999,-47],[97,2006,9],[-7,2071,-21],[10,2058,-76],[105,1999,-60],[98,2007,-4],[104,1998,-69],[102,1997,-77],[98,2007,-28],[96,1996,-91],[94,1995,-97],[78,1989,-124],[81,1991,-120],[-219,1994,127],[-212,2020,76],[-216,1997,123],[-209,2024,72],[-194,2035,58],[-185,2041,45],[-99,2073,-39],[-99,2073,-46],[-265,1979,-39],[-265,1963,-98],[-263,1981,-43],[-257,1986,-52],[-253,1971,-110],[-141,2056,-71],[-248,1993,-62],[-157,2032,-125],[-240,1979,-120],[-236,1982,-123],[-241,1997,-68],[-125,2065,-72],[-224,1987,-129],[-217,2012,-74],[-123,2066,-72],[-120,2067,-71],[-118,2068,-71],[-117,2068,-69],[362,1600,-99],[366,1597,-90],[338,1639,-102],[334,1619,-134],[378,1537,-102],[356,1592,-122],[361,1588,-114],[351,1547,-156],[375,1533,-113],[326,1613,-152],[346,1545,-165],[371,1530,-123],[332,1470,-183],[367,1529,-131],[338,1585,-156],[310,1608,-175],[329,1540,-190],[267,1547,-234],[313,1466,-206],[230,1534,-246],[285,1480,-230],[254,1513,-245],[-530,1524,3],[-514,1484,-55],[-540,1504,69],[-534,1525,17],[-523,1562,53],[-541,1460,80],[-532,1439,-11],[-540,1504,82],[-535,1526,30],[-524,1563,67],[-540,1460,92],[-495,1568,-75],[-492,1565,-90],[-489,1563,-98],[-467,1520,-153],[-415,1580,-174],[-412,1569,-181],[-465,1515,-156],[-484,1471,-123],[-437,1504,-181],[-455,1482,-167],[-410,1564,-183],[-488,1633,37],[-480,1636,-27],[-471,1627,-67],[221,4,365],[225,8,366],[225,7,365],[212,2,365],[238,18,354],[195,29,392],[242,14,333],[124,27,391],[139,25,391],[126,29,392],[109,2,365],[95,8,366],[208,59,397],[221,57,392],[113,59,398],[100,57,392],[160,0,365],[212,2,365],[109,2,365],[100,4,365],[237,81,86],[221,4,365],[225,7,365],[212,2,365],[238,18,354],[242,14,333],[243,15,311],[214,22,65],[215,22,66],[109,2,365],[211,4,78],[215,7,78],[191,0,78],[238,18,354],[242,14,333],[245,25,333],[238,18,354],[221,57,392],[212,2,365],[214,22,65],[-362,18,72],[-359,15,50],[-354,8,87],[-354,7,86],[-359,57,113],[-359,57,113],[-257,59,-186],[-359,15,50],[-351,15,30],[-140,18,-154],[-187,14,-171],[-234,18,-189],[-240,22,-190],[-238,22,-191],[-232,3,-175],[-240,4,-177],[-243,7,-179],[-143,4,-141],[-163,0,-148],[-362,18,72],[-336,27,120],[-359,57,113],[-359,57,113],[-257,59,-186],[-335,29,122],[-249,63,-192],[-140,18,-154],[-187,14,-171],[-234,18,-189],[-238,22,-191],[-351,15,30],[-341,2,91],[-354,8,87],[-350,4,87],[-354,7,86],[-361,25,49],[-362,18,72],[-268,0,43],[-341,2,91],[-362,18,72],[-358,14,50],[-350,4,87],[-354,7,86],[-232,3,-175],[-240,4,-177],[-243,7,-179],[-163,0,-148]],[[-2379,1115,358],[-2341,1155,389],[-1787,1107,-152],[-2278,971,497],[-2217,669,553],[-1633,659,60],[-1590,1026,644],[-1570,1044,618],[-1572,1039,622],[-1670,1050,700],[-1563,1048,609],[-1647,1080,675],[-1552,1061,591],[-1647,1065,682],[-1545,1068,578],[-1547,1064,582],[-1540,1075,566],[-1537,1080,556],[-1519,1029,476],[-1619,1102,644],[-1627,1079,662],[-1535,1084,550],[-1535,1086,547],[-1720,856,742],[-1599,857,662],[-1834,755,736],[-1593,746,602],[-1730,811,746],[-1749,789,752],[-1703,743,715],[-1622,785,681],[-1627,780,683],[-1704,1332,434],[-1831,1332,534],[-1721,1251,629],[-1731,1230,649],[-1741,1232,647],[-1617,1230,559],[-1728,1133,693],[-1731,1099,707],[-1633,985,685],[-1890,922,753],[-1811,969,772],[-1820,974,769],[-1792,993,764],[-1810,970,771],[-1791,994,764],[-1674,971,716],[-1789,996,763],[-1959,1417,270],[-1842,1383,382],[-1895,1411,295],[-1955,1417,277],[-1891,1410,301],[-2015,1416,157],[-2058,1402,104],[-1591,1303,280],[-1584,1299,273],[-1576,1293,263],[-1560,1272,263],[-1573,1274,231],[-1582,1275,216],[-1700,1379,98],[-1680,1362,97],[-1724,1390,113],[-1697,1379,103],[-1677,1361,102],[-1720,1390,119],[-1560,1271,259],[-1560,1271,258],[-1560,1270,257],[-2090,1278,597],[-2092,1256,616],[-2092,1276,599],[-2097,1274,600],[-2105,1251,618],[-2104,1271,601],[-2106,1247,619],[-2165,1363,474],[-2137,1391,437],[-2159,1380,455],[-2104,1391,436],[-2163,1361,480],[-2135,1389,444],[-2157,1379,462],[-1520,968,513],[-1518,972,507],[-1518,940,486],[-1517,942,483],[-1571,783,555],[-1620,687,609],[-1546,893,557],[-1688,614,618],[-1524,865,278],[-1537,926,183],[-1528,957,223],[-1540,789,228],[-1550,928,160],[-1550,714,262],[-1556,794,181],[-1538,926,180],[-2032,834,698],[-2051,773,682],[-2119,899,661],[-2076,952,679],[-2127,887,655],[-1793,7,140],[-1793,6,139],[-1793,7,140],[-1793,7,140],[-1793,6,139],[-1803,2,-21],[-1800,1,-8],[-1800,1,-8],[-1807,0,1],[-1753,11,52],[-1753,34,41],[-1754,11,53],[-1754,11,52],[-1754,11,53],[-2449,810,296],[-2044,5,413],[-2044,5,414],[-2044,6,413],[-2043,5,413],[-2120,6,449],[-2120,7,450],[-2119,7,450],[-2119,7,450],[-2253,1,388],[-2268,0,364],[-2265,3,380],[-2215,11,453],[-2215,11,453],[-2219,23,453],[-2215,11,453],[-2215,11,453],[-2214,11,454],[-2444,954,-1009],[-2387,876,-986],[-2339,790,-937],[-2448,989,-987],[-2432,978,-991],[-2395,1046,-872],[-2368,1032,-881],[-2442,996,-978],[-2500,1012,-955],[-2361,1025,-885],[-2426,984,-983],[-2373,903,-965],[-2490,1,-908],[-2490,1,-908],[-2399,3,-844],[-2409,3,-856],[-2891,1040,-576],[-2916,1024,-564],[-2866,1046,-612],[-2885,1045,-567],[-2910,1029,-555],[-2860,1051,-602],[-2916,1022,-549],[-2978,963,-640],[-2936,1001,-551],[-2937,1e3,-551],[-2956,811,-501],[-2938,999,-551],[-2998,928,-628],[-2957,810,-501],[-2775,3,-437],[-2779,0,-452],[-2774,1004,-898],[-2684,1043,-832],[-3082,78,-1417],[-3087,77,-1414],[-3093,80,-1421],[-3108,88,-1434],[-3118,93,-1440],[-3128,167,-1530],[-3123,167,-1531],[-3141,176,-1534],[-3146,190,-1541],[-3372,444,-1425],[-3373,440,-1428],[-3373,453,-1440],[-3371,453,-1433],[-3367,424,-1462],[-3348,520,-1500],[-3361,414,-1477],[-3339,509,-1539],[-3340,535,-1508],[-3341,533,-1510],[-3337,536,-1512],[-3336,412,-1517],[-3331,530,-1549],[-3331,529,-1550],[-3332,523,-1551],[-3333,524,-1549],[-3321,419,-1534],[-3315,539,-1561],[-3316,537,-1562],[-3309,538,-1566],[-3311,539,-1563],[-3313,536,-1565],[-3316,532,-1564],[-3312,531,-1567],[-3310,536,-1566],[-3296,416,-1551],[-3287,532,-1578],[-3290,526,-1579],[-3288,531,-1578],[-3288,526,-1580],[-3230,499,-1585],[-3226,504,-1581],[-3267,503,-1588],[-3264,508,-1588],[-3265,504,-1589],[-3248,357,-1561],[-3242,466,-1594],[-3240,471,-1594],[-3240,466,-1595],[-3213,421,-1597],[-3183,373,-1597],[-3144,330,-1596],[-3248,63,-1275],[-3258,63,-1274],[-3292,79,-1255],[-3267,65,-1276],[-3325,124,-1238],[-3324,127,-1232],[-3323,123,-1233],[-3307,94,-1248],[-3297,82,-1260],[-3273,68,-1280],[-3328,128,-1245],[-3310,98,-1255],[-3343,165,-1329],[-3301,86,-1267],[-3277,71,-1289],[-3331,142,-1364],[-3333,143,-1363],[-3278,75,-1300],[-3331,147,-1375],[-3333,148,-1373],[-3329,155,-1387],[-3272,85,-1330],[-3319,161,-1405],[-3315,161,-1408],[-3307,169,-1424],[-3253,96,-1369],[-3291,177,-1445],[-3239,102,-1391],[-3267,184,-1469],[-3248,193,-1489],[-3221,201,-1510],[-3177,121,-1456],[-3158,217,-1550],[-3123,133,-1494],[-3088,231,-1581],[-3065,144,-1520],[-3060,143,-1519],[-3054,237,-1591],[-3049,236,-1591],[-3022,245,-1598],[-3025,241,-1597],[-3020,241,-1597],[-3015,153,-1533],[-3016,150,-1529],[-3e3,248,-1601],[-2998,244,-1600],[-3003,155,-1534],[-2982,253,-1600],[-2971,160,-1526],[-2986,251,-1600],[-2984,246,-1599],[-2982,251,-1600],[-2982,247,-1599],[-2950,254,-1575],[-2977,254,-1597],[-2948,174,-1523],[-2977,252,-1598],[-2977,248,-1597]],[[-241,-215,-8],[-241,-215,8],[-240,-202,-7],[-238,-188,-6],[-238,-188,6],[-91,-1141,-1],[-92,-221,-75],[-89,-1152,1],[-88,-221,76],[-88,-201,-76],[-86,-1163,1],[-86,-193,76],[-68,390,-3],[-64,389,9],[-63,402,-3],[-63,402,3],[-59,401,-8],[-58,-1254,0],[-55,414,3],[-46,425,-2],[-46,425,2],[-44,423,5],[-34,435,2],[-19,443,-2],[-20,444,1],[-19,443,2],[-11,-221,96],[-7,351,-43],[-7,351,43],[0,-1418,0],[0,-1254,-22],[0,-197,-96],[0,-197,-96],[0,367,43],[0,367,43],[0,387,-38],[0,387,38],[11,-205,-96],[11,-221,96],[19,-1370,0],[19,443,-2],[20,444,-1],[19,443,2],[34,435,-1],[34,435,2],[44,423,-5],[44,423,5],[55,414,-3],[55,414,3],[59,401,-8],[63,402,-3],[64,389,-9],[64,389,9],[68,390,3],[86,-1163,1],[88,-188,75],[90,-232,75],[92,-206,-75],[238,-215,10],[238,-188,-6],[239,-229,-8],[239,-229,8],[241,-216,-8],[241,-216,8],[240,-202,-7],[240,-202,7]],[[-497,118,537],[-497,118,537],[-494,116,538],[-489,291,524],[-480,385,520],[-479,397,520],[-476,108,541],[-459,101,544],[-449,97,545],[-449,97,546],[-437,92,547],[-437,92,548],[-420,85,550],[-409,81,552],[-409,81,551],[-384,72,555],[-376,69,556],[-342,58,560],[-297,45,565],[-296,45,565],[-280,1692,502],[-280,1692,506],[-278,1693,510],[-277,1707,504],[-272,1723,499],[-270,1718,509],[-270,1722,498],[-269,1722,508],[-268,1736,502],[-262,1751,498],[-262,1752,500],[-261,1751,496],[-257,1762,497],[-257,1762,499],[-253,34,568],[-253,34,569],[-248,1780,496],[-248,1780,498],[-247,1780,495],[-247,1780,499],[-245,32,569],[-245,32,569],[-244,1774,505],[-234,1803,495],[-234,1803,497],[-233,1802,494],[-233,1803,498],[-222,1696,544],[-220,1685,469],[-217,1826,495],[-217,1826,496],[-207,24,572],[-199,1739,467],[-196,1847,494],[-197,1847,495],[-196,1847,499],[-192,21,572],[-190,1770,540],[-179,1753,548],[-175,1865,499],[-174,1864,496],[-174,1865,501],[-170,1781,466],[-160,15,573],[-160,15,573],[-158,1809,541],[-152,1878,499],[-153,1879,500],[-153,1879,502],[-139,12,574],[-139,12,574],[-133,1816,468],[-131,1890,505],[-131,1890,507],[-130,1890,504],[-115,1890,502],[-113,1829,471],[-111,1899,510],[-111,1900,512],[-111,1899,514],[-97,1242,665],[-93,1839,475],[-93,1900,507],[-94,1905,516],[-94,1905,517],[-94,1904,519],[-78,1235,672],[-75,1847,480],[-73,1907,514],[-71,1853,560],[-73,1908,515],[-70,4,575],[-60,1851,485],[-56,1910,520],[-56,1911,525],[-55,1911,521],[-56,1912,523],[-43,1907,530],[-29,1,573],[-29,1,574],[3,0,572],[32,1216,450],[32,1228,450],[44,1209,452],[44,1225,453],[108,164,541],[107,1804,535],[115,0,565],[118,0,565],[134,1801,545],[141,1782,638],[151,1800,634],[153,1858,586],[166,1857,593],[165,1856,596],[165,1857,595],[167,1856,592],[174,1794,562],[201,1842,603],[201,1843,607],[199,1842,608],[201,1843,605],[210,1829,608],[209,1829,611],[213,1815,618],[216,1814,607],[220,1802,618],[314,33,654],[341,1359,567],[407,53,686],[407,53,687],[508,84,714],[607,124,735],[607,124,734],[696,168,747],[696,168,747],[769,209,754],[785,527,716],[821,241,756],[832,268,760],[854,263,756],[854,263,757],[857,324,748],[868,273,756],[869,275,757],[871,275,756]]],[[[-216,898,-298],[350,1194,-349],[382,1237,-329],[457,1076,-304],[502,1183,-278],[389,1251,-324],[468,1091,-300],[515,1202,-265],[545,1241,-223],[559,1257,-201],[570,1268,-182],[577,1275,-168],[579,1276,-161],[616,915,-179],[636,939,-156],[655,961,-127],[671,980,-98],[683,994,-72],[684,995,-69],[690,1004,-48],[691,1009,-32],[691,1010,-28],[689,1020,-28],[687,1023,-17],[684,1014,10],[682,1024,9],[678,1013,20],[684,1014,13],[682,1014,15],[681,1024,12],[675,1023,20],[563,826,-211],[566,831,-211],[583,848,-200],[586,852,-199],[650,916,-129],[665,930,-105],[673,939,-85],[676,944,-69],[673,944,-27],[518,786,-221],[540,807,-220],[542,812,-220],[535,805,-222],[511,811,-232],[-672,1499,-85],[-868,1568,141],[-865,1569,125],[-878,1596,231],[-868,1588,130],[-788,1580,12],[-791,1564,7],[-791,1565,6],[-869,1571,144],[-878,1601,234],[-846,1637,135],[-868,1591,133],[-845,1640,137],[-868,1595,137],[-880,1634,443],[-879,1537,444],[-880,1544,443],[-880,1536,435],[-882,1544,434],[-878,1553,452],[-879,1560,451],[-826,1798,462],[-829,1797,461],[-831,1795,462],[-829,1796,463],[-834,1789,464],[-832,1793,453],[-830,1794,451],[-834,1789,464],[-856,1701,500],[-854,1701,502],[-856,1708,497],[-856,1698,501],[-854,1691,504],[-860,1665,498],[-859,1662,499],[-878,1657,439],[-879,1650,439],[-879,1658,430],[-809,1588,555],[-811,1587,552],[-762,1812,521],[-762,1812,523],[-747,1805,535],[-749,1805,535],[-733,1801,537],[-746,1808,532],[-769,1802,530],[-763,1802,533],[-757,1812,523],[-687,1692,598],[-701,1696,598],[-686,1692,598],[-716,1692,596],[-672,1684,597],[-684,1624,614],[-781,1711,572],[-790,1720,563],[-794,1710,566],[-792,1709,567],[-743,1595,616],[-742,1594,617],[-740,1591,617],[-741,1595,617],[-739,1591,618],[-728,1596,623],[-739,1594,618],[-739,1591,618],[-739,1594,619],[-751,1588,608],[-705,1590,627],[-705,1592,627],[-720,1587,624],[-720,1587,624],[-715,1598,624],[-704,1592,627],[-702,1591,627],[77,2024,73],[79,2028,29],[78,2024,75],[73,2015,96],[-62,1861,300],[-17,1959,239],[-25,1943,255],[-113,2052,39],[53,1999,136],[-49,2078,-62],[-50,2080,-77],[-51,2080,-86],[-47,2077,-115],[125,1975,73],[127,1972,75],[128,1958,99],[131,1955,97],[115,1897,176],[58,1925,-258],[-46,2062,15],[131,1986,-106],[33,2063,-117],[128,1990,-123],[40,2060,-120],[16,2068,-80],[125,1990,-143],[37,2060,-140],[46,2048,-167],[27,2062,-154],[122,1989,-161],[34,2059,-158],[12,2070,-117],[41,2046,-178],[23,2061,-164],[118,1987,-173],[115,1989,-175],[29,2057,-169],[18,2059,-169],[110,1987,-181],[123,1957,-193],[-7,2015,-235],[66,1957,-239],[-4,2019,-231],[-13,2031,-221],[-1,2022,-227],[76,1963,-229],[73,1965,-230],[2,2026,-223],[-8,2038,-212],[5,2029,-218],[-8,2047,-199],[0,2045,-200],[-248,1917,-270],[-255,1902,-278],[-252,1904,-279],[-148,2054,-24],[-156,1943,-301],[-153,1945,-301],[-147,1948,-299],[-108,2059,-188],[-95,2071,-140],[-103,2062,-182],[-112,2067,-139],[-125,2056,-180],[-167,2017,-226],[-160,2024,-223],[-150,2036,-213],[-147,2039,-211],[-144,2042,-208],[-141,2044,-205],[-136,2048,-201],[-133,2049,-198],[335,1701,-71],[336,1689,55],[313,1679,123],[307,1645,146],[-439,1577,-237],[-489,1473,-208],[238,581,398],[221,4,365],[225,8,366],[225,7,365],[195,29,392],[139,25,391],[126,29,392],[208,59,397],[113,59,398],[100,57,392],[124,27,391],[95,8,366],[225,7,365],[238,18,354],[242,14,333],[221,57,392],[214,22,65],[215,7,78],[238,18,354],[242,14,333],[221,4,365],[225,7,365],[160,0,365],[212,2,365],[195,29,392],[242,14,333],[243,15,311],[124,27,391],[139,25,391],[109,2,365],[100,4,365],[215,7,78],[211,4,78],[191,0,78],[225,8,366],[208,59,397],[-359,15,50],[-358,14,50],[-351,15,30],[-354,7,86],[-257,59,-186],[-268,0,43],[-341,2,91],[-362,18,72],[-358,14,50],[-140,18,-154],[-187,14,-171],[-234,18,-189],[-240,22,-190],[-238,22,-191],[-350,4,87],[-354,7,86],[-232,3,-175],[-240,4,-177],[-243,7,-179],[-143,4,-141],[-163,0,-148],[-336,27,120],[-354,8,87],[-341,2,91],[-350,4,87],[-354,7,86],[-238,22,-191],[-362,18,72],[-350,4,87]],[[-2353,1178,355],[-2392,1140,327],[-2341,1131,419],[-2313,1076,473],[-2394,1194,259],[-1519,1029,476],[-1535,1084,550],[-1535,1086,547],[-1841,651,726],[-1600,640,592],[-1755,680,744],[-1710,635,705],[-1628,675,674],[-1633,670,676],[-1697,1065,751],[-1710,1042,765],[-1586,1044,690],[-1646,1177,579],[-1783,1175,662],[-1687,1038,764],[-1776,955,779],[-1540,959,636],[-1685,1032,767],[-1700,1009,779],[-1709,1013,778],[-1573,1015,695],[-1576,1011,704],[-1592,1013,715],[-1579,1006,708],[-1632,1152,601],[-1775,945,780],[-1539,950,636],[-1699,999,781],[-1645,955,754],[-1575,1001,705],[-1578,996,709],[-1515,991,494],[-1561,846,648],[-1884,923,753],[-1846,1414,216],[-1829,1316,-65],[-1847,1417,206],[-1777,1326,387],[-2061,1415,202],[-1813,1405,123],[-1795,1402,176],[-1866,1421,159],[-1839,1400,72],[-2194,1344,329],[-1867,1421,159],[-1842,1400,72],[-2063,1415,204],[-2033,1420,246],[-2033,1420,247],[-2064,1415,206],[-2034,1420,248],[-2060,1401,318],[-2061,1400,320],[-2095,1403,275],[-2064,1398,325],[-2099,1401,281],[-2106,1396,291],[-1848,1407,243],[-1596,1305,285],[-1576,1287,286],[-1591,1303,280],[-1572,1285,281],[-1618,1312,291],[-1584,1299,273],[-1576,1293,263],[-1560,1272,263],[-1576,1293,261],[-1578,1293,254],[-1567,1273,244],[-1589,1295,231],[-1573,1274,231],[-1598,1296,216],[-1582,1275,216],[-1609,1297,201],[-1604,1277,184],[-1560,1271,259],[-1560,1271,258],[-2074,1300,561],[-2046,1300,559],[-2073,1295,574],[-2074,1293,576],[-2090,1278,597],[-2092,1256,616],[-2092,1276,599],[-2095,1255,616],[-2095,1275,599],[-2097,1252,617],[-2098,1243,620],[-2153,1245,581],[-2143,1267,570],[-2154,1245,580],[-2143,1267,569],[-2137,1271,569],[-2145,1276,551],[-1654,560,600],[-1630,583,595],[-1764,908,778],[-1545,913,645],[-1597,1109,63],[-1543,975,111],[-1538,966,123],[-1591,1113,74],[-1598,527,121],[-1565,780,106],[-1517,651,223],[-1543,630,405],[-1530,677,411],[-1495,757,256],[-1498,820,372],[-1525,932,153],[-1507,697,225],[-2184,937,636],[-2237,1053,568],[-2078,711,682],[-2187,928,635],[-2092,664,673],[-2194,886,634],[-2200,859,629],[-2204,849,624],[-2224,829,597],[-1793,7,140],[-1793,6,139],[-1793,7,140],[-1793,6,139],[-1803,2,-21],[-1800,1,-8],[-1800,1,-8],[-1807,0,1],[-1753,11,52],[-1754,11,53],[-1754,11,52],[-1754,11,53],[-2044,5,413],[-2044,5,414],[-2044,6,413],[-2043,5,413],[-2120,6,449],[-2120,7,450],[-2119,7,450],[-2119,7,450],[-2253,1,388],[-2268,0,364],[-2265,3,380],[-2215,11,453],[-2215,11,453],[-2219,23,453],[-2215,11,453],[-2214,11,454],[-2215,11,453],[-2432,977,-990],[-2454,980,-994],[-2448,988,-985],[-2506,1003,-962],[-2367,1020,-893],[-2374,1026,-889],[-2446,964,-1002],[-2421,954,-1001],[-2355,998,-906],[-2419,949,-1003],[-2418,947,-1004],[-2354,994,-908],[-2347,866,-970],[-2418,946,-1005],[-2347,865,-970],[-2347,862,-970],[-2490,1,-908],[-2490,1,-908],[-2399,3,-844],[-2409,3,-856],[-2421,3,-865],[-2891,1038,-576],[-2983,947,-636],[-2983,954,-647],[-2922,1016,-557],[-2996,821,-588],[-2964,970,-676],[-2866,1044,-611],[-2916,1022,-563],[-2981,859,-565],[-2775,3,-437],[-2779,0,-452],[-2774,999,-899],[-2745,997,-919],[-2688,1037,-837],[-2896,210,-1470],[-2894,220,-1474],[-3221,75,-1230],[-3229,76,-1230],[-3326,119,-1257],[-3328,143,-1352],[-3358,141,-1289],[-3235,79,-1233],[-3370,154,-1294],[-3336,147,-1356],[-3364,146,-1291],[-3375,162,-1302],[-3369,153,-1300],[-3379,172,-1318],[-3347,166,-1381],[-3382,186,-1340],[-3350,181,-1403],[-3377,178,-1338],[-3339,199,-1439],[-3378,204,-1370],[-3345,199,-1433],[-3298,220,-1482],[-3304,220,-1477],[-3355,445,-1401],[-3303,470,-1451],[-3303,445,-1477],[-3349,444,-1413],[-3237,439,-1503],[-3309,446,-1472],[-3297,469,-1462],[-3294,469,-1464],[-3294,464,-1469],[-3282,422,-1499],[-3215,416,-1521],[-3288,422,-1494],[-3247,380,-1521],[-3178,375,-1539],[-3209,332,-1535],[-3139,329,-1548],[-3118,69,-1347],[-3196,135,-1466],[-3115,72,-1359],[-3139,141,-1518],[-3195,139,-1476],[-3131,146,-1530],[-3138,145,-1527],[-3071,79,-1393],[-3111,78,-1381],[-3062,153,-1533],[-3132,152,-1537],[-3139,151,-1534],[-3071,82,-1402],[-3064,159,-1540],[-3134,158,-1543],[-3141,158,-1540],[-3071,86,-1410],[-3067,165,-1546],[-3137,166,-1547],[-3067,174,-1552],[-3144,166,-1544],[-3141,174,-1550],[-3070,181,-1557],[-3148,174,-1548],[-3145,182,-1552],[-3075,189,-1560],[-3152,182,-1549],[-3150,191,-1553],[-3079,197,-1562],[-3157,191,-1550],[-3084,204,-1563],[-2996,238,-1547],[-2983,236,-1544],[-2978,224,-1535],[-2976,233,-1539]],[[-265,-117,19],[-265,-117,-19],[-265,-92,-10],[-265,-97,-19],[-24,-1305,-62],[265,-97,-19],[-265,-97,19],[265,-97,-19],[265,-97,19],[-265,-102,20],[265,-97,19],[-265,-112,-20],[-265,-97,-19],[45,-1265,-62],[265,-92,10],[249,-98,47],[249,-98,-47],[299,-1351,1],[294,-1362,-1],[306,-1330,1],[-211,-1589,-1],[-197,-1458,37],[228,-1436,1],[-211,-1589,0],[-211,-1589,-1],[158,-1469,-1],[309,-1298,1],[60,-1415,48],[-208,-1589,0],[-211,-1589,-1],[-197,-1458,38],[-165,-1562,-11],[-211,-1589,1],[294,-1362,-1],[-196,-1436,-41],[-211,-1589,1],[-211,-1589,1],[308,-1320,-1],[-249,-98,47],[-211,-1589,-1],[-209,-1589,1],[303,-1341,-1],[281,-1382,-1],[-209,-1589,-1],[308,-1320,-1],[1,-1491,-30],[299,-1351,1],[-197,-1458,38],[61,-1458,38],[-209,-1589,1],[265,-1404,1],[-211,-1589,1],[306,-1330,1],[249,-98,47],[-249,-98,-47],[-211,-1589,1],[-211,-1589,0],[-197,-1458,38],[288,-1372,1],[-209,-1589,1],[-209,-1589,-1],[-211,-1589,1],[249,-98,-47],[-249,-98,47],[303,-1341,-1],[-249,-98,-47],[309,-1298,1],[308,-1320,1],[-211,-1589,0],[256,-1414,-1],[-211,-1589,1],[-144,-211,74],[309,-1298,1],[-249,-98,-47],[288,-1372,1],[256,-1414,-1],[-211,-1589,0],[244,-1425,-1],[143,-205,-74],[-211,-1589,0],[-211,-1589,0],[-209,-1589,1],[-211,-1589,1],[-249,-98,47],[244,-1425,1],[244,-1425,-1],[-249,-98,47],[-211,-1589,0],[-102,-970,82],[-102,-961,82],[-102,-970,-82],[12,461,-12],[40,422,40],[40,422,-40],[0,447,-40],[33,454,0],[-40,422,-40],[40,447,0],[-23,454,23],[12,461,12],[-33,454,0],[41,414,-41],[0,461,17],[-35,414,44],[-40,447,0],[-28,447,28],[-40,422,40],[0,424,-50],[0,454,33],[0,424,50],[0,424,-50],[23,454,-23],[-23,454,23],[50,424,0],[0,424,-50],[-23,454,-23],[42,422,-33],[28,447,-28],[-41,414,-41],[0,447,-40],[41,414,41],[33,422,42],[-23,454,-23],[0,461,17],[0,447,40],[0,454,33],[-40,422,40],[-16,461,0],[28,447,28],[-40,447,0],[40,422,40],[-28,447,-28],[-40,422,-40],[0,454,-33],[-40,422,-40]],[[-738,304,409],[-1027,1713,582],[-1013,1734,615],[-1085,592,1050],[-1023,1727,577],[-1011,1739,612],[-1019,1734,583],[-1045,1559,461],[-1042,1509,409],[-1042,1508,408],[-1042,1508,408],[-1042,1476,407],[-456,1491,589],[-457,1485,591],[-460,1482,552],[-456,1493,580],[-486,238,507],[-477,269,506],[-540,164,499],[-540,164,497],[-477,269,508],[-504,206,502],[-777,98,434],[-482,248,505],[-626,120,485],[-991,0,434],[-991,0,434],[-528,175,498],[-520,185,502],[-989,0,434],[-491,227,504],[-988,0,435],[-1002,4,445],[-1020,11,464],[-1047,22,495],[-1047,22,495],[-1083,40,539],[-1124,63,595],[-1166,93,662],[-1166,93,662],[-1205,128,737],[-1205,128,738],[-1238,167,816],[-1238,167,817],[-1264,208,894],[-1281,247,965],[-1281,247,966],[-1301,314,1073],[-1308,340,1105],[-1323,374,1132],[-1323,374,1131],[-1323,374,1130],[-1323,374,1131],[-1268,498,1114],[-989,1740,635],[-1017,456,1058],[-989,1740,635],[-1319,368,1131],[-1317,368,1130],[-1317,368,1130],[-1312,357,1128],[-1312,357,1128],[-1310,357,1128],[-1018,400,1061],[-1310,357,1128],[-1304,343,1120],[-1302,343,1120],[-1299,327,1102],[-1299,327,1102],[-1283,252,976],[-1268,217,911],[-1247,180,840],[-1247,180,841],[-1218,143,767],[-1219,143,768],[-1184,108,696],[-1146,79,630],[-1146,79,630],[-1107,55,572],[-1022,1507,383],[-1022,1507,383],[-1022,1507,383],[-991,0,435],[-970,153,396],[-479,259,508],[-556,153,497],[-497,217,505],[-1034,15,513],[-624,159,616],[-1068,32,591],[-1109,58,686],[-1127,73,737],[-1151,104,831],[-724,218,910],[-1180,156,971],[-1181,156,971],[-724,218,910],[-683,242,900],[-1181,156,970],[-707,225,907],[-800,200,920],[-655,267,891],[-626,313,877],[-630,304,880],[-469,1499,617],[-469,1499,617],[-641,285,885],[-1179,155,970],[-1180,156,971],[-1166,122,882],[-1159,111,851],[-1114,62,698],[-1099,50,658],[-1024,11,495],[-1023,11,496],[-1023,11,496],[-1013,7,474],[-634,2153,353],[-625,2148,346],[-632,2141,325],[-654,2154,341],[-600,2112,381],[-697,2115,324],[-611,2131,334],[-626,2128,315],[-650,2133,311],[-669,2143,324],[-631,2152,370],[-671,2153,347],[-655,2156,366],[-623,2089,308],[-663,2100,306],[-679,2148,351],[-660,2153,375],[-631,2147,380],[-608,2134,363],[-605,2122,335],[-625,2118,312],[-654,2124,307],[-677,2136,323],[-786,2059,496],[-816,2027,419],[-787,2059,496],[-814,2059,459],[-808,2059,483],[-822,2051,458],[-814,2051,488],[-788,2051,504],[-659,2040,508],[-645,2062,492],[-594,2055,474],[-620,2064,486],[-586,2033,490],[-592,2034,493],[-623,2044,502],[-620,2064,486]]],[[[120,881,-202],[-200,921,-290],[-147,885,-288],[-199,917,-290],[91,1444,-286],[-275,1438,-281],[385,1623,201],[327,1511,442],[318,1484,457],[361,1569,374],[354,1583,389],[362,1563,375],[304,1713,412],[311,1709,397],[307,1707,413],[323,1688,399],[311,1700,412],[331,1670,396],[320,1683,410],[324,1668,410],[339,1649,392],[3,1710,631],[-9,1713,632],[-3,1709,635],[-13,1710,638],[-9,1704,641],[-19,1708,642],[-20,1710,639],[-18,1706,643],[-14,1700,645],[-59,1694,660],[-59,1692,662],[-68,1691,664],[-70,1692,662],[-67,1689,665],[-53,1685,663],[-59,1692,662],[-67,1688,665],[-35,1597,673],[-26,1600,671],[-97,1731,599],[-96,1732,599],[-146,1669,634],[-147,1670,633],[238,1537,541],[273,1533,507],[248,1564,528],[229,1753,458],[209,1742,496],[221,1712,510],[232,1750,459],[246,1728,472],[212,1739,497],[225,1708,510],[250,1724,472],[233,1694,510],[236,1688,509],[240,1681,508],[-570,1512,186],[-556,1585,372],[-561,1585,362],[-561,1585,362],[-570,1570,351],[-570,1570,350],[-547,1591,377],[-561,1587,358],[-570,1572,346],[-573,1540,353],[-573,1552,349],[-575,1532,344],[-573,1522,345],[-275,1433,663],[-286,1431,658],[-283,1439,659],[-276,1436,662],[-284,1440,659],[-276,1408,664],[-273,1415,665],[-284,1411,661],[-273,1405,664],[-273,1402,664],[-100,1358,664],[-14,1386,664],[-20,1385,665],[-492,1610,431],[-483,1583,474],[-509,1589,437],[-498,1555,474],[-485,1583,471],[-484,1511,495],[-509,1491,465],[-509,1506,470],[-502,1536,474],[-530,1516,435],[-44,1829,-291],[-124,1827,-294],[-27,1873,-284],[-57,1913,-276],[-3,2011,132],[-77,2006,-238],[-127,2026,110],[-104,2052,63],[-33,2082,-19],[-35,2083,-19],[-44,2069,28],[0,2056,23],[-25,2060,-171],[-24,2060,-171],[-33,2087,-47],[-34,2087,-47],[-29,2082,-108],[-67,2024,-226],[-66,2028,-223],[-67,2032,-220],[-66,2031,-220],[-65,2035,-216],[135,2009,-50],[64,1990,135],[139,2e3,19],[141,2004,-1],[138,2009,-20],[164,1991,-47],[175,1983,-42],[171,1986,-46],[182,1954,-85],[180,1979,-41],[186,1949,-84],[183,1976,-39],[131,1951,-140],[-96,2007,-238],[-100,1995,-244],[-99,1994,-244],[-143,2050,55],[-144,2050,55],[-161,2026,96],[-163,2026,95],[-136,2054,49],[-138,2054,48],[-129,1860,-291],[-62,2088,-42],[-73,2076,6],[-42,2061,-174],[-61,2089,-51],[-63,2089,-52],[-53,2084,-111],[-49,2059,-178],[-57,2083,-115],[-74,2087,-58],[-88,2026,-225],[-87,2026,-225],[-87,2030,-223],[-86,2033,-219],[-85,2036,-216],[-84,2040,-212],[-83,2069,-150],[-82,2042,-208],[-80,2073,-142],[-79,2084,-79],[-77,2075,-136],[-77,2085,-74],[-76,2076,-134],[-76,2086,-72],[-290,1934,-183],[-286,1936,-187],[-212,1898,-261],[-277,1919,-220],[-269,1906,-240],[-284,1991,-44],[-292,1989,-61],[-291,1990,-59],[-290,1991,-58],[321,1639,-201],[338,1592,-196],[342,1586,-191],[326,1614,-205],[330,1606,-203],[322,1622,-206],[322,1625,-206],[373,1694,-128],[372,1707,-115],[380,1673,-137],[368,1722,-94],[389,1652,-138],[393,1644,-137],[379,1718,-45],[385,1710,-31],[376,1690,-128],[375,1703,-115],[383,1669,-137],[377,1720,-63],[411,1609,-115],[423,1600,-75],[419,1599,-92],[417,1601,-100],[405,1665,-53],[401,1626,-130],[405,1619,-125],[406,1622,-123],[394,1696,-21],[426,1599,-48],[424,1598,-72],[422,1628,-17],[415,1648,-5],[427,1593,-26],[426,1606,-3],[427,1597,-17],[427,1593,-26],[247,1535,-246],[274,1539,-234],[-547,1545,-108],[-543,1542,-128],[-537,1549,-154],[-531,1597,-140],[-535,1560,-165],[-537,1547,-156],[-528,1570,-179],[-531,1563,-174],[-534,1559,-167],[-523,1585,-186],[-526,1577,-183],[-521,1594,-187],[-515,1617,-186],[-510,1641,-174],[-519,1602,-188],[-520,1603,-185],[-510,1656,-152],[-497,1712,-61],[-496,1712,-69],[-496,1705,-93],[-499,1708,-40],[-442,1508,-230],[-449,1551,-226],[215,22,66],[221,4,365],[225,7,365],[212,2,365],[160,0,365],[109,2,365],[242,14,333],[124,27,391],[100,4,365],[211,4,78],[215,7,78],[191,0,78],[214,22,65],[126,29,392],[100,57,392],[195,29,392],[139,25,391],[237,81,86],[225,8,366],[225,7,365],[238,18,354],[195,29,392],[242,14,333],[243,15,311],[245,25,333],[126,29,392],[221,57,392],[208,59,397],[113,59,398],[221,4,365],[225,8,366],[225,7,365],[212,2,365],[238,18,354],[195,29,392],[242,14,333],[243,15,311],[124,27,391],[211,4,78],[215,7,78],[109,2,365],[139,25,391],[95,8,366],[100,4,365],[214,22,65],[215,22,66],[237,81,86],[215,22,66],[215,7,78],[-257,59,-186],[-351,15,30],[-240,22,-190],[-238,22,-191],[-361,25,49],[-243,7,-179],[-140,18,-154],[-187,14,-171],[-234,18,-189],[-359,57,113],[-362,18,72],[-257,59,-186],[-187,14,-171],[-234,18,-189],[-238,22,-191],[-232,3,-175],[-336,27,120],[-335,29,122],[-354,8,87],[-272,0,52],[-362,18,72],[-359,15,50],[-358,14,50],[-351,15,30],[-336,27,120],[-341,2,91],[-354,8,87],[-350,4,87],[-354,7,86],[-232,3,-175],[-240,4,-177],[-243,7,-179],[-143,4,-141],[-163,0,-148],[-359,57,113],[-359,57,113],[-234,18,-189],[-238,22,-191]],[[-1572,1039,622],[-1563,1048,609],[-1552,1061,591],[-1647,1065,682],[-1545,1068,578],[-1547,1064,582],[-1540,1075,566],[-1537,1080,556],[-1519,1029,476],[-1535,1084,550],[-1552,1106,561],[-1535,1086,547],[-1709,880,739],[-1582,773,597],[-1611,814,676],[-1833,750,738],[-1592,742,604],[-1748,785,753],[-1701,739,717],[-1621,781,683],[-1729,807,748],[-1635,804,696],[-1643,762,692],[-1625,776,685],[-1551,809,477],[-1727,1115,716],[-1605,1117,636],[-1714,1138,701],[-1625,1139,642],[-1608,1112,641],[-1604,1108,638],[-1722,1058,728],[-1603,1056,653],[-1633,985,685],[-2009,976,697],[-1804,971,770],[-2011,976,696],[-1884,925,753],[-1805,972,770],[-1806,972,770],[-1815,977,768],[-1788,995,763],[-1788,996,763],[-1689,996,721],[-1596,1305,285],[-1591,1303,280],[-1572,1285,281],[-1584,1299,273],[-1576,1293,263],[-1560,1272,263],[-1576,1293,261],[-1578,1293,254],[-1567,1273,244],[-1573,1274,231],[-1598,1296,216],[-1582,1275,216],[-1609,1297,201],[-1592,1276,200],[-1604,1277,184],[-1635,1299,170],[-1668,1344,212],[-1646,1330,207],[-1666,1343,218],[-1658,1338,238],[-1560,1271,259],[-1560,1271,258],[-1560,1270,257],[-2090,1278,597],[-2092,1276,599],[-2097,1274,600],[-2105,1251,618],[-2104,1271,601],[-2106,1247,618],[-2107,1326,505],[-2093,1340,487],[-2083,1327,515],[-2156,1252,569],[-2146,1273,558],[-2152,1256,570],[-1520,968,513],[-1518,972,507],[-1518,940,486],[-1517,942,483],[-1518,957,470],[-1619,683,611],[-1618,659,582],[-1686,609,621],[-1884,1262,628],[-1800,1245,631],[-1817,1328,448],[-1884,1261,629],[-1655,1246,537],[-1625,1264,460],[-1800,1244,632],[-1881,1254,634],[-1924,1155,699],[-1925,1156,698],[-1917,1379,306],[-1616,836,87],[-1595,872,137],[-2143,1391,233],[-2118,1397,258],[-2302,1222,355],[-2311,959,474],[-2310,952,475],[-1972,1392,53],[-1949,1399,84],[-1738,878,-154],[-1706,801,-104],[-1780,700,-208],[-1793,7,140],[-1793,6,139],[-1793,7,140],[-1793,7,140],[-1793,6,139],[-1803,2,-21],[-1800,1,-8],[-1800,1,-8],[-1807,0,1],[-1753,11,52],[-1753,34,41],[-1754,11,53],[-1754,11,52],[-1754,11,53],[-2445,650,311],[-2403,755,376],[-2404,747,375],[-2440,904,323],[-2044,5,413],[-2044,5,414],[-2044,6,413],[-2043,5,413],[-2120,6,449],[-2120,7,450],[-2119,7,450],[-2119,7,450],[-2253,1,388],[-2268,0,364],[-2265,3,380],[-2215,11,453],[-2215,11,453],[-2219,23,453],[-2215,11,453],[-2215,11,453],[-2214,11,454],[-2456,976,-997],[-2509,998,-966],[-2446,977,-994],[-2378,1021,-894],[-2443,960,-1008],[-2420,955,-1004],[-2431,959,-1006],[-2419,953,-1006],[-2320,879,-976],[-2344,792,-1008],[-2321,878,-976],[-2344,791,-1007],[-2321,877,-977],[-2344,788,-1007],[-2344,969,-936],[-2330,951,-946],[-2355,932,-984],[-2329,950,-947],[-2355,931,-984],[-2362,921,-995],[-2384,876,-1027],[-2375,898,-1015],[-2392,845,-1037],[-2384,875,-1027],[-2490,1,-908],[-2490,1,-908],[-2399,3,-844],[-2409,3,-856],[-2421,3,-865],[-2924,1009,-561],[-2918,1016,-567],[-2984,950,-650],[-2869,1037,-615],[-2894,1031,-580],[-2966,965,-678],[-3009,815,-563],[-2999,873,-549],[-2997,881,-546],[-2938,915,-459],[-2985,899,-528],[-2957,967,-532],[-2982,947,-569],[-3005,907,-603],[-2966,962,-544],[-2989,937,-579],[-2775,3,-437],[-2779,0,-452],[-2774,1002,-898],[-2744,999,-918],[-2770,1005,-892],[-2740,1002,-912],[-2911,176,-1448],[-2907,180,-1448],[-2959,155,-1457],[-3234,74,-1271],[-3244,76,-1271],[-3294,113,-1232],[-3291,96,-1320],[-3256,79,-1270],[-3266,87,-1261],[-3332,130,-1287],[-3335,138,-1283],[-3334,134,-1285],[-3298,100,-1324],[-3301,101,-1320],[-3335,134,-1293],[-3337,143,-1289],[-3337,138,-1291],[-3330,196,-1285],[-3302,104,-1331],[-3305,105,-1327],[-3329,174,-1359],[-3338,148,-1298],[-3338,144,-1300],[-3304,109,-1341],[-3307,110,-1337],[-3320,175,-1378],[-3302,115,-1353],[-3305,116,-1349],[-3298,123,-1370],[-3277,137,-1405],[-3333,363,-1457],[-3333,370,-1451],[-3334,367,-1454],[-3296,423,-1498],[-3287,426,-1500],[-3300,416,-1502],[-3331,372,-1462],[-3331,379,-1455],[-3332,375,-1458],[-3307,421,-1431],[-3296,411,-1509],[-3303,344,-1505],[-3306,345,-1501],[-3282,421,-1508],[-3287,413,-1512],[-3284,409,-1516],[-3293,342,-1513],[-3270,419,-1514],[-3275,411,-1519],[-3268,329,-1524],[-3272,329,-1522],[-3249,406,-1523],[-3254,399,-1527],[-3241,310,-1533],[-3237,377,-1534],[-3246,310,-1531],[-3227,379,-1536],[-3161,300,-1548],[-3157,303,-1548],[-3212,286,-1539],[-3217,286,-1537],[-3199,355,-1544],[-3130,274,-1547],[-3126,276,-1547],[-3181,259,-1541],[-3186,259,-1539],[-3169,328,-1548],[-3150,229,-1535],[-3103,88,-1437],[-3108,87,-1437],[-3096,69,-1377],[-3109,90,-1443],[-3114,89,-1442],[-3118,93,-1448],[-3122,92,-1447],[-3127,97,-1452],[-3132,97,-1451],[-3143,102,-1455],[-3165,115,-1461],[-3187,129,-1464],[-3197,136,-1465],[-3214,150,-1465],[-3076,178,-1519],[-3081,178,-1518],[-3009,196,-1518],[-3059,176,-1518],[-3052,244,-1536],[-2997,194,-1514],[-2993,197,-1514],[-3047,173,-1515],[-3040,241,-1533],[-2989,191,-1510],[-2986,195,-1509],[-3039,170,-1511]],[[-336,-167,-3],[-336,-167,-2],[-336,-167,1],[-336,-167,4],[-324,-296,-21],[-292,-219,69],[-290,-226,70],[-290,-219,-71],[-290,-219,71],[-290,-212,-70],[-288,-206,70],[-162,-1091,0],[-159,-1103,0],[-159,-1103,0],[-132,-1172,0],[-130,-469,-88],[-120,-1195,0],[-108,-1218,0],[-77,-1275,0],[-54,398,0],[-53,399,0],[-47,398,-27],[-47,398,27],[-45,399,26],[-27,398,-47],[-27,398,47],[-26,399,-45],[-25,416,-14],[-22,419,0],[-19,-217,111],[-14,416,25],[-8,-236,111],[-4,-238,-111],[0,-1400,-1],[-1,-238,111],[0,398,-54],[0,398,54],[0,399,52],[0,419,-22],[0,419,22],[10,-235,111],[9,-202,-111],[11,419,-19],[14,416,-25],[14,416,25],[15,-230,-111],[17,-210,-111],[19,419,11],[27,398,-47],[27,398,47],[28,416,0],[41,-1294,-12],[47,398,-27],[47,398,27],[45,399,26],[54,398,0],[57,-1309,0],[121,-1195,0],[126,-476,88],[132,-1172,0],[142,-1149,0],[147,-1137,0],[162,-1091,0],[275,-216,-75],[288,-206,-70],[290,-219,-71],[290,-219,71],[290,-219,71],[324,-296,-21],[325,-287,22],[336,-167,-4],[336,-167,-3],[336,-167,2],[336,-167,4],[336,-167,4]],[[-891,367,654],[-887,223,679],[-888,223,679],[-888,223,679],[-889,457,638],[-887,482,634],[-876,554,623],[-874,202,682],[-874,202,683],[-873,566,622],[-866,192,684],[-853,185,685],[-853,184,685],[-852,184,685],[-852,184,685],[-828,173,686],[-785,155,687],[-728,132,686],[-729,132,687],[-657,106,684],[-657,106,683],[-615,1328,512],[-573,80,678],[-566,1388,604],[-565,1449,524],[-564,1448,518],[-564,1448,519],[-565,1450,526],[-563,1394,605],[-539,1370,467],[-537,1345,467],[-536,1375,467],[-483,56,667],[-393,36,652],[-392,36,652],[-340,1267,706],[-306,22,633],[-229,15,614],[-228,1143,747],[-210,1795,611],[-201,1813,565],[-199,1818,579],[-189,1802,627],[-185,1821,601],[-182,1822,553],[-163,1813,627],[-161,1812,628],[-99,1865,524],[-93,1866,521],[-83,1865,599],[-79,1862,506],[-76,1881,538],[-74,1885,552],[-72,1863,503],[-71,1864,504],[-69,1883,535],[-67,1882,577],[-68,1886,549],[-65,0,560],[-66,0,561],[-65,0,560],[-64,1861,500],[-64,1863,502],[-61,1883,574],[-60,1857,610],[-56,1198,450],[-56,1865,606],[-56,1863,607],[-51,1866,604],[-53,1884,575],[-46,1197,450],[-47,1884,573],[-45,1859,497],[-44,1882,528],[-37,1856,496],[-36,1880,526],[-33,1881,532],[-33,1880,576],[-30,1852,495],[-29,1861,602],[-27,1881,563],[-26,1878,530],[-27,1877,574],[-24,106,548],[-25,1861,600],[-22,1846,496],[-23,1874,525],[-19,1859,599],[-20,1874,574],[-20,1879,561],[-17,1874,530],[-14,1855,598],[-15,1870,525],[-12,1852,506],[-13,1875,561],[-11,1873,551],[-8,1849,599],[-6,5,589],[-5,1868,562],[-3,1840,601],[-4,1847,506],[-3,1869,551],[3,1839,507],[4,1862,552],[6,1851,580],[13,1842,583],[13,1844,528],[12,1844,581],[17,1776,614],[17,8,599],[19,1836,529],[23,1837,557],[30,1237,733],[34,10,607],[34,1228,733],[75,16,624],[172,35,657],[219,47,669],[246,1032,701],[253,56,678],[269,61,681],[289,1304,494],[306,205,713],[312,74,691],[312,1322,633],[326,1376,547],[326,1376,548],[327,1376,553],[327,1377,555],[344,84,696],[349,86,698],[354,1248,541],[359,1263,583],[367,92,699],[379,97,701],[386,99,703],[417,111,706],[418,112,707],[419,112,706],[442,215,689],[463,342,668],[467,367,664],[467,391,660],[468,403,658],[467,452,652]]],[[[-215,931,-281],[-162,897,-279],[357,1376,-277],[420,1403,-233],[404,1186,-262],[418,1161,-252],[457,1205,-243],[466,1184,-233],[466,1202,-237],[475,1200,-231],[486,1202,-222],[471,1219,-234],[499,1206,-208],[513,1212,-188],[621,901,-14],[623,903,-13],[624,915,-14],[644,928,17],[644,940,14],[662,965,55],[660,974,50],[673,1009,92],[679,1059,126],[678,1067,118],[678,1297,343],[682,1291,365],[681,1293,366],[678,1301,357],[681,1293,372],[680,1296,373],[679,1299,374],[677,1304,364],[677,1299,377],[675,1301,378],[671,1296,386],[660,1301,391],[669,1297,388],[667,1299,389],[676,1027,283],[676,1029,286],[675,1030,288],[574,1224,471],[573,1225,471],[570,1209,474],[600,1211,461],[604,1226,456],[638,1207,442],[631,1209,447],[564,826,-41],[679,1224,398],[677,1221,406],[678,1226,405],[675,1221,410],[676,1226,408],[671,1218,415],[661,1209,424],[669,1223,417],[669,1219,419],[667,1224,420],[666,1220,421],[668,1189,405],[548,1220,-136],[565,1248,-101],[575,1261,-75],[613,1350,54],[616,1354,68],[-665,1517,-38],[-760,1581,74],[-752,1594,70],[-755,1579,64],[-755,1579,65],[-763,1590,81],[-753,1565,64],[-608,1764,598],[-611,1763,598],[-609,1763,599],[-609,1765,594],[-810,1662,511],[-813,1660,510],[-814,1657,510],[-816,1650,510],[-815,1660,500],[-813,1659,510],[-814,1657,510],[-816,1650,510],[-816,1658,501],[-815,1660,500],[-818,1560,501],[-815,1546,510],[-814,1537,509],[-815,1544,509],[-818,1544,500],[-798,1555,535],[-806,1547,523],[-809,1539,516],[-542,1747,657],[-534,1735,669],[-532,1734,669],[-530,1737,666],[-521,1724,670],[-553,1740,663],[-548,1738,666],[-662,1725,626],[-667,1714,634],[-662,1716,637],[-662,1725,626],[-649,1722,640],[-648,1722,640],[-668,1714,634],[-581,1680,689],[-603,1658,696],[-603,1659,696],[-607,1671,688],[-614,1662,691],[-678,1620,678],[-668,1627,684],[-677,1633,674],[-679,1623,677],[-678,1623,678],[-679,1623,677],[-678,1623,678],[-668,1626,683],[-680,1623,677],[-679,1622,678],[-684,1613,671],[-583,1642,701],[-582,1643,701],[-572,1614,701],[-571,1615,701],[-588,1617,700],[-652,1618,689],[-657,1619,689],[-657,1619,689],[-658,1618,688],[-657,1619,689],[-815,1557,277],[-802,1632,232],[-768,1655,158],[-791,1628,171],[-807,1553,179],[-809,1535,202],[-806,1540,179],[51,1940,227],[-73,2073,58],[-73,2077,47],[-58,2090,-11],[-6,2069,-156],[-10,2070,-158],[-9,2069,-158],[-30,2090,-35],[-21,2089,-94],[-15,2068,-163],[-30,2091,-38],[-32,2091,-39],[-19,2066,-167],[-57,2032,-222],[-60,2036,-219],[-59,2039,-215],[137,1998,95],[135,1998,99],[106,1977,156],[120,2037,-32],[114,2023,55],[120,2039,-41],[143,2002,-129],[139,2001,-137],[148,1975,-180],[156,1971,-179],[162,1968,-177],[166,1964,-176],[204,1966,-91],[206,1964,-91],[204,1963,-28],[100,1954,-236],[99,1957,-235],[98,1961,-232],[-107,2080,36],[-109,2079,35],[-87,2092,-20],[-28,2071,-163],[-44,2091,-100],[-33,2069,-167],[-59,2094,-44],[-47,2091,-104],[-50,2089,-108],[-43,2065,-175],[-79,2041,-215],[-80,2044,-211],[-79,2046,-207],[-79,2048,-204],[-78,2078,-139],[-78,2089,-76],[-77,2079,-136],[-76,2080,-134],[-76,2090,-72],[-190,1988,-244],[-190,1975,-258],[-189,1974,-259],[-161,1991,-258],[-161,1989,-258],[-161,1997,-251],[-171,2009,-221],[-223,2015,-142],[-236,1981,-211],[-235,1983,-210],[-234,1985,-208],[-260,2001,-126],[-259,2002,-125],[445,1662,-103],[461,1665,-46],[460,1667,-46],[201,1568,-306],[254,1596,-296],[420,1654,-159],[433,1667,-124],[439,1630,-149],[378,1637,-204],[-480,1560,-222],[-436,1543,-247],[-477,1556,-224],[-433,1540,-248],[-476,1561,-225],[-430,1546,-249],[-502,1608,-181],[-472,1571,-224],[221,4,365],[225,8,366],[225,7,365],[160,0,365],[212,2,365],[238,18,354],[195,29,392],[242,14,333],[243,15,311],[124,27,391],[139,25,391],[126,29,392],[109,2,365],[100,4,365],[221,57,392],[208,59,397],[215,7,78],[95,8,366],[100,4,365],[100,57,392],[100,4,365],[242,14,333],[243,15,311],[214,22,65],[109,2,365],[100,4,365],[211,4,78],[215,7,78],[191,0,78],[214,22,65],[221,4,365],[225,7,365],[160,0,365],[212,2,365],[242,14,333],[214,22,65],[215,22,66],[109,2,365],[211,4,78],[215,7,78],[242,14,333],[-238,22,-191],[-257,59,-186],[-234,18,-189],[-240,22,-190],[-238,22,-191],[-257,59,-186],[-362,18,72],[-359,15,50],[-336,27,120],[-354,8,87],[-350,4,87],[-354,7,86],[-243,7,-179],[-232,3,-175],[-240,4,-177],[-143,4,-141],[-163,0,-148],[-336,27,120],[-362,18,72],[-351,15,30],[-272,0,52],[-358,14,50],[-351,15,30],[-341,2,91],[-350,4,87],[-354,7,86],[-232,3,-175],[-240,4,-177],[-243,7,-179],[-163,0,-148],[-257,59,-186],[-140,18,-154],[-187,14,-171],[-234,18,-189],[-240,22,-190],[-238,22,-191],[-240,4,-177],[-243,7,-179]],[[-1572,1039,622],[-1563,1048,609],[-1552,1061,591],[-1647,1065,682],[-1545,1068,578],[-1547,1064,582],[-1540,1075,566],[-1537,1080,556],[-1519,1029,476],[-1535,1084,550],[-1552,1106,561],[-1535,1086,547],[-1709,880,739],[-1582,773,597],[-1611,814,676],[-1833,750,738],[-1592,742,604],[-1748,785,753],[-1701,739,717],[-1621,781,683],[-1729,807,748],[-1635,804,696],[-1625,776,685],[-1551,809,477],[-1727,1115,716],[-1605,1117,636],[-1714,1138,701],[-1625,1139,642],[-1608,1112,641],[-1604,1108,638],[-1722,1058,728],[-1603,1056,653],[-1633,985,685],[-2009,976,697],[-1804,971,770],[-2011,976,696],[-1884,925,753],[-1805,972,770],[-1806,972,770],[-1815,977,768],[-1788,995,763],[-1788,996,763],[-1689,996,721],[-1596,1305,285],[-1572,1285,281],[-1591,1303,280],[-1584,1299,273],[-1560,1272,263],[-1576,1293,263],[-1576,1293,261],[-1578,1293,254],[-1567,1273,244],[-1573,1274,231],[-1582,1275,216],[-1598,1296,216],[-1592,1276,200],[-1609,1297,201],[-1604,1277,184],[-1635,1299,170],[-1646,1330,207],[-1668,1344,212],[-1666,1343,218],[-1658,1338,238],[-1560,1271,259],[-1560,1271,258],[-1560,1270,257],[-2090,1278,597],[-2092,1276,599],[-2097,1274,600],[-2105,1251,618],[-2104,1271,601],[-2106,1247,618],[-2107,1326,505],[-2093,1340,487],[-2083,1327,515],[-2156,1252,569],[-2146,1273,558],[-2152,1256,570],[-1520,968,513],[-1518,972,507],[-1518,940,486],[-1517,942,483],[-1518,957,470],[-1619,683,611],[-1618,659,582],[-1686,609,621],[-1931,1270,619],[-1817,1328,448],[-1817,1235,632],[-1931,1269,620],[-1762,1284,533],[-1817,1235,633],[-1648,1237,522],[-1615,1273,412],[-1612,1268,417],[-1919,1242,641],[-1965,1172,685],[-1967,1172,685],[-1968,1172,684],[-1586,796,200],[-1586,793,200],[-2038,1396,320],[-2100,1410,267],[-2139,1407,220],[-2147,1404,224],[-2143,1405,221],[-2129,1408,221],[-2145,1404,222],[-2298,1257,344],[-2348,992,437],[-2302,1028,480],[-2347,981,441],[-2284,785,508],[-2284,783,507],[-2302,765,491],[-1654,794,-19],[-1654,792,-19],[-1916,1407,144],[-1939,1412,109],[-1972,1404,53],[-1982,1409,61],[-1980,1407,56],[-1979,1406,54],[-1977,1406,53],[-2153,1381,33],[-2324,1314,166],[-2322,1316,165],[-2408,1105,305],[-2424,847,363],[-2424,839,363],[-1731,859,-138],[-1766,763,-200],[-1793,7,140],[-1793,6,139],[-1793,7,140],[-1793,7,140],[-1793,6,139],[-1803,2,-21],[-1800,1,-8],[-1800,1,-8],[-1807,0,1],[-1753,11,52],[-1753,34,41],[-1754,11,53],[-1754,11,52],[-1754,11,53],[-2462,652,282],[-2044,5,413],[-2044,5,414],[-2044,6,413],[-2043,5,413],[-2120,7,450],[-2119,7,450],[-2120,6,449],[-2119,7,450],[-2253,1,388],[-2268,0,364],[-2265,3,380],[-2215,11,453],[-2215,11,453],[-2219,23,453],[-2215,11,453],[-2215,11,453],[-2214,11,454],[-2462,978,-1006],[-2394,1013,-917],[-2521,992,-985],[-2454,954,-1024],[-2380,998,-929],[-2431,950,-1020],[-2430,948,-1021],[-2429,947,-1021],[-2334,829,-992],[-2301,886,-942],[-2334,825,-992],[-2326,742,-976],[-2353,938,-972],[-2353,937,-973],[-2377,867,-1028],[-2377,866,-1028],[-2490,1,-908],[-2490,1,-908],[-2399,3,-844],[-2409,3,-856],[-2421,3,-865],[-2886,1023,-641],[-2994,942,-664],[-2914,996,-517],[-2934,1004,-590],[-2977,956,-695],[-2986,787,-520],[-3e3,843,-553],[-2978,894,-521],[-2968,902,-506],[-2983,884,-526],[-2987,934,-585],[-2980,944,-574],[-3018,867,-608],[-2775,3,-437],[-2779,0,-452],[-2774,1002,-898],[-2744,999,-918],[-2770,1005,-892],[-2740,1002,-912],[-2906,177,-1444],[-2964,151,-1454],[-2932,224,-1507],[-2923,223,-1499],[-3234,74,-1271],[-3244,76,-1271],[-3289,94,-1317],[-3256,79,-1270],[-3266,87,-1261],[-3294,113,-1232],[-3343,137,-1375],[-3363,156,-1354],[-3296,98,-1321],[-3299,99,-1318],[-3362,156,-1354],[-3333,137,-1280],[-3362,195,-1356],[-3348,143,-1381],[-3367,162,-1359],[-3366,161,-1359],[-3349,149,-1390],[-3367,168,-1367],[-3346,157,-1402],[-3364,176,-1379],[-3340,166,-1418],[-3315,183,-1455],[-3320,399,-1538],[-3337,417,-1513],[-3320,454,-1500],[-3320,455,-1500],[-3288,465,-1510],[-3289,465,-1510],[-3320,411,-1541],[-3336,428,-1516],[-3319,455,-1500],[-3288,420,-1552],[-3272,447,-1536],[-3288,464,-1511],[-3308,410,-1548],[-3307,410,-1548],[-3276,419,-1558],[-3260,446,-1542],[-3286,397,-1557],[-3285,397,-1558],[-3254,406,-1567],[-3238,433,-1550],[-3258,377,-1568],[-3225,386,-1576],[-3210,413,-1559],[-3228,352,-1577],[-3227,352,-1577],[-3194,361,-1583],[-3196,323,-1582],[-3195,323,-1583],[-3162,333,-1587],[-3150,361,-1570],[-3163,290,-1581],[-3131,301,-1584],[-3120,123,-1504],[-3120,123,-1504],[-3107,85,-1433],[-3096,69,-1377],[-3128,126,-1509],[-3127,126,-1509],[-3113,87,-1438],[-3097,142,-1514],[-3138,130,-1513],[-3137,130,-1513],[-3149,135,-1516],[-3131,94,-1447],[-3161,142,-1519],[-3174,150,-1521],[-3187,158,-1522],[-3199,167,-1522],[-3211,176,-1521],[-3231,194,-1519],[-3089,232,-1573],[-3071,229,-1573],[-3070,229,-1573],[-3039,242,-1573],[-3057,226,-1571],[-3026,240,-1571],[-3020,272,-1558],[-3018,237,-1566]],[[39,398,13],[-10,416,26],[39,398,13],[32,410,-12],[-54,454,-1],[1,431,-8],[128,-1338,-1],[-54,454,0],[159,-1293,-1],[142,-1320,-1],[207,-1103,-1],[-54,453,-1],[68,-1392,-1],[0,-202,-80],[-302,-1589,-1],[56,-1401,1],[-301,-1589,1],[173,-1265,1],[-302,-1589,0],[-302,-1589,-1],[128,-1338,-1],[-55,452,0],[-54,453,-1],[203,-1152,1],[207,-1103,-1],[-55,452,1],[-302,-1589,0],[39,398,-13],[17,383,-38],[135,-1329,1],[209,-1054,1],[203,-1152,1],[-15,-1446,0],[200,-1181,-1],[-54,453,1],[154,-1302,1],[-300,-1589,0],[-54,453,1],[-302,-1589,1],[196,-1200,1],[-54,453,1],[-302,-1589,-1],[181,-1247,-1],[200,-1181,-1],[-54,453,1],[39,398,13],[-301,-1589,-1],[-15,-1446,0],[196,-1200,1],[128,-1338,-1],[68,-1392,1],[-10,416,27],[-302,-1589,0],[-302,-1589,1],[-302,-1589,0],[25,417,-12],[56,-1401,1],[-302,-1589,0],[-54,453,1],[-302,-1589,1],[39,398,-13],[10,390,-39],[10,390,-39],[-301,-1589,-1],[-54,453,-1],[-302,-1589,-1],[79,-1383,-1],[181,-1247,-1],[1,431,-8],[-2,381,-42],[-301,-1589,1],[10,390,-39],[-54,453,1],[25,417,12],[-302,-1589,1],[154,-1302,1],[-301,-1589,1],[68,-1392,-1],[10,390,39],[196,-1200,1],[135,-1329,1],[-10,390,39],[-301,-1589,-1],[177,-1256,-1],[-302,-1589,0],[-302,-1589,1],[-19,378,-38],[196,-1200,1],[-54,453,-1],[-302,-1589,1],[0,-202,80],[181,-1247,-1],[-302,-1589,0],[-302,-1589,1],[14,387,38],[-54,454,0],[169,-1274,1],[-300,-1589,0],[-54,453,1],[39,398,13],[-54,454,1],[-301,-1589,1],[32,410,-12],[14,387,38],[17,383,-38],[-301,-1589,1],[25,417,12],[32,410,12],[-19,378,-38],[-68,-1092,49],[-63,-1093,-49],[-142,-203,-70],[-142,-203,-70],[-142,-203,70],[-142,-201,70],[-200,-254,-14],[-202,-262,-13],[-197,-264,20],[-126,-208,74],[-200,-254,14],[-200,-254,14],[-142,-202,70],[-141,-199,70],[207,-90,0],[219,-146,10],[220,-163,-12],[220,-163,12],[189,-160,-37],[126,-208,-74],[208,-176,-25],[142,-213,-70],[125,-205,-74],[124,-214,74],[142,-213,70],[207,-90,0],[207,-90,0],[220,-163,12],[201,-172,31],[220,-163,-12],[220,-163,-12]],[[-1010,0,585],[-661,188,512],[-1011,0,585],[-543,333,485],[-1010,0,586],[-524,389,483],[-521,408,481],[-650,197,508],[-639,206,506],[-561,296,489],[-577,269,493],[-1011,0,585],[-1009,0,585],[-731,143,527],[-1011,0,586],[-1011,0,586],[-1060,19,636],[-1107,41,683],[-1107,41,682],[-1170,75,740],[-1245,123,804],[-1245,123,804],[-1326,183,867],[-1326,183,866],[-1407,252,923],[-1407,252,923],[-1480,325,970],[-1480,325,971],[-482,2062,503],[-1546,398,1007],[-1546,398,1007],[-1546,398,1008],[-1608,473,1032],[-1664,544,1048],[-1707,603,1056],[-326,1951,491],[-314,1969,566],[-330,1981,565],[-1750,661,1057],[-312,1964,566],[-316,1998,546],[-332,2047,511],[-333,2046,508],[-1750,661,1058],[-1750,660,1057],[-292,1958,512],[-294,1968,510],[-332,2047,509],[-304,1995,509],[-290,1951,539],[-288,1964,535],[-290,1973,533],[-332,2047,510],[-1750,661,1058],[-1697,593,1060],[-1661,549,1061],[-1638,523,1062],[-1607,479,1045],[-552,2066,505],[-764,2059,533],[-763,2059,533],[-768,2058,535],[-768,2059,534],[-768,2059,535],[-769,2058,535],[-769,2058,535],[-769,2058,533],[-768,2059,534],[-768,2059,535],[-743,1983,490],[-649,197,510],[-583,260,496],[-546,324,488],[-539,342,485],[-591,251,496],[-565,287,492],[-1011,0,585],[-1011,0,585],[-1063,37,739],[-1099,89,912],[-1111,125,1013],[-1095,245,1293],[-641,2074,467],[-1094,245,1294],[-628,2073,451],[-606,1983,416],[-591,2032,425],[-1052,332,1460],[-638,459,1083],[-1053,332,1460],[-658,433,1109],[-747,378,1200],[-736,382,1190],[-676,415,1130],[-643,453,1089],[-1054,332,1460],[-627,2073,448],[-601,1974,415],[-1053,332,1460],[-1052,332,1459],[-628,2072,448],[-809,362,1255],[-571,2001,416],[-575,2009,417],[-613,510,1044],[-1054,332,1459],[-626,2073,449],[-627,2073,448],[-629,2073,453],[-1089,262,1326],[-1105,212,1222],[-650,2074,475],[-1104,211,1222],[-1113,157,1095],[-1111,131,1029],[-1075,48,779],[-1074,48,780],[-1075,48,780],[-1014,2,595],[-551,315,489],[-791,517,493],[-868,1406,484],[-868,1370,484],[-593,1370,425]]]];var xn=[[[124,27,391],[225,8,366],[-140,18,-154],[-163,0,-148],[-362,18,72],[-359,15,50],[-354,7,86],[-240,4,-177],[-335,29,122],[-350,4,87],[-257,59,-186],[726,1110,273],[723,1121,269],[719,1030,266],[718,1029,271],[720,1034,272],[719,1034,275],[714,1035,284],[-673,1839,561],[-671,1840,560],[-772,1623,602],[-604,1826,622],[-594,1815,634],[-609,1817,631],[-614,1819,628],[-657,1735,663],[-669,1737,658],[-669,1739,657],[-791,1547,551],[-712,1640,663],[-711,1637,663],[-699,1644,669],[-720,1632,654],[-70,2068,69],[4,2078,-135],[3,2078,-136],[-30,2092,-14],[-14,2094,-72],[-15,2080,-142],[-38,2096,-81],[-58,2095,-23],[-18,2078,-149],[-39,2095,-87],[-78,2089,-76],[139,25,391],[243,15,311],[109,2,365],[-358,14,50],[-351,15,30],[338,1656,457],[336,1666,450],[402,1636,366],[282,1762,351],[193,1628,643],[184,1635,646],[186,1630,648],[104,1672,645],[6,1488,682],[-27,1404,678],[-36,1407,679],[225,7,365],[126,29,392],[208,59,397],[160,0,365],[212,2,365],[-238,22,-191],[-232,3,-175],[-341,2,91],[-216,898,-298],[350,1194,-349],[457,1076,-304],[502,1183,-278],[389,1251,-324],[468,1091,-300],[515,1202,-265],[545,1241,-223],[570,1268,-182],[577,1275,-168],[579,1276,-161],[616,915,-179],[636,939,-156],[655,961,-127],[671,980,-98],[683,994,-72],[684,995,-69],[690,1004,-48],[563,826,-211],[566,831,-211],[586,852,-199],[650,916,-129],[665,930,-105],[673,939,-85],[676,944,-69],[518,786,-221],[540,807,-220],[535,805,-222],[511,811,-232],[-868,1568,141],[-865,1569,125],[-878,1596,231],[-868,1588,130],[-788,1580,12],[-791,1565,6],[-869,1571,144],[-878,1601,234],[-846,1637,135],[-845,1640,137],[-868,1595,137],[-880,1634,443],[-879,1537,444],[-880,1536,435],[-882,1544,434],[-878,1553,452],[-879,1560,451],[-829,1797,461],[-831,1795,462],[-834,1789,464],[-832,1793,453],[-830,1794,451],[-856,1701,500],[-856,1708,497],[-856,1698,501],[-860,1665,498],[-878,1657,439],[-879,1658,430],[-809,1588,555],[-762,1812,523],[-769,1802,530],[-794,1710,566],[-17,1959,239],[34,2059,-158],[41,2046,-178],[23,2061,-164],[29,2057,-169],[-7,2015,-235],[-4,2019,-231],[-13,2031,-221],[2,2026,-223],[-8,2038,-212],[-255,1902,-278],[-252,1904,-279],[-156,1943,-301],[-153,1945,-301],[-147,1948,-299],[-108,2059,-188],[-103,2062,-182],[-160,2024,-223],[-147,2039,-211],[-144,2042,-208],[-136,2048,-201],[238,18,354],[221,4,365],[100,4,365],[191,0,78],[-234,18,-189],[-13,1710,638],[-19,1708,642],[-67,1689,665],[-59,1692,662],[229,1753,458],[209,1742,496],[232,1750,459],[-519,1602,-188],[211,4,78],[215,7,78],[221,57,392],[-240,22,-190],[-187,14,-171],[-354,8,87],[682,1291,365],[678,1301,357],[681,1293,372],[679,1299,374],[677,1304,364],[677,1299,377],[669,1297,388],[570,1209,474],[638,1207,442],[631,1209,447],[678,1226,405],[675,1221,410],[661,1209,424],[669,1219,419],[667,1224,420],[616,1354,68],[-603,1659,696],[-678,1620,678],[-668,1627,684],[-583,1642,701],[-582,1643,701],[-572,1614,701],[-588,1617,700],[-657,1619,689],[-73,2073,58],[137,1998,95],[135,1998,99],[114,2023,55],[120,2039,-41],[143,2002,-129],[156,1971,-179],[162,1968,-177],[166,1964,-176],[204,1966,-91],[206,1964,-91],[204,1963,-28],[100,1954,-236],[99,1957,-235],[-107,2080,36],[-87,2092,-20],[-47,2091,-104],[-79,2041,-215],[-80,2044,-211],[-190,1988,-244],[-190,1975,-258],[-161,1991,-258],[-235,1983,-210],[-234,1985,-208],[-259,2002,-125],[445,1662,-103],[461,1665,-46],[460,1667,-46],[254,1596,-296],[420,1654,-159],[433,1667,-124],[439,1630,-149],[378,1637,-204],[-436,1543,-247],[-476,1561,-225],[-430,1546,-249],[195,29,392],[95,8,366],[214,22,65],[242,14,333],[-243,7,-179],[-336,27,120]],[[-1535,1086,547],[-1591,1303,280],[-1572,1285,281],[-1584,1299,273],[-1576,1293,261],[-1560,1271,258],[-2092,1256,616],[-2120,6,449],[-2269,30,386],[-2265,3,380],[-2490,1,-908],[-2409,3,-856],[-3086,69,-1406],[-3087,72,-1415],[-3092,71,-1412],[-3087,70,-1410],[-3108,77,-1423],[-1588,830,20],[-2282,754,560],[-1597,679,29],[-1600,704,19],[-2264,685,567],[-1591,696,34],[-1589,896,23],[-1919,1432,298],[-1952,1440,257],[-2276,810,573],[-2288,827,561],[-2289,827,560],[-1984,1387,-89],[-2284,1366,270],[-2275,1377,259],[-2290,1390,173],[-1707,1214,671],[-1698,1235,652],[-1594,1213,579],[-1807,1320,560],[-1682,1320,458],[-1708,1216,670],[-1699,1237,650],[-1596,1216,577],[-1576,1293,263],[-1684,1375,122],[-1707,1386,139],[-1664,1357,121],[-1560,1268,251],[-1560,1266,248],[-1561,1263,242],[-2102,1272,601],[-2143,1358,508],[-2115,1387,471],[-2137,1376,489],[-1793,6,139],[-1807,0,1],[-1753,11,52],[-2253,1,388],[-2775,3,-437],[-3190,180,-1538],[-3202,196,-1542],[-3192,216,-1557],[-3367,493,-1504],[-3288,368,-1551],[-3248,333,-1563],[-3362,122,-1350],[-3301,75,-1262],[-3370,126,-1351],[-3310,82,-1262],[-3334,125,-1236],[-3279,78,-1312],[-3335,98,-1302],[-3307,78,-1265],[-3385,140,-1350],[-3375,131,-1356],[-3390,145,-1354],[-3376,137,-1364],[-3390,152,-1362],[-3373,144,-1376],[-3386,158,-1374],[-3387,159,-1373],[-3380,168,-1388],[-3368,176,-1407],[-3341,170,-1429],[-3334,194,-1450],[-3058,234,-1596],[-3068,251,-1600],[-3021,236,-1602],[-3030,253,-1606],[-3031,254,-1606],[-2981,159,-1532],[-3014,236,-1601],[-2984,193,-1564],[-3023,253,-1606],[-2975,160,-1530],[-1890,922,753],[-1811,969,772],[-1820,974,769],[-1560,1272,263],[-1700,1379,98],[-1680,1362,97],[-1724,1390,113],[-1697,1379,103],[-1720,1390,119],[-2105,1251,618],[-2106,1247,619],[-2165,1363,474],[-2137,1391,437],[-2159,1380,455],[-2163,1361,480],[-2157,1379,462],[-1803,2,-21],[-2043,5,413],[-2219,23,453],[-2214,11,454],[-2442,996,-978],[-2500,1012,-955],[-2426,984,-983],[-2399,3,-844],[-2885,1045,-567],[-2910,1029,-555],[-2860,1051,-602],[-2916,1022,-549],[-2978,963,-640],[-2938,999,-551],[-2774,1004,-898],[-2684,1043,-832],[-3372,444,-1425],[-3373,453,-1440],[-3340,535,-1508],[-3331,530,-1549],[-3331,529,-1550],[-3332,523,-1551],[-3315,539,-1561],[-3316,537,-1562],[-3309,538,-1566],[-3313,536,-1565],[-3316,532,-1564],[-3312,531,-1567],[-3287,532,-1578],[-3290,526,-1579],[-3288,526,-1580],[-3230,499,-1585],[-3264,508,-1588],[-3265,504,-1589],[-3240,471,-1594],[-3240,466,-1595],[-3213,421,-1597],[-3258,63,-1274],[-3267,65,-1276],[-3003,155,-1534],[-2982,253,-1600],[-2982,251,-1600],[-2982,247,-1599],[-2950,254,-1575],[-2948,174,-1523],[-2977,252,-1598],[-2977,248,-1597],[-2392,1140,327],[-2341,1131,419],[-1841,651,726],[-1600,640,592],[-1755,680,744],[-1710,635,705],[-1628,675,674],[-1633,670,676],[-1710,1042,765],[-1685,1032,767],[-1700,1009,779],[-1709,1013,778],[-1576,1011,704],[-1592,1013,715],[-1579,1006,708],[-1775,945,780],[-1539,950,636],[-1699,999,781],[-1645,955,754],[-1575,1001,705],[-1578,996,709],[-1515,991,494],[-1561,846,648],[-1866,1421,159],[-2153,1245,581],[-2154,1245,580],[-1654,560,600],[-1630,583,595],[-1764,908,778],[-1545,913,645],[-1597,1109,63],[-1543,975,111],[-1591,1113,74],[-1517,651,223],[-1543,630,405],[-1530,677,411],[-1495,757,256],[-1498,820,372],[-1525,932,153],[-1507,697,225],[-2184,937,636],[-2237,1053,568],[-2078,711,682],[-2092,664,673],[-2194,886,634],[-2200,859,629],[-1800,1,-8],[-2268,0,364],[-2779,0,-452],[-3370,154,-1294],[-3375,162,-1302],[-3379,172,-1318],[-3134,158,-1543],[-3137,166,-1547],[-1535,1084,550],[-1884,1261,629],[-1924,1155,699],[-2044,5,414],[-2119,7,450],[-2215,11,453],[-2320,879,-976],[-2344,792,-1008],[-2355,932,-984],[-2329,950,-947],[-2362,921,-995],[-2421,3,-865],[-2997,881,-546],[-2985,899,-528],[-2982,947,-569],[-2966,962,-544],[-2989,937,-579],[-1967,1172,685],[-2424,847,363],[-2462,978,-1006],[-2521,992,-985],[-2454,954,-1024],[-2431,950,-1020],[-2430,948,-1021],[-2429,947,-1021],[-2377,867,-1028],[-2986,787,-520],[-3320,399,-1538],[-3320,411,-1541],[-3195,323,-1583],[-3128,126,-1509],[-3127,126,-1509],[-3138,130,-1513],[-3149,135,-1516],[-3131,94,-1447],[-3161,142,-1519],[-3187,158,-1522]],[[0,-310,-135],[0,-310,135],[-468,-1601,2],[-468,-1601,-3],[-450,-1572,26],[-446,-1566,29],[-463,-1592,-14],[-464,-1594,12],[-466,-1596,10],[-461,-1572,-18],[-469,-1601,-3],[-469,-1601,3],[-459,-1587,-18],[-432,-1560,-32],[-468,-1596,-7],[-461,-1572,18],[-466,-1596,-10],[-416,-1514,-44],[-462,-1592,-14],[63,402,-3],[45,-1265,-62],[299,-1351,1],[306,-1330,1],[228,-1436,1],[158,-1469,-1],[309,-1298,1],[60,-1415,48],[-208,-1589,0],[294,-1362,-1],[308,-1320,-1],[281,-1382,-1],[-209,-1589,-1],[1,-1491,-30],[61,-1458,38],[265,-1404,1],[288,-1372,1],[-209,-1589,1],[303,-1341,-1],[308,-1320,1],[256,-1414,-1],[244,-1425,-1],[244,-1425,1],[12,461,-12],[40,422,40],[40,422,-40],[0,447,-40],[33,454,0],[-40,422,-40],[40,447,0],[12,461,12],[-35,414,44],[-28,447,28],[0,424,50],[23,454,-23],[-23,454,23],[0,424,-50],[-23,454,-23],[28,447,-28],[0,461,17],[0,447,40],[0,454,33],[-40,422,40],[-16,461,0],[28,447,28],[-28,447,-28],[0,454,-33],[-336,-167,-3],[-336,-167,4],[-290,-219,-71],[-290,-219,71],[-290,-212,-70],[-288,-206,70],[0,398,-54],[0,398,54],[275,-216,-75],[288,-206,-70],[290,-219,-71],[290,-219,71],[336,-167,-4],[336,-167,4],[-54,454,-1],[-55,452,1],[-54,454,1]],[[-290,0,569],[-198,1094,384],[-106,1789,411],[-92,1715,394],[-52,55,788],[41,89,859],[-415,2116,475],[-388,2109,483],[-384,2097,455],[-393,2111,482],[-414,2113,482],[-793,2052,519],[-1219,5,546],[-1222,0,554],[-1214,15,537],[-1315,66,661],[-1373,113,723],[-1440,173,783],[-1513,245,837],[-1513,245,838],[-1585,326,893],[-1650,407,936],[-1708,484,963],[-1762,562,986],[-1877,729,995],[-1877,729,994],[-1854,753,1003],[-1877,727,990],[-1838,754,1013],[-1871,734,1001],[-1845,750,1012],[-1869,735,1003],[-1872,727,982],[-1855,741,968],[-1877,728,991],[-1859,705,999],[-1785,611,1013],[-1674,440,951],[-1221,0,553],[-1174,87,507],[-1221,0,559],[-1244,27,668],[-1257,53,762],[-1263,109,942],[-1227,217,1224],[-1193,273,1348],[-1217,235,1265],[-1259,137,1022],[108,164,541],[118,0,565],[151,1800,634],[167,1856,592],[174,1794,562],[201,1842,603],[201,1843,607],[199,1842,608],[201,1843,605],[210,1829,608],[209,1829,611],[213,1815,618],[220,1802,618],[314,33,654],[407,53,686],[407,53,687],[508,84,714],[607,124,735],[607,124,734],[696,168,747],[769,209,754],[785,527,716],[821,241,756],[854,263,756],[854,263,757],[857,324,748],[869,275,757],[871,275,756],[-991,0,434],[-989,0,434],[-1022,1507,383],[-970,153,396],[-634,2153,353],[-625,2148,346],[-632,2141,325],[-654,2154,341],[-697,2115,324],[-626,2128,315],[-650,2133,311],[-669,2143,324],[-671,2153,347],[-655,2156,366],[-623,2089,308],[-663,2100,306],[-679,2148,351],[-660,2153,375],[-625,2118,312],[-654,2124,307],[-677,2136,323],[-816,2027,419],[-814,2059,459],[-808,2059,483],[-822,2051,458],[289,1304,494],[-768,2059,535],[-1094,245,1294],[-1052,332,1460],[-1054,332,1460],[-1075,48,780]]];var xi=(...i)=>new F(...i),cf=pn.clamp,tl=[[0,1,3],[0,3],[1],[],[2],[]],g4=tl.map(i=>i.flatMap(e=>xn[e].map(t=>xi(...t).multiplyScalar(.001)))),lf=jc.map(i=>tl.map(e=>e.flatMap(t=>i[t].map(n=>xi(...n).multiplyScalar(.001)))));var hf=`
 attribute vec4 geom;
 attribute vec4 detail;
 uniform highp sampler2D poses;
 uniform vec4 colors[48];
 varying vec3 normalInView;
 varying vec3 tiles;
 void main(){
   int i=int(geom.w);
   vec4 a=texelFetch(poses,ivec2(0,i),0);
   vec4 b=texelFetch(poses,ivec2(1,i),0);
   vec4 c=texelFetch(poses,ivec2(2,i),0);
   vec4 p=vec4(geom.xyz*.0001,1.);
   vec3 xyz=vec3(dot(a,p),dot(b,p),dot(c,p));
   vec3 n=detail.xyz;
   int swatch=int(detail.w);
   // Lion weapons use two 12-bit octahedral coordinates in the original three bytes.
   if(swatch<0){
     swatch=-swatch-1;
     vec3 b8=detail.xyz+vec3(128.);
     vec2 uv12=(b8.xy*16.+vec2(mod(b8.z,16.),floor(b8.z/16.)))/2047.5-1.;
     n=vec3(uv12,1.-abs(uv12.x)-abs(uv12.y));
     if(n.z<0.) n.xy=(1.-abs(n.yx))*mix(vec2(-1.),vec2(1.),step(vec2(0.),n.xy));
   }
   vec3 norm=vec3(dot(cross(b.xyz,c.xyz),n),dot(cross(c.xyz,a.xyz),n),dot(cross(a.xyz,b.xyz),n));
   normalInView=normalMatrix*normalize(norm);
   tiles=colors[swatch].xyz;
   gl_Position=projectionMatrix*modelViewMatrix*vec4(xyz,1.);
 }`,uf=`
 uniform sampler2D atlas;
 uniform float rows;
 uniform bool clay;
 varying vec3 normalInView;
 varying vec3 tiles;
 vec3 sampleSwatch(float i,vec2 uv){
   vec2 slot=vec2(mod(i,8.)+.5,rows-.5-floor(i/8.));
   return texture2D(atlas,(slot+uv)/vec2(8.,rows)).rgb;
 }
 void main(){
   vec3 n=normalize(normalInView);
   if(!gl_FrontFacing)n=-n;
   vec3 rgb;
   if(clay){
     float diffuse=dot(n,normalize(vec3(-.52,.76,.45)));
     float spec=pow(max(0.,dot(n,normalize(vec3(-.55,.6,1.)))),26.);
     float edge=pow(1.-max(0.,min(1.,n.z)),2.);
     rgb=vec3(.86,.92,1.)*(.055+.44*pow(clamp(.46+.54*diffuse,0.,1.),1.48)+.19*spec+.085*edge);
   }else{
     vec2 p=n.xy*min(.48,.456/max(length(n.xy),.001));
     rgb=mix(sampleSwatch(floor(tiles.x+.5),p),sampleSwatch(floor(tiles.y+.5),p),tiles.z);
   }
   gl_FragColor=vec4(rgb,1.);
   #include <colorspace_fragment>
 }`,el=i=>(i=cf(i,0,1),i*i*(3-2*i)),Ps=(i,e,t,n,s)=>el((i-e)/(t-e))*(1-el((i-n)/(s-n)));function df(i,e){return i?i===4?Ps(e,1.1,2.6,3.5,4.65):i===3?Ps(e,4.08,4.85,5.58,6.36):(1.24*(i===1?Ps(e,4.3,4.88,5.57,6.62):Ps(e,1.45,2.67,3.4,4.6))+.95*Ps(e,9.62,10.12,10.56,11.51))/2.19:0}var ff=new _t({transparent:!0,depthWrite:!1,side:St,vertexShader:"varying vec2 p;void main(){p=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",fragmentShader:`varying vec2 p;void main(){float d=dot(p,p);gl_FragColor=vec4(.029,.039,.058,(.12*exp(-4.*d)+.11*exp(-14.*d))*(1.-smoothstep(.6,1.,d)));
 #include <colorspace_fragment>
 }`});function Jo(i,e,t,n,s=0){let r=new yt(new An(t,n),ff);return r.rotation.order="YXZ",r.rotation.x=-Math.PI/2,r.rotation.y=s,r.position.set(i,-.002,e),r}var Ls=class{constructor(e,t,n){this.hull=lf[n],this.two=n%2===0,Ea(e);let s=new DataView(e).getUint32(0,!0),r=JSON.parse(new TextDecoder().decode(new Uint8Array(e,4,s-4)));function a(p,x){let _=new p(e,s,x);return s+=_.byteLength,s=Math.ceil(s/4)*4,_}let{names:o,materials:c,count:l,rows:h,frames:u,groups:f}=r;this.meta=r,this.stride=l*12,this.keys=a(Float32Array,u*this.stride),this.current=new Float32Array(this.stride),this.poses=new Wn(this.current,3,l,Tt,Ot),this.sword=o.indexOf("Regulus_DaiDao"),this.palm=o.indexOf("Palm.R"),this.offhand=o.indexOf("Palm.L"),this.colors=Array.from({length:48},()=>new it(0,0,0,0));for(let p=0;p<c.length;p++)this.colors[p].set(c[p][0],c[p][1],0,0);if(this.mat=new _t({vertexShader:hf,fragmentShader:uf,side:St,toneMapped:!1,uniforms:{atlas:{value:t},rows:{value:h},colors:{value:this.colors},clay:{value:!1},poses:{value:this.poses}}}),this.scene=new oi,this.meshes=f.map(([p,x])=>{let _=new Gt;_.setAttribute("geom",new ft(a(Int16Array,p*4),4)),_.setAttribute("detail",new ft(a(Int8Array,p*4),4)),_.setIndex(new ft(a(Uint32Array,x),1)),_.boundingSphere=new cn(new F,6);let m=new yt(_,this.mat);return m.frustumCulled=!1,m.matrixAutoUpdate=!1,this.scene.add(m),m}),s!==e.byteLength||this.sword<0||this.palm<0)throw Error("T\u1EC7p m\xF4 h\xECnh kh\xF4ng h\u1EE3p l\u1EC7");this.shadows=[Jo(-.08,.1,1.82,1.08),Jo(-2.35,-.3,2.42,1.22,-.99)],this.scene.add(...this.shadows),this.contacts=[];for(let p=0;p<o.length;p++)if(/^(Paw|Boot)/.test(o[p])){let x=o[p].startsWith("Boot"),_=p*12,m=Jo(0,0,.52,.54);this.contacts.push(m),m.position.set(this.keys[_+3]+(x?0:.035),-.001,this.keys[_+11]+(x?.075:.055)),this.scene.add(m),m.userData.foot=x?0:1}}pose(e,t,n){let{keys:s,current:r,stride:a,mat:o,colors:c,meta:l,meshes:h,shadows:u}=this,f=Math.min(359,Math.floor(e*30)),p=e*30-f;for(let _=0,m=f*a;_<a;_++,m++)r[_]=s[m]+(s[m+a]-s[m])*p;this.poses.needsUpdate=!0,o.uniforms.clay.value=n;for(let _=0;_<l.materials.length;_++){let[,,m,d]=l.materials[_];c[_].z=df(m,e-d)}o.uniformsNeedUpdate=!0,h[0].visible=[0,1,5].includes(t),h[1].visible=[0,2,3].includes(t),h[2].visible=[0,1,4,5].includes(t);let x=h[2];if(x.matrix.identity(),t===4){let _=this.sword*12;x.matrix.set(...r.subarray(_,_+12),0,0,0,1).invert()}x.matrixWorldNeedsUpdate=!0,u[0].visible=t<2,u[1].visible=t===0||t===2;for(let _ of this.contacts)_.visible=u[_.userData.foot].visible;if(t===3)return xi(-2.125,1.139,.046);if(t===5){let _=12*this.palm,m=xi(r[_+3],r[_+7],r[_+11]);if(this.two){let w=12*this.offhand;m.lerp(xi(r[w+3],r[w+7],r[w+11]),.43)}let d=this.sword*12;return m.lerp(xi(r[d+3],r[d+7],r[d+11]),.26)}if(this.hull)return Object.assign(xi(),{hull:this.hull[t]})}};var nl=[[[-477,1454,-193],[-468,1367,-277],[-392,1417,-315],[-306,8,143],[-301,5,157],[-264,1314,-401],[-251,3,179],[-232,1708,-239],[-150,1801,-203],[-141,1789,-228],[-61,288,-281],[-61,292,-283],[-57,1729,-299],[95,5,-108],[99,2,-96],[100,20,156],[117,7,120],[130,8,88],[499,2158,179],[501,2029,403],[504,2004,419],[504,2161,163],[511,2027,406],[528,2158,136],[610,2059,324],[662,2129,170],[666,2122,221],[670,2125,205],[673,1263,386],[683,2087,220],[690,2086,208],[755,1644,-227],[766,1706,-220],[822,1405,-28],[843,1548,-156],[843,1706,-170],[851,1693,-166],[852,1678,-167],[883,1593,-105],[53,5,-106],[-411,1419,-300],[-435,1365,-307],[-449,1366,-296],[-459,1457,-214],[-48,286,-281],[114,294,-275],[113,290,-273],[-1408,1091,962],[110,5,120],[-193,1766,-216],[-138,1795,-222],[-154,1795,-213],[709,1262,334],[699,1212,345],[699,1207,330],[-101,1737,-291],[-173,1568,-386],[-125,1739,-284],[-93,1559,-397],[94,1016,937],[112,994,935],[295,1042,834],[280,999,849],[270,996,857],[167,953,917],[115,976,935],[79,957,930],[130,933,913],[94,15,154],[-204,4,-31],[-17,1327,-421],[-419,1858,310],[-418,1858,312],[131,9,88],[47,5,-105],[99,6,-108],[98,7,-109],[-287,4,175],[-200,8,-38],[-209,4,-29],[-303,8,133],[-309,9,153],[-407,1360,-327],[-49,290,-283],[124,12,121],[105,5,-100],[-279,15,214],[-206,5,-32],[-291,14,208],[-164,1746,-260],[-184,1745,-247],[-190,1775,-208],[115,11,131],[103,3,-96],[81,0,65],[101,7,-108],[103,10,-108],[43,6,-105],[-307,9,166],[708,1266,337],[106,4,-96],[91,14,154],[130,8,98],[-282,14,213],[-214,20,-32],[92,2,-100],[-253,9,202],[-304,6,144],[-134,1563,-396],[20,1060,939],[-74,1045,952],[-56,1017,953],[129,11,109],[126,7,109],[102,10,-109]],[[-1029,1489,816],[-1029,1491,816],[-1025,1509,792],[-1022,1448,865],[-992,1401,930],[-928,1320,954],[-918,1294,947],[-676,2261,528],[-492,1359,-291],[-480,2642,-321],[-362,2996,48],[-306,8,143],[-306,380,496],[-303,9,132],[-301,5,157],[-268,3095,-306],[-254,3097,77],[-254,3121,-243],[-251,3,179],[-230,3092,-423],[-227,2744,-639],[-199,3096,138],[-74,295,-339],[81,0,65],[95,5,-108],[99,2,-96],[100,3016,-767],[100,20,156],[117,7,120],[128,2768,-865],[171,2480,-924],[219,3153,-708],[223,3323,-541],[227,3269,-598],[263,2438,-937],[341,2256,-908],[1329,3207,225],[1400,1845,30],[1403,2216,-821],[1494,2381,-833],[1666,3144,245],[1673,3145,242],[1675,3139,245],[1702,3029,-701],[1725,3156,-603],[1742,3265,-324],[1759,3237,-385],[1764,3232,-381],[1816,3112,135],[1818,3107,139],[1836,2512,-5],[1838,2789,-703],[1845,2813,45],[1851,2356,-718],[1877,2917,-608],[1880,2912,-604],[1909,2396,-661],[1942,2568,-626],[1944,2370,-468],[1967,2490,-533],[1971,2655,-512],[1974,2524,-472],[-383,1377,-439],[-155,382,-312],[-291,14,208],[92,2,-100],[-209,4,-29],[-214,20,-32],[130,8,98],[47,5,-105],[278,1016,872],[164,971,939],[274,1032,887],[159,989,955],[256,1054,913],[151,1014,973],[140,1049,990],[29,1563,1027],[-26,1581,1017],[-50,1443,1068],[5,1423,1076],[17,1336,1085],[156,1257,1015],[-21,1254,1072],[33,1231,1075],[55,1129,1045],[80,1046,1005],[104,990,967],[-296,16,206],[-936,1331,955],[-981,1383,943],[-980,1385,944],[-1009,1423,902],[-1028,1468,840],[-1022,1517,781],[-1022,1518,781],[106,4,-96],[-206,5,-32],[-282,14,213],[-298,11,121],[-307,9,166],[-151,1426,-580],[138,302,-326],[129,11,109],[101,7,-108],[110,5,120],[-204,4,-31],[-309,9,153],[-304,6,144],[-303,8,133],[-200,8,-38],[-879,1511,479],[-859,1150,482],[115,11,131],[131,9,88],[103,3,-96],[91,14,154],[-310,12,166],[-287,4,175],[126,7,109],[99,6,-108],[105,5,-100],[-279,15,214],[-253,9,202],[53,5,-106],[43,6,-105],[-302,21,208],[94,15,154],[124,12,121],[-842,1023,521],[-843,1027,520],[-869,1991,553],[-980,1383,944],[-1010,1422,900],[-1010,1423,900],[-1028,1470,841]],[[130,8,98],[106,4,-96],[105,5,-100],[101,7,-108],[-200,8,-38],[-304,6,144],[875,1524,124],[874,1513,206],[871,1543,179],[882,1532,159],[882,1534,163],[880,1540,162],[879,1540,159],[754,1455,452],[766,1453,440],[766,1459,436],[763,1416,440],[761,1421,444],[188,1813,-187],[-349,1384,-463],[-109,1435,-587],[322,1551,-537],[348,1537,-512],[392,1561,-471],[398,1568,-463],[-507,1358,-259],[-383,1377,-439],[-151,1426,-580],[97,1490,-608],[283,1545,-561],[357,1565,-505],[362,1573,-497],[-397,1471,-382],[-190,1515,-525],[-191,1514,-525],[-189,1519,-523],[37,1573,-564],[38,1578,-560],[209,1628,-525],[210,1625,-528],[209,1624,-529],[281,1662,-469],[281,1659,-473],[245,1680,-452],[-74,299,-340],[-74,295,-338],[-155,382,-312],[138,302,-326],[213,383,-288],[-647,2232,447],[-646,2232,449],[-628,2235,444],[107,6,-96],[129,11,109],[110,5,120],[43,6,-105],[-309,9,153],[-206,5,-32],[-204,4,-31],[-253,9,202],[-287,4,175],[873,1533,125],[869,1545,178],[874,1476,185],[879,1503,137],[-879,1511,479],[-859,1150,482],[-709,2207,479],[-709,2207,478],[-878,1867,505],[-712,2203,481],[-713,2203,480],[-712,2204,480],[53,5,-106],[91,14,154],[-209,4,-29],[-291,14,208],[-303,8,133],[-298,11,121],[126,7,109],[98,7,-109],[103,3,-96],[-248,0,130],[-310,12,166],[113,1014,938],[88,1007,941],[82,1035,961],[72,1065,980],[96,1066,973],[-63,1436,1043],[-38,1437,1040],[-51,1352,1054],[-77,1344,1053],[-35,1252,1047],[-10,1253,1043],[-61,1245,1046],[-13,1155,1021],[-39,1148,1020],[100,20,156],[131,9,88],[99,6,-108],[47,5,-105],[-302,21,208],[-282,14,213],[-307,9,166],[-214,20,-32],[783,1292,313],[270,1022,867],[-60,1031,968],[266,1038,882],[254,1035,891],[239,1034,899],[-66,1047,977],[258,1061,899],[246,1059,909],[231,1058,916],[-75,1071,989],[269,1123,897],[144,1573,953],[131,1574,960],[115,1576,965],[-99,1598,985],[-200,1587,980],[168,1591,924],[155,1593,931],[162,1592,928],[162,1598,919],[123,1442,1006],[109,1442,1014],[93,1443,1018],[-121,1463,1036],[134,1359,1016],[121,1359,1023],[104,1360,1028],[-211,1372,1040],[136,1259,1015],[120,1259,1020],[141,1162,991],[-172,1182,1020],[124,12,121],[115,11,131],[94,15,154],[92,2,-100],[-296,16,206],[-279,15,214],[874,1533,127],[876,1529,126],[877,1525,127],[769,1453,436],[870,1487,222],[-842,1023,521],[-843,1027,520],[-516,2255,390],[-517,2255,389],[-516,2255,393],[-525,2258,394],[-528,2258,393],[-526,2258,392],[-528,2258,392],[-526,2258,395],[-869,1991,553],[-810,2073,535],[-810,2073,534],[-809,2073,536],[-936,1331,955],[-981,1383,943],[-980,1385,944],[-980,1383,944],[-1010,1423,900],[-1010,1422,900],[-1009,1423,902],[-1028,1468,840],[-1028,1470,841],[-1028,1470,840],[-1022,1517,781],[-1022,1518,781]],[[-347,502,29],[-347,497,32],[-342,546,25],[-339,542,57],[-339,489,82],[-333,536,88],[-331,532,95],[-324,478,-128],[-324,564,54],[-320,567,-37],[-320,474,-135],[-315,515,-143],[-315,556,95],[-310,513,-151],[-309,509,-153],[-297,537,-147],[-292,532,-155],[-289,526,-159],[-179,-70,85],[-168,-77,84],[-167,-77,84],[-166,-77,86],[-165,-39,155],[-165,-40,155],[-163,-38,157],[-163,-38,157],[-163,-38,157],[-160,-77,83],[-153,-48,156],[-148,-55,-84],[-148,-50,152],[-129,-77,-83],[-127,-39,-153],[-126,-38,-156],[-125,-38,-156],[-122,-77,-82],[-121,714,-24],[-117,-49,-153],[-116,-48,-154],[-110,-49,-151],[-110,706,37],[-96,713,27],[-95,681,103],[-84,677,-119],[-83,718,-26],[-77,685,103],[-76,647,130],[-66,681,-118],[-52,704,35],[-44,685,85],[-40,652,121],[-38,697,43],[-32,610,140],[-32,687,-85],[-30,625,-164],[-14,655,94],[-9,646,-140],[-8,657,-116],[17,402,180],[39,291,188],[44,344,-190],[46,305,-193],[341,73,126],[342,72,125],[354,45,95],[360,5,-3],[360,6,31],[360,91,-119],[360,96,112],[361,37,77],[361,91,-118],[369,79,88],[381,179,63],[384,30,-19],[385,29,-8],[385,200,-57],[385,199,-57],[386,199,39],[386,199,40],[389,43,-30],[391,42,13]],[[-395,462,8],[-394,478,32],[-393,458,39],[-390,430,2],[-386,469,-89],[-378,414,-84],[-179,-69,86],[-178,-70,85],[-178,-70,86],[-155,-82,84],[-129,-78,-82],[-102,-99,83],[-101,949,-859],[-80,1080,775],[-77,1086,776],[-74,896,871],[-72,1091,772],[-65,1045,-804],[-25,572,-973],[-19,-112,82],[-5,1196,-668],[-1,1201,-668],[3,1205,-663],[12,912,-997],[17,917,-1001],[47,854,1007],[48,1087,912],[54,458,984],[62,970,-974],[63,845,-1030],[77,320,960],[93,470,-1072],[98,473,-1077],[106,1039,946],[108,1120,882],[122,654,1076],[122,1210,-807],[127,1214,-802],[127,1105,900],[178,344,-1059],[180,272,-1036],[183,272,1023],[187,1206,-794],[188,273,1028],[197,566,-1082],[198,597,1081],[202,572,-1081],[210,841,1022],[229,149,-978],[233,884,-991],[234,150,-983],[235,286,-1047],[250,466,1067],[278,205,975],[299,1043,845],[309,203,975],[314,447,-1040],[331,954,897],[349,1014,-826],[356,494,1017],[362,168,919],[368,589,-1006],[382,45,-806],[384,45,-807],[389,51,-808],[396,165,-903],[403,38,-715],[407,885,825],[408,136,849],[410,641,957],[421,47,-579],[431,213,901],[444,107,719],[456,628,-917],[459,258,886],[476,324,-898],[482,492,804],[484,261,851],[487,378,-893],[504,240,-732],[505,219,703],[511,304,-738]],[[105,-698,39],[104,-698,40],[-46,-467,-18],[104,-697,38],[-54,-404,-33],[698,66,75],[699,69,73],[698,69,71],[696,65,78],[696,69,78],[696,69,68],[328,-610,80],[358,-586,16],[365,-584,80],[141,-700,34],[34,-677,39],[206,-668,16],[210,-670,80],[34,-677,41],[272,664,80],[320,638,79],[374,585,84],[378,595,80],[210,692,80],[699,65,73],[696,65,68],[-548,242,339],[-544,220,355],[-542,196,362],[-548,218,349],[-58,680,-55],[-35,676,-64],[-104,678,-37],[-104,680,-36],[-81,682,-46],[-409,525,101],[-409,528,104],[-395,550,140],[-412,525,106],[-408,535,125],[-505,27,403],[-470,-22,396],[-528,68,389],[-509,25,395],[-524,51,392],[-514,386,302],[-517,37,394],[-518,55,403],[-521,71,401],[-499,304,351],[-483,26,417],[-472,26,419],[-476,34,418],[-512,41,404],[-474,15,416],[-479,20,417],[-521,372,308],[-520,383,290],[-525,282,354],[-526,371,297],[-484,33,417],[-462,19,416],[166,577,-129],[-199,677,25],[98,638,-121],[165,578,-129],[108,627,-125],[110,630,-124],[-210,675,35],[82,644,-114],[93,628,-123],[-191,683,37],[-198,680,27],[-378,568,192],[-377,568,192],[247,-712,41],[246,-712,42],[289,-693,39],[316,-678,42],[316,-678,38],[342,-663,42],[365,-648,42],[366,-648,39],[399,-624,38],[409,-616,42],[425,-603,38],[425,-603,42],[354,-656,38],[260,-706,38],[238,-715,41],[238,-715,42],[237,-715,41],[238,-715,38],[237,-715,38],[174,-678,80],[174,-668,15],[178,-678,80],[-90,-551,49],[-90,-551,51],[267,725,38],[294,712,41],[294,712,38],[293,712,42],[351,680,38],[351,680,42],[376,663,41],[396,648,38],[396,648,42],[412,636,38],[439,613,38],[439,613,42],[364,671,38],[262,727,41],[237,737,39],[239,737,39],[177,700,80],[170,700,80],[238,737,38],[237,737,38],[238,737,42],[698,69,75],[-635,67,74],[-635,66,72],[-635,68,74],[-635,68,72],[-635,66,74]],[[165,-660,16],[156,-695,35],[169,-659,80],[185,-644,84],[188,-653,80],[210,-644,16],[204,-680,35],[204,-680,45],[-23,-408,-33],[238,-633,16],[233,-668,35],[233,-668,45],[241,-632,80],[260,-654,33],[286,-644,35],[286,-644,45],[285,-598,84],[290,-606,80],[306,-632,35],[306,-632,45],[309,-595,80],[322,-623,35],[322,-623,45],[323,-585,80],[332,-616,35],[345,-608,45],[348,-567,80],[345,-569,16],[353,-560,16],[240,-407,-14],[345,-569,16],[353,-560,16],[372,-562,29],[364,-588,34],[349,-605,35],[349,-605,45],[356,-598,45],[364,-588,46],[351,-565,79],[356,-598,45],[343,-560,84],[347,-604,33],[348,-567,80],[351,-565,79],[348,-605,45],[274,-650,35],[172,-690,35],[147,-697,35],[147,-697,45],[154,-663,16],[105,-698,39],[129,-699,36],[144,-698,35],[104,-697,40],[104,-697,40],[104,-698,40],[105,-698,39],[144,-698,45],[123,-699,42],[155,-653,84],[152,-653,84],[-46,-467,-18],[104,-697,38],[104,-697,38],[143,-696,33],[-54,-392,-34],[-54,-404,-33],[157,-663,80],[153,-663,80],[-53,414,-34],[158,716,35],[181,710,45],[223,661,16],[210,700,35],[210,700,45],[213,655,84],[241,687,35],[241,687,45],[242,642,84],[249,651,79],[271,673,35],[271,673,45],[276,636,80],[319,647,35],[319,647,45],[335,636,35],[350,588,16],[346,629,35],[346,629,45],[347,592,79],[354,623,35],[354,623,45],[360,619,45],[372,608,35],[364,616,35],[364,616,45],[363,579,79],[62,412,-34],[366,575,16],[385,586,33],[379,598,46],[372,608,35],[379,598,46],[358,568,84],[362,578,80],[368,573,79],[284,667,45],[280,662,30],[190,674,16],[175,712,35],[175,712,45],[171,706,30],[147,719,45],[161,683,16],[104,719,38],[123,721,37],[104,720,39],[129,721,36],[144,720,35],[136,721,36],[104,720,39],[104,720,40],[104,719,40],[136,721,44],[123,721,42],[144,720,45],[152,675,84],[2,539,-14],[-46,489,-18],[141,714,30],[-54,414,-34],[-52,438,-31],[143,681,80],[150,685,80],[157,685,80],[157,686,79],[698,66,71],[698,66,75],[699,65,73],[698,66,75],[698,69,71],[698,69,75],[699,69,73],[698,69,71],[-634,66,73],[-634,67,74],[-634,67,72],[-634,67,72],[-634,68,73],[-634,68,73],[-512,66,94],[-634,67,74],[-634,67,74],[-634,68,73],[-559,65,87],[-634,66,73],[-109,66,94],[696,69,78],[696,65,78],[696,67,78],[617,57,93],[696,65,68],[696,65,68],[696,69,78],[696,69,68],[696,67,68]],[[207,-660,84],[204,-689,33],[221,-662,16],[224,-665,79],[237,-676,32],[224,-682,33],[209,-687,45],[240,-654,16],[248,-672,33],[234,-677,45],[266,-645,80],[294,-649,33],[280,-656,45],[311,-622,79],[313,-639,33],[299,-646,45],[328,-610,79],[328,-610,80],[327,-630,33],[336,-624,33],[349,-616,33],[358,-586,16],[369,-576,16],[431,-514,34],[364,-605,32],[387,-580,32],[339,-622,45],[373,-596,46],[360,-575,84],[361,-583,16],[368,-582,79],[431,-514,35],[369,-576,16],[365,-584,80],[431,-514,34],[-13,-372,-28],[283,-655,33],[296,-618,84],[300,-627,80],[187,-692,30],[189,-695,33],[157,-700,34],[173,-698,45],[141,-700,44],[34,-677,40],[141,-700,34],[34,-677,39],[34,-677,40],[108,-694,36],[207,-660,84],[205,-660,84],[206,-668,16],[-90,-357,-28],[210,-670,79],[210,-670,80],[206,-670,80],[-118,-395,-10],[34,-677,41],[213,688,16],[-86,366,-29],[192,715,45],[206,711,33],[229,681,16],[226,686,79],[228,702,33],[-64,391,-28],[247,677,79],[254,691,33],[254,691,45],[271,653,84],[275,660,16],[273,665,79],[272,664,80],[280,679,33],[280,679,45],[322,633,16],[320,638,79],[324,654,33],[324,654,45],[339,645,33],[353,615,79],[349,638,33],[364,603,16],[356,633,33],[356,633,45],[374,585,84],[394,599,46],[380,591,16],[4,399,-28],[380,591,16],[442,524,35],[366,626,33],[387,608,32],[366,626,45],[374,585,84],[381,594,79],[383,590,79],[378,595,80],[382,590,80],[365,626,45],[292,673,45],[202,712,45],[210,680,84],[141,722,34],[189,717,33],[157,722,34],[173,720,45],[157,722,44],[141,722,44],[34,699,40],[34,699,41],[34,699,41],[34,699,39],[34,699,40],[205,682,84],[213,688,16],[-81,386,-28],[210,692,79],[210,692,80],[173,718,31],[189,717,45],[699,65,73],[698,66,71],[698,66,75],[699,69,73],[698,68,71],[698,68,75],[699,69,73],[-512,66,94],[-634,67,74],[-634,67,72],[-634,67,72],[-634,68,73],[-634,68,73],[-559,65,87],[-634,67,74],[-634,67,74],[-634,68,73],[-634,66,73],[-634,66,73],[-207,66,94],[696,69,78],[696,67,68],[696,65,78],[696,67,78],[696,65,68],[617,57,93],[696,69,78],[696,69,68],[696,67,68]],[[165,-70,87],[162,-85,61],[114,-137,-1],[140,-107,81],[135,-111,0],[135,-123,9],[-214,214,-26],[155,-83,103],[-47,-24,-49],[106,-134,-13],[-30,-22,-62],[122,-135,6],[162,-87,63],[-24,-8,-67],[116,-137,-3],[-209,223,-27],[132,-110,80],[125,-126,-11],[106,-134,-13],[161,-77,97],[140,-107,81],[-24,-8,-67],[130,-127,-1],[118,-129,-16],[-228,206,-12],[-27,-18,-64],[-221,207,-20],[-38,-25,-55],[130,-127,-1],[122,-135,6],[136,-77,118],[114,-127,-19],[118,-129,-16],[131,-71,121],[141,-102,90],[112,-133,19],[106,-134,-13],[109,-136,-7],[154,-41,101],[165,-59,92],[132,-110,80],[161,-82,57],[104,-132,-15],[122,-135,6],[139,-83,113],[124,-129,-10],[110,-136,-10],[116,-137,-3],[120,-126,-16],[122,-135,6],[136,-77,118],[163,-52,96],[-209,223,-27],[-332,37,344],[-424,285,276],[-355,-7,324],[-424,293,272],[-409,68,331],[-438,260,283],[-355,-6,324],[-410,328,245],[-424,299,264],[-348,27,349],[-348,20,347],[-355,29,348],[-438,260,284],[-408,68,332],[-405,332,240],[-355,-7,323],[-330,-16,314],[-312,-22,305],[-312,-22,305],[-307,4,330],[-312,-21,306],[-290,0,322],[-282,6,323],[-270,3,317],[-324,19,341],[-332,-15,315],[-332,-15,314],[-283,-28,293],[-355,-7,323],[-377,23,319],[-352,24,348],[-408,67,331],[-438,260,283],[-408,68,332],[-339,25,347],[-349,37,349],[-429,283,266],[-355,-7,323],[-355,-7,323],[-355,-7,324],[-409,68,331],[-386,44,310],[-355,-6,324],[-128,568,30],[-168,553,47],[72,521,-65],[135,451,-78],[140,427,-73],[139,427,-74],[138,440,-42],[135,441,-34],[143,408,-69],[143,408,-69],[142,407,-70],[142,421,-38],[144,389,-65],[146,375,-60],[141,391,-22],[137,437,-76],[136,449,-44],[145,391,-30],[134,455,-79],[94,484,-76],[72,521,-66],[72,521,-65],[-106,573,9],[-128,568,30],[134,455,-79],[134,455,-79],[132,466,-47],[-106,573,10],[-126,568,20],[73,522,-64],[73,522,-65],[133,455,-80],[-106,573,10],[-126,568,20],[-106,573,9],[-106,573,9],[133,454,-80],[-180,545,54],[-126,565,18],[133,455,-80],[134,455,-80],[94,484,-76],[72,521,-65],[-106,573,9],[120,468,-31],[-106,573,10],[127,476,-47],[132,466,-47],[123,479,-45],[129,467,-39],[-106,573,10],[-135,566,33],[-267,435,188],[-311,488,181],[-311,488,181],[-311,488,182],[-311,488,182],[-311,488,181],[-311,488,181],[-311,488,182]],[[164,-124,38],[125,-133,41],[145,-105,13],[186,-82,105],[164,-124,38],[152,-135,48],[188,-77,59],[118,-131,32],[144,-124,109],[-34,-24,-59],[-47,-24,-49],[185,-60,126],[191,-85,67],[166,-78,142],[195,-69,69],[-243,233,-17],[164,-124,38],[143,-107,12],[139,-122,115],[-249,232,-9],[152,-135,48],[168,-85,136],[-243,233,-17],[-236,240,-22],[-30,-22,-62],[144,-124,109],[164,-124,38],[126,-133,39],[152,-135,48],[118,-131,32],[166,-78,142],[162,-71,145],[143,-107,12],[-24,-8,-67],[130,-114,129],[-231,249,-24],[-27,-18,-64],[181,-53,129],[152,-135,48],[195,-52,71],[118,-131,32],[-38,-25,-55],[-27,-18,-64],[164,-124,38],[139,-122,115],[164,-124,38],[152,-135,48],[143,-107,12],[152,-135,48],[187,-67,121],[191,-85,67],[168,-85,136],[163,-116,99],[143,-107,12],[-401,23,374],[-480,77,366],[-420,17,349],[-406,26,376],[-338,-25,322],[-338,-25,321],[-537,174,367],[-522,308,294],[-545,194,357],[-548,242,339],[-399,22,374],[-394,28,376],[-396,20,372],[-380,22,371],[-382,14,367],[-369,17,366],[-344,0,351],[-330,4,350],[-530,155,361],[-410,29,377],[-544,220,355],[-542,244,346],[-534,285,324],[-523,142,371],[-530,156,370],[-548,218,349],[-404,35,379],[-480,77,367],[-504,335,269],[-484,358,246],[-398,31,378],[-405,38,379],[-406,26,376],[-338,-25,322],[-480,77,367],[-544,220,355],[-541,266,335],[-534,285,324],[-542,196,362],[-530,156,370],[-548,242,339],[-546,263,328],[-537,174,367],[-545,194,357],[-406,26,376],[-525,140,367],[-542,244,346],[-546,263,328],[-404,35,379],[-537,174,367],[-419,19,340],[-486,329,247],[-480,77,366],[-525,140,367],[-540,173,363],[-548,218,349],[-546,263,328],[-484,358,246],[-420,17,349],[-542,196,362],[126,538,-59],[-97,677,-23],[3,660,-76],[-32,677,-58],[-78,684,-39],[-100,682,-28],[-123,674,-26],[-58,680,-55],[-208,603,14],[72,598,-89],[72,598,-88],[135,526,-67],[150,429,-79],[136,515,-57],[138,516,-65],[143,494,-62],[144,479,-50],[151,451,-52],[145,472,-48],[118,525,-95],[150,435,-81],[3,660,-76],[-35,676,-64],[-104,678,-37],[-58,680,-55],[-78,684,-39],[-12,670,-66],[-123,674,-26],[-104,680,-36],[-100,682,-28],[-81,682,-46],[-134,667,-9],[72,598,-88],[-32,677,-58],[-78,684,-39],[112,518,-97],[132,533,-68],[150,435,-81],[16,651,-79],[72,598,-89],[-81,682,-46],[-200,625,14],[-213,614,22],[112,518,-97],[-104,680,-36],[-58,680,-55],[150,435,-80],[16,651,-79],[-35,676,-64],[129,538,-68],[-36,670,-65],[124,540,-58],[131,533,-59],[129,538,-68],[132,533,-68],[134,528,-67],[-78,684,-39],[-100,682,-28],[-32,676,-56],[5,662,-72],[-12,670,-66],[-343,527,186],[-343,527,187],[-343,527,187],[-343,526,187],[-299,474,194],[-343,527,187]],[[146,-104,96],[-30,-22,-62],[173,-78,102],[166,-92,75],[173,-78,102],[166,-92,75],[158,-98,98],[89,-131,9],[112,-125,43],[-410,520,100],[-409,525,101],[161,-90,112],[158,-98,98],[97,-125,-10],[118,-102,-21],[146,-96,20],[-409,528,104],[-411,522,103],[161,-90,112],[143,-111,68],[149,-108,77],[172,-81,103],[97,-125,-10],[88,-131,4],[157,-91,113],[146,-104,96],[-406,513,94],[170,-81,76],[174,-75,99],[122,-100,-18],[-412,525,106],[-245,266,-21],[-395,550,140],[-30,-22,-62],[-24,-8,-67],[88,-131,4],[-24,-8,-67],[87,-129,0],[122,-100,-18],[87,-128,-3],[-263,249,-6],[97,-125,-10],[-27,-18,-64],[-264,510,174],[-38,-25,-55],[-412,525,106],[-408,535,125],[-257,250,-14],[107,-116,-18],[145,-109,80],[97,-125,-10],[-47,-24,-49],[118,-102,-21],[112,-105,-23],[164,-89,110],[172,-81,103],[-534,301,326],[-505,27,403],[-470,-22,396],[-528,68,389],[-509,25,395],[-524,51,392],[-470,-22,395],[-468,-22,396],[-458,-28,390],[-449,-32,388],[-449,-32,387],[-454,4,408],[-431,4,404],[-424,-42,377],[-424,-42,377],[-409,-47,371],[-405,-7,393],[-395,-51,364],[-382,-55,359],[-382,-55,359],[-382,-55,358],[-363,-20,375],[-370,-28,373],[-358,-60,348],[-358,-61,348],[-357,-60,348],[-357,-21,372],[-397,-50,366],[-396,-50,366],[-461,-26,393],[-470,-22,395],[-526,67,385],[-470,-22,395],[-480,372,227],[-514,386,302],[-534,301,326],[-517,37,394],[-518,55,403],[-521,71,401],[-470,-22,396],[-525,282,354],[-499,304,351],[-514,386,302],[-526,371,297],[-483,26,417],[-472,26,419],[-476,34,418],[-512,41,404],[-518,55,403],[-470,-22,396],[-474,15,416],[-479,20,417],[-472,26,419],[-521,372,308],[-528,357,301],[-520,383,290],[-470,-22,395],[-524,51,392],[-519,50,382],[-526,371,297],[-519,50,382],[-525,282,354],[-499,304,351],[-521,372,308],[-514,386,302],[-526,371,297],[-479,20,417],[-484,33,417],[-462,19,416],[103,641,-110],[166,577,-128],[166,577,-129],[169,564,-127],[170,564,-126],[172,554,-124],[172,554,-125],[176,542,-122],[158,569,-85],[178,526,-120],[178,527,-120],[179,527,-119],[182,511,-116],[181,511,-116],[184,495,-112],[186,481,-109],[185,481,-110],[171,513,-74],[187,469,-107],[177,494,-80],[188,461,-104],[188,455,-102],[188,455,-103],[188,455,-102],[175,480,-66],[175,480,-66],[183,497,-114],[173,521,-86],[-199,677,25],[115,633,-114],[165,577,-129],[98,638,-121],[165,578,-129],[165,578,-129],[165,578,-129],[108,627,-125],[89,647,-103],[-119,688,13],[98,638,-121],[110,630,-124],[-210,675,35],[-119,688,13],[165,578,-129],[-152,662,55],[-191,683,37],[82,644,-114],[93,628,-123],[-186,679,20],[-199,677,25],[-93,681,6],[166,578,-128],[142,615,-97],[147,611,-99],[148,604,-90],[139,613,-89],[-108,680,-18],[126,623,-118],[166,578,-128],[98,638,-121],[165,578,-129],[-191,683,37],[-198,680,27],[165,578,-129],[103,641,-110],[89,647,-103],[-93,681,6],[-119,688,13],[-141,685,27],[166,578,-128],[-191,683,37],[-210,675,35],[153,598,-99],[148,604,-90],[139,613,-89],[-184,571,109],[-378,568,192],[-377,568,192],[-377,568,192],[-377,568,192]],[[247,-712,41],[246,-712,42],[246,-712,38],[264,-704,38],[264,-704,38],[199,-660,84],[289,-693,39],[316,-678,41],[316,-678,42],[316,-678,38],[251,-649,80],[342,-663,42],[342,-663,38],[365,-648,42],[366,-648,39],[294,-616,84],[400,-623,39],[399,-624,38],[330,-605,80],[409,-616,42],[421,-606,41],[421,-606,38],[421,-606,38],[425,-603,41],[425,-603,39],[425,-603,38],[424,-603,38],[355,-588,80],[348,-579,15],[350,-579,84],[425,-603,41],[425,-603,42],[424,-603,42],[425,-603,38],[424,-603,38],[353,-656,42],[354,-656,38],[353,-656,38],[260,-706,38],[259,-706,38],[240,-714,38],[238,-715,41],[238,-715,42],[237,-715,41],[122,-694,38],[238,-715,38],[238,-715,38],[237,-715,38],[237,-715,39],[167,-676,80],[174,-678,80],[122,-694,40],[-24,-394,-19],[174,-668,15],[172,-668,84],[175,-668,84],[-41,-334,-24],[122,-694,39],[122,-693,38],[178,-678,80],[-156,-473,42],[-100,-495,30],[-90,-551,49],[-90,-551,50],[-90,-551,51],[-90,-551,50],[-41,356,-24],[238,737,38],[247,733,42],[199,681,84],[267,725,38],[267,725,38],[294,712,41],[294,712,39],[294,712,38],[293,712,38],[293,712,42],[251,660,84],[351,679,41],[284,655,80],[351,680,38],[351,680,38],[351,680,42],[376,663,41],[375,663,38],[375,663,42],[396,648,38],[396,648,42],[412,636,39],[412,636,38],[422,627,42],[435,616,41],[435,616,42],[439,612,41],[90,393,-22],[424,572,31],[438,613,38],[368,599,80],[439,612,41],[439,612,39],[364,589,84],[439,613,38],[438,613,38],[438,613,42],[439,613,42],[438,613,38],[364,671,38],[262,727,41],[262,727,38],[262,727,38],[122,715,38],[122,716,38],[237,737,39],[239,737,39],[177,700,80],[170,700,80],[164,696,80],[-47,363,-23],[-9,407,-22],[172,690,84],[238,737,38],[238,737,38],[237,737,38],[238,737,42],[122,716,39],[122,716,40],[122,716,39],[-156,495,42],[-90,573,50],[-90,573,50],[-90,573,49],[-90,573,51],[698,66,75],[698,66,71],[699,65,73],[698,66,71],[698,66,75],[699,69,73],[699,69,73],[698,69,75],[698,69,71],[-635,67,74],[-635,68,73],[-576,68,56],[-576,68,90],[-635,67,72],[-635,66,72],[-635,68,73],[-635,66,73],[-635,67,74],[-635,66,73],[-635,68,74],[-635,67,74],[-576,66,56],[-635,68,72],[-635,67,72],[-576,66,90],[-635,66,74],[528,57,93],[696,65,68],[696,67,78],[696,67,78],[617,57,93],[696,69,68],[696,67,68],[696,65,78],[696,67,78],[696,69,78]],[[91,14,154],[100,21,156],[115,11,131],[91,14,154],[129,11,109],[130,8,98],[124,12,121],[100,21,156],[115,11,131],[103,3,-96],[106,4,-96],[105,5,-100],[92,2,-100],[131,9,88],[91,14,154],[130,8,98],[126,7,109],[110,5,120],[47,5,-105],[101,7,-108],[99,6,-108],[53,5,-106],[107,6,-96],[91,14,154],[91,14,154],[-206,5,-32],[-204,4,-31],[-209,4,-29],[-310,12,166],[-282,14,213],[-279,15,214],[-291,14,208],[-307,9,166],[-287,4,175],[-300,21,207],[-279,15,214],[-275,21,218],[-206,5,-32],[-200,8,-38],[-282,14,213],[-279,15,214],[-248,0,130],[-287,4,175],[-253,9,202],[-206,5,-32],[-209,4,-29],[-303,8,133],[-310,12,166],[-310,11,153],[-309,9,153],[-298,11,121],[-307,9,166],[-287,4,175],[-304,6,144],[-210,6,-29],[-304,6,144],[874,1533,127],[876,1529,126],[877,1525,127],[875,1524,124],[871,1515,209],[874,1513,206],[869,1545,178],[871,1543,179],[880,1536,167],[882,1532,159],[882,1534,163],[880,1540,162],[879,1540,159],[754,1455,452],[753,1456,452],[766,1453,440],[769,1453,436],[766,1459,436],[319,1381,692],[319,1383,692],[319,1377,692],[335,1380,686],[820,1390,289],[874,1476,185],[879,1503,137],[876,1502,134],[878,1499,139],[870,1487,222],[746,1416,456],[759,1413,443],[763,1416,440],[761,1421,444],[310,1329,690],[311,1333,692],[328,1331,685],[332,1335,683],[188,1813,-187],[-349,1384,-463],[-109,1435,-587],[322,1551,-537],[348,1537,-512],[392,1561,-471],[398,1568,-463],[-507,1358,-259],[-383,1377,-439],[-151,1426,-580],[97,1490,-608],[283,1545,-561],[357,1565,-505],[362,1573,-497],[-397,1471,-382],[-397,1470,-382],[-190,1515,-525],[-191,1514,-525],[-191,1514,-525],[-189,1519,-523],[37,1573,-563],[37,1573,-564],[38,1578,-560],[209,1628,-525],[210,1625,-528],[209,1624,-529],[281,1662,-469],[281,1659,-473],[282,1658,-473],[245,1680,-452],[-74,299,-340],[-74,295,-338],[-155,382,-312],[138,302,-326],[137,299,-324],[214,387,-288],[213,383,-288],[-816,1116,452],[-416,2157,411],[-391,2148,404],[-371,2139,400],[-531,2209,403],[-603,2233,425],[-599,2233,434],[-647,2232,447],[-630,2235,439],[-646,2232,448],[-625,2235,435],[-612,2235,428],[-619,2236,432],[-646,2232,449],[-646,2232,449],[-646,2232,449],[-615,2235,439],[-628,2235,444],[-608,2235,437],[-853,1865,490],[-794,1993,451],[-828,1923,467],[-586,2200,465],[-579,2200,462],[-650,2229,449],[-650,2229,450],[-650,2229,451],[-650,2229,451],[-649,2229,451],[-589,2198,467],[-934,1332,954],[-934,1332,954],[-935,1331,954],[-934,1332,954],[-979,1384,943],[-979,1385,943],[-979,1383,943],[-980,1383,942],[-979,1383,942],[-979,1384,943],[-1008,1421,901],[-1009,1422,900],[-1009,1422,900],[-1008,1423,901],[-1008,1423,901],[-1008,1423,901],[-1027,1469,840],[-1027,1469,840],[-1027,1470,840],[-1027,1470,840],[-1021,1517,780],[-1021,1517,780],[-1021,1518,781]],[[129,11,109],[130,8,98],[107,6,-96],[92,2,-100],[105,5,-100],[103,3,-96],[106,4,-96],[131,9,88],[129,11,109],[130,8,98],[104,9,-105],[53,5,-106],[101,7,-108],[103,10,-108],[99,6,-108],[98,7,-109],[107,6,-96],[92,2,-100],[103,3,-96],[124,12,121],[129,11,109],[91,14,154],[126,7,109],[110,5,120],[115,11,131],[100,21,156],[42,8,-106],[43,6,-105],[47,5,-105],[-204,4,-31],[-204,4,-31],[-291,14,208],[-282,14,213],[-279,15,214],[-291,14,208],[-310,11,153],[-309,9,153],[-310,12,166],[-209,4,-29],[-206,5,-32],[-204,4,-31],[-307,9,166],[-287,4,175],[-304,6,144],[-214,20,-32],[-300,21,207],[-303,8,133],[-200,8,-38],[-201,10,-38],[-298,11,121],[-210,6,-29],[-200,8,-38],[-282,14,213],[-279,15,214],[-253,9,202],[-287,4,175],[-248,0,130],[-275,21,218],[-304,6,144],[874,1528,123],[876,1529,126],[874,1533,127],[872,1533,125],[873,1533,125],[877,1525,127],[875,1524,124],[874,1513,206],[871,1515,209],[869,1545,178],[871,1543,179],[880,1540,162],[879,1540,159],[882,1532,159],[882,1534,163],[880,1536,167],[754,1455,452],[753,1456,452],[766,1459,436],[769,1453,436],[766,1453,440],[319,1381,692],[319,1383,692],[319,1377,693],[335,1380,686],[820,1390,289],[874,1476,185],[879,1503,137],[876,1502,134],[878,1499,139],[870,1487,222],[746,1416,456],[759,1413,443],[763,1416,440],[761,1421,444],[310,1329,690],[311,1333,692],[328,1331,685],[332,1335,684],[-164,1746,-260],[-210,1696,-257],[-184,1745,-247],[122,1801,-200],[151,1774,-219],[135,1726,-264],[139,1800,-193],[159,1780,-205],[40,1758,-272],[55,1735,-287],[15,1729,-299],[-19,1675,-323],[-31,1752,-285],[-21,1728,-302],[-57,1729,-299],[-97,1677,-313],[-101,1756,-271],[-97,1732,-290],[-139,1680,-299],[-328,1358,-235],[105,1391,-391],[124,1403,-392],[128,1822,-162],[144,1413,-387],[137,1825,-147],[158,1418,-382],[167,1421,-377],[174,1421,-373],[34,1792,-237],[41,1786,-245],[8,1781,-257],[-149,1349,-345],[-22,1780,-260],[-198,1332,-325],[-52,1782,-257],[-283,1522,-261],[-236,1619,-269],[144,1567,-341],[157,1661,-289],[161,1575,-332],[174,1579,-323],[-63,1496,-361],[-109,1496,-353],[-72,1639,-330],[-154,1498,-339],[-200,1502,-316],[-155,1645,-303],[-91,535,-290],[-93,536,-290],[147,543,-274],[149,544,-273],[-879,1511,479],[-373,471,479],[-859,1150,482],[-541,2167,472],[-386,2156,408],[-401,2160,414],[-545,2227,412],[-564,2232,404],[-541,2223,392],[-559,2232,416],[-616,2237,429],[-573,2235,407],[-601,2238,421],[-582,2237,425],[-597,2238,431],[-612,2237,437],[-568,2234,419],[-709,2207,479],[-708,2207,479],[-709,2207,478],[-709,2207,478],[-878,1867,505],[-533,2211,439],[-533,2210,440],[-588,2235,412],[-712,2203,481],[-713,2203,480],[-712,2204,480],[-934,1332,955],[-934,1332,955],[-934,1332,955],[-935,1331,954],[-980,1383,942],[-979,1385,943],[-979,1383,943],[-979,1384,943],[-979,1384,943],[-979,1383,943],[-1009,1423,900],[-1009,1422,900],[-1008,1423,901],[-1008,1424,901],[-1008,1424,900],[-1008,1422,900],[-1027,1469,839],[-1027,1469,839],[-1027,1470,840],[-1027,1470,840],[-1021,1517,780],[-1021,1517,780],[-1021,1518,781]],[[91,14,154],[124,12,121],[129,11,109],[130,8,98],[91,14,154],[115,11,131],[100,21,156],[130,8,98],[131,9,88],[91,14,154],[104,9,-105],[103,3,-96],[106,4,-96],[92,2,-100],[105,5,-100],[126,7,109],[110,5,120],[115,11,131],[98,7,-109],[99,6,-108],[101,7,-108],[103,10,-108],[102,10,-109],[47,5,-105],[53,5,-106],[107,6,-96],[91,14,154],[42,8,-106],[98,7,-109],[43,6,-105],[53,5,-106],[91,14,154],[-209,4,-29],[-206,5,-32],[-204,4,-31],[-291,14,208],[-287,15,211],[-282,14,213],[-279,15,214],[-310,12,166],[-307,9,166],[-287,4,175],[-299,21,208],[-300,21,207],[-301,22,207],[-279,15,214],[-275,21,218],[-206,5,-32],[-200,8,-38],[-201,10,-38],[-282,14,213],[-279,15,214],[-287,4,175],[-253,9,202],[-248,0,130],[-308,13,143],[-303,8,133],[-309,9,153],[-310,12,166],[-310,11,153],[-209,4,-29],[-206,5,-32],[-311,16,164],[-307,9,166],[-287,4,175],[-304,6,144],[-201,10,-38],[-298,11,121],[-210,6,-29],[-214,20,-32],[-304,6,144],[490,1339,16],[777,1371,294],[779,1368,291],[779,1365,288],[777,1367,286],[778,1368,297],[773,1354,328],[772,1351,330],[753,1352,347],[752,1348,349],[789,1350,297],[789,1344,292],[791,1348,300],[792,1345,298],[790,1347,295],[791,1346,303],[791,1342,301],[787,1325,290],[785,1327,288],[788,1322,293],[786,1318,290],[776,1311,328],[755,1309,347],[735,1247,349],[773,1281,321],[774,1283,322],[781,1290,315],[780,1292,318],[782,1289,310],[783,1292,313],[782,1295,316],[-8,1831,0],[14,1821,42],[-13,1821,-50],[4,1831,-5],[23,1821,35],[-15,1814,83],[-28,1821,56],[-34,1825,34],[-64,1811,69],[-34,1829,-2],[-31,1830,1],[-27,1830,3],[-18,1831,2],[-181,1753,-102],[-57,1763,-212],[-51,1776,-192],[-87,1606,-252],[-71,1649,-250],[-58,1777,-190],[-83,1764,-204],[-63,1728,-233],[-59,1754,-220],[-67,1755,-218],[-59,1723,-235],[-54,1749,-223],[-111,1741,-209],[-109,1604,-245],[-93,1647,-245],[-111,1689,-229],[-72,1775,-188],[-95,1774,-177],[-98,1762,-199],[-82,1726,-230],[-83,1753,-215],[-123,1602,-238],[-96,1724,-225],[-173,1737,-166],[-178,1600,-205],[-164,1644,-209],[-130,1772,-157],[-149,1770,-139],[-126,1781,-124],[-158,1758,-160],[-151,1723,-195],[-149,1750,-179],[-189,1719,-160],[-185,1734,-155],[-180,1745,-150],[-190,1597,-194],[-198,1620,-181],[-190,1682,-175],[-159,1767,-129],[-140,1777,-111],[-169,1755,-150],[-164,1721,-185],[136,1744,-156],[154,1709,-161],[162,1746,-132],[145,1771,-126],[183,1634,-165],[103,1792,-114],[124,1783,-125],[150,1775,-113],[145,1776,-118],[147,1786,-94],[125,1796,-84],[149,1780,-106],[151,1788,-80],[130,1798,-71],[158,1781,-87],[155,1787,-69],[137,1796,-54],[140,1795,-45],[99,1723,-195],[85,1749,-189],[64,1754,-195],[75,1594,-233],[83,1638,-225],[56,1678,-231],[48,1768,-181],[74,1718,-213],[61,1745,-206],[13,1729,-227],[49,1717,-224],[37,1744,-215],[17,1754,-211],[26,1637,-244],[-1,1678,-243],[22,1718,-230],[11,1745,-220],[-20,1595,-252],[172,1776,-21],[173,1769,35],[-72,652,-265],[-72,650,-264],[-81,640,-262],[-87,632,-259],[-151,681,-234],[-157,671,-230],[-206,749,-168],[126,658,-251],[134,648,-247],[139,639,-243],[126,658,-250],[199,689,-212],[205,679,-207],[4,1096,872],[192,1108,803],[-3,1118,885],[185,1129,819],[-12,1148,899],[177,1160,833],[-21,1187,907],[-159,1537,869],[-222,1538,839],[107,1557,789],[110,1553,791],[106,1554,795],[98,1559,791],[-168,1535,869],[-132,1529,881],[65,1529,843],[65,1528,843],[-216,1536,847],[-171,1494,893],[-135,1488,905],[62,1488,869],[-219,1495,870],[-161,1448,913],[-125,1441,924],[72,1442,888],[-209,1451,890],[-114,1368,936],[82,1369,898],[-198,1381,903],[-158,1371,922],[-100,1281,933],[-100,1281,933],[96,1283,892],[-177,1291,905],[-184,1292,901],[-184,1299,903],[-144,1287,920],[-80,1199,914],[-80,1199,914],[-158,1213,890],[-165,1215,886],[-124,1207,903],[-536,1497,450],[-527,1520,538],[-539,1514,511],[-524,1519,546],[-518,1510,312],[-539,1513,511],[-518,1511,312],[-518,1511,312],[-512,1532,548],[-524,1526,521],[-509,1532,556],[-507,1428,582],[-488,1380,614],[-463,1367,659],[-454,1364,671],[-439,1320,674],[-410,1524,746],[-411,1525,746],[-410,1525,746],[-414,1528,742],[-414,1528,742],[-422,1526,734],[-423,1527,733],[-423,1527,733]],[[115,11,131],[100,21,156],[124,12,121],[91,14,154],[129,11,109],[130,8,98],[110,5,120],[115,11,131],[126,7,109],[98,7,-109],[99,6,-108],[53,5,-106],[47,5,-105],[107,6,-96],[105,5,-100],[104,9,-105],[92,2,-100],[103,3,-96],[106,4,-96],[91,14,154],[130,8,98],[131,9,88],[101,7,-108],[103,10,-108],[91,14,154],[42,8,-106],[43,6,-105],[91,14,154],[-209,4,-29],[-206,5,-32],[-204,4,-31],[-307,9,166],[-287,4,175],[-301,22,207],[-300,21,207],[-299,21,208],[-291,14,208],[-282,14,213],[-279,15,214],[-310,12,166],[-279,15,214],[-206,5,-32],[-201,10,-38],[-200,8,-38],[-248,0,130],[-253,9,202],[-287,4,175],[-282,14,213],[-279,15,214],[-307,9,166],[-287,4,175],[-304,6,144],[-214,20,-32],[-298,11,121],[-308,13,143],[-303,8,133],[-309,9,153],[-310,11,153],[-310,12,166],[-209,4,-29],[-206,5,-32],[-201,10,-38],[-210,6,-29],[-304,6,144],[492,1347,14],[491,1339,12],[493,1353,18],[780,1365,289],[777,1367,286],[777,1371,295],[780,1368,292],[777,1370,289],[778,1368,298],[773,1348,326],[771,1354,328],[770,1351,330],[789,1350,297],[789,1344,293],[791,1348,301],[792,1345,298],[790,1347,295],[790,1346,304],[791,1342,301],[788,1324,290],[786,1327,288],[788,1322,294],[786,1318,290],[774,1311,327],[772,1283,322],[781,1295,317],[780,1290,316],[779,1292,318],[782,1289,310],[782,1292,314],[167,1461,-163],[203,1506,-128],[-244,1421,-72],[-250,1419,-68],[-21,1834,-21],[-29,1816,-66],[-16,1833,23],[22,1831,11],[30,1830,9],[-8,1834,-25],[-19,1816,-70],[-27,1787,-98],[79,1797,-66],[75,1800,-65],[26,1825,-39],[34,1830,5],[-5,1834,-27],[52,1801,-85],[-27,1814,-69],[50,1764,-110],[71,1797,-76],[68,1800,-74],[53,1800,-86],[22,1824,-44],[34,1830,0],[44,1764,-113],[66,1797,-80],[47,1800,-89],[33,1830,-2],[8,1766,-117],[44,1801,-89],[41,1763,-113],[5,1766,-117],[35,1763,-115],[40,1800,-92],[-1,1765,-117],[32,1801,-93],[28,1763,-116],[33,1800,-93],[-9,1765,-116],[26,1800,-94],[-16,1764,-115],[18,1800,-94],[9,1800,-95],[10,1799,-96],[77,1791,105],[-90,1793,-74],[-108,1789,-62],[-55,1829,12],[-88,1756,-97],[-91,1793,-74],[-96,1794,-67],[-113,1790,-53],[-51,1830,14],[-98,1757,-90],[-106,1795,-53],[-97,1794,-67],[-110,1797,-41],[-29,1832,-23],[-41,1831,23],[-112,1798,-27],[-28,1833,-20],[-26,1832,25],[-48,1669,-140],[-35,1701,-136],[-29,1666,-144],[-34,1765,-111],[4,1681,-140],[-60,1694,-130],[-71,1666,-133],[-6,554,-285],[-5,551,-284],[-80,566,-281],[-79,562,-280],[-80,567,-281],[-147,625,-257],[63,563,-282],[136,574,-269],[135,570,-269],[136,575,-269],[200,633,-236],[138,1002,915],[113,1014,938],[151,1021,919],[88,1007,941],[82,1035,961],[156,1046,926],[127,1038,945],[56,1028,961],[72,1065,980],[96,1066,973],[146,1075,945],[134,1072,955],[117,1068,965],[84,1106,988],[134,1114,960],[122,1111,970],[105,1108,980],[126,1579,848],[123,1580,850],[130,1573,852],[-173,1550,952],[84,1550,920],[-53,1555,997],[-79,1556,995],[-103,1553,994],[-125,1552,986],[-28,1555,993],[26,1554,970],[12,1555,979],[-6,1555,988],[-123,1487,1020],[-145,1486,1012],[-63,1436,1043],[-113,1435,1039],[-134,1434,1031],[-38,1437,1040],[16,1438,1018],[3,1438,1027],[-15,1437,1035],[-51,1352,1054],[-101,1352,1050],[-123,1352,1042],[-26,1353,1050],[14,1354,1037],[-4,1354,1045],[-189,1340,998],[-77,1344,1053],[-35,1252,1047],[-85,1253,1044],[-107,1255,1036],[-10,1253,1043],[30,1255,1029],[12,1254,1038],[-174,1249,993],[-61,1245,1046],[-85,1245,1043],[-205,1252,970],[-13,1155,1021],[-63,1157,1020],[-119,1155,992],[-39,1148,1020],[-63,1149,1017],[-14,1070,986],[-39,1071,984],[-546,1338,685],[-506,1308,722],[-531,1335,702],[-521,1310,707],[-602,1500,312],[-613,1500,328],[-622,1493,349],[-650,1520,436],[-640,1520,394],[-646,1520,413],[-622,1547,519],[-607,1541,557],[-636,1543,447],[-634,1543,498],[-629,1543,521],[-634,1545,447],[-626,1542,405],[-632,1543,424],[-640,1538,446],[-633,1537,521],[-646,1526,495],[-653,1516,443],[-653,1514,493],[-647,1513,517],[-646,1504,402],[-656,1509,444],[-655,1507,494],[-650,1506,518],[-646,1510,402],[-652,1510,421],[-656,1503,443],[-655,1500,494],[-650,1498,518],[-657,1501,468],[-648,1505,523],[-649,1496,522],[-623,1499,567],[-602,1424,615],[-613,1419,598],[-623,1424,578],[-603,1377,611],[-613,1385,592],[-589,1343,620],[-453,1529,773],[-457,1528,770],[-457,1529,770],[-457,1529,770]],[[91,14,154],[115,11,131],[100,20,156],[100,21,156],[91,14,154],[124,12,121],[129,11,109],[130,8,98],[110,5,120],[115,11,131],[126,7,109],[104,9,-105],[103,3,-96],[106,4,-96],[92,2,-100],[105,5,-100],[91,14,154],[130,8,98],[131,9,88],[101,7,-108],[103,10,-108],[99,6,-108],[102,10,-109],[98,7,-109],[53,5,-106],[47,5,-105],[107,6,-96],[91,14,154],[98,7,-109],[53,5,-106],[42,8,-106],[43,6,-105],[91,14,154],[-206,5,-32],[-204,4,-31],[-209,4,-29],[-287,4,175],[-307,9,166],[-303,22,207],[-302,21,207],[-302,21,208],[-295,20,211],[-279,15,214],[-282,14,213],[-291,14,208],[-310,12,166],[-279,15,214],[-206,5,-32],[-201,10,-38],[-200,8,-38],[-287,4,175],[-253,9,202],[-248,0,130],[-279,15,214],[-282,14,213],[-287,4,175],[-307,9,166],[-304,6,144],[-214,20,-32],[-308,20,135],[-305,21,127],[-310,12,166],[-303,8,133],[-310,11,153],[-309,9,153],[-206,5,-32],[-209,4,-29],[-201,10,-38],[-210,6,-29],[-304,6,144],[777,1371,294],[779,1368,291],[778,1368,297],[773,1354,328],[772,1351,330],[789,1350,297],[789,1344,292],[791,1348,300],[792,1345,298],[790,1347,295],[791,1346,303],[791,1342,301],[787,1325,290],[788,1322,293],[786,1318,290],[773,1281,321],[782,1295,316],[781,1290,315],[782,1289,310],[783,1292,313],[-7,1841,5],[-123,1809,-134],[-174,1796,-75],[155,1813,23],[158,1811,29],[-33,1830,60],[-38,1834,38],[-38,1838,3],[-35,1839,3],[-28,1840,8],[-23,1841,8],[262,1642,-307],[270,1652,-296],[-134,1563,-396],[-87,1781,-246],[-101,1737,-291],[-173,1568,-386],[-105,1783,-241],[-125,1739,-284],[-285,1575,-324],[-177,1784,-195],[-209,1742,-233],[-303,1569,-306],[-191,1781,-184],[-225,1738,-220],[23,1558,-402],[177,1583,-359],[88,1790,-213],[292,1631,-291],[299,1649,-286],[153,1823,-143],[193,1791,-182],[307,1657,-273],[156,1827,-129],[197,1796,-169],[315,1657,-258],[163,1826,-116],[204,1796,-155],[167,1824,-105],[134,1554,-377],[62,1774,-241],[87,1548,-391],[49,1725,-294],[36,1546,-400],[13,1724,-300],[-20,1547,-403],[197,1805,-61],[-43,659,-260],[96,667,-251],[93,669,-252],[-438,1437,880],[-427,1371,894],[-437,1361,884],[-437,1373,885],[-415,1284,893],[-423,1286,886],[-396,1212,884],[-403,1205,872],[270,1022,867],[258,1019,876],[243,1018,884],[280,1027,857],[-60,1031,968],[266,1038,882],[254,1035,891],[239,1034,899],[-66,1047,977],[258,1061,899],[246,1059,909],[231,1058,916],[268,1065,889],[26,1072,982],[-75,1071,989],[269,1123,897],[144,1573,953],[131,1574,960],[115,1576,965],[-99,1598,985],[-121,1611,965],[-200,1587,980],[-215,1588,974],[-251,1593,943],[168,1591,924],[155,1593,931],[162,1592,928],[162,1598,919],[154,1598,924],[-233,1503,1007],[-248,1505,1e3],[123,1442,1006],[109,1442,1014],[93,1443,1018],[-121,1463,1036],[-222,1453,1027],[-237,1455,1021],[134,1359,1016],[121,1359,1023],[104,1360,1028],[146,1359,1006],[-110,1380,1049],[-211,1372,1040],[-225,1375,1034],[158,1382,991],[-121,1261,1042],[149,1259,1007],[136,1259,1015],[120,1259,1020],[-93,1281,1046],[-194,1276,1039],[-209,1280,1033],[-197,1264,1035],[-210,1267,1030],[157,1162,985],[141,1162,991],[-70,1185,1026],[-172,1182,1020],[-174,1171,1016],[-188,1174,1011],[-146,1106,995],[-149,1096,990],[187,1032,915],[-125,1044,967],[-619,1554,318],[-607,1587,530],[-611,1585,557],[-602,1587,582],[-571,1601,598],[-546,1582,688],[-596,1575,631],[-572,1579,662],[-624,1549,317],[-608,1579,581],[-602,1567,630],[-630,1535,297],[-628,1562,554],[-613,1551,628],[-631,1521,281],[-637,1522,295],[-640,1523,312],[-637,1545,552],[-644,1511,528],[-634,1514,281],[-640,1515,295],[-643,1516,312],[-642,1536,552],[-643,1502,313],[-640,1502,295],[-628,1523,627],[-627,1520,631],[-627,1508,633],[-601,1519,671],[-587,1480,702],[-600,1419,689],[-592,1418,702],[-588,1368,701],[-580,1365,714],[-564,1318,720],[-494,1530,810],[-494,1530,809]],[[94,15,154],[99,21,156],[118,14,131],[115,11,131],[124,12,121],[129,11,109],[94,15,154],[130,8,98],[126,7,109],[110,5,120],[115,11,131],[107,6,-96],[98,7,-109],[99,6,-108],[101,7,-108],[103,10,-108],[47,5,-105],[53,5,-106],[94,15,154],[104,9,-105],[103,3,-96],[106,4,-96],[92,2,-100],[105,5,-100],[130,8,98],[131,9,88],[91,14,154],[53,5,-106],[43,6,-105],[42,8,-106],[91,14,154],[-204,4,-31],[-209,4,-29],[-206,5,-32],[-296,16,206],[-307,9,166],[-287,4,175],[-310,12,166],[-291,14,208],[-279,15,214],[-282,14,213],[-273,21,218],[-279,15,214],[-206,5,-32],[-201,10,-38],[-200,8,-38],[-248,0,130],[-253,9,202],[-287,4,175],[-279,15,214],[-282,14,213],[-209,4,-29],[-206,5,-32],[-307,9,166],[-287,4,175],[-304,6,144],[-201,10,-38],[-210,6,-29],[-310,12,166],[-310,11,153],[-309,9,153],[-298,11,121],[-303,8,133],[-214,20,-32],[-304,6,144],[874,1533,127],[872,1533,125],[873,1533,125],[876,1529,126],[874,1528,123],[877,1525,127],[875,1524,124],[871,1515,209],[874,1513,206],[869,1545,178],[871,1543,179],[880,1536,167],[882,1532,159],[882,1534,163],[880,1540,162],[879,1540,159],[754,1455,452],[753,1456,452],[766,1453,440],[769,1453,436],[766,1459,436],[319,1381,693],[319,1383,692],[319,1377,693],[335,1380,686],[820,1390,289],[874,1476,185],[879,1503,137],[876,1502,134],[878,1499,139],[870,1487,222],[746,1416,456],[759,1413,443],[763,1416,440],[761,1421,444],[310,1329,690],[311,1333,692],[328,1331,685],[332,1335,684],[115,1784,-198],[-91,1700,-310],[3,1721,-317],[-19,1725,-310],[-11,1723,-314],[75,1738,-299],[85,1736,-296],[65,1739,-300],[60,1739,-300],[71,1738,-300],[79,1737,-298],[79,1748,-285],[114,1750,-259],[125,1738,-267],[-106,1339,-448],[42,1438,-516],[94,1458,-513],[133,1445,-500],[-153,1496,-422],[-158,1479,-417],[-67,569,-281],[-162,640,-242],[-860,1196,494],[-879,1192,522],[-879,1196,521],[-842,1023,521],[-842,1023,521],[-843,1027,520],[-469,595,560],[-516,2255,390],[-517,2255,389],[-516,2255,393],[-516,2255,392],[-525,2258,394],[-631,2229,440],[-631,2229,440],[-528,2258,393],[-526,2258,392],[-562,2216,454],[-569,2216,457],[-527,2258,392],[-527,2258,392],[-528,2258,392],[-526,2258,395],[-630,2230,441],[-630,2229,441],[-630,2230,440],[-634,2227,442],[-634,2227,442],[-572,2214,459],[-634,2227,443],[-634,2227,443],[-634,2227,442],[-895,1810,542],[-872,1959,543],[-869,1991,553],[-869,1991,553],[-868,1991,554],[-649,2080,545],[-810,2073,535],[-810,2073,535],[-810,2073,534],[-809,2073,536],[-936,1331,955],[-935,1333,955],[-935,1332,955],[-935,1331,955],[-935,1332,955],[-980,1383,943],[-980,1384,944],[-981,1383,943],[-980,1384,944],[-981,1383,942],[-980,1385,944],[-980,1383,944],[-1010,1422,900],[-1010,1423,900],[-1010,1422,900],[-1009,1423,902],[-1009,1424,901],[-1028,1468,840],[-1028,1470,841],[-1028,1469,840],[-1028,1470,840],[-1028,1469,840],[-1022,1517,781],[-1022,1518,781],[-1022,1517,781]]];var $o=(...i)=>new F(...i),mf=pn.clamp,xf=new ht().makeRotationY(.16).multiply(new ht().makeRotationZ(-.87)).multiply(new ht().makeRotationX(1.15)),M4=nl.map(i=>i.map(e=>$o(...e).multiplyScalar(.001)));var gf=`
 attribute vec4 geom;
 attribute vec4 detail;
 uniform highp sampler2D poses;
 uniform vec4 colors[48];
 varying vec3 normalInView;
 varying vec4 tiles;
 void main(){
   int i=int(geom.w);
   vec4 a=texelFetch(poses,ivec2(0,i),0);
   vec4 b=texelFetch(poses,ivec2(1,i),0);
   vec4 c=texelFetch(poses,ivec2(2,i),0);
   vec4 p=vec4(geom.xyz*.0001,1.);
   vec3 xyz=vec3(dot(a,p),dot(b,p),dot(c,p));
   vec3 n=detail.xyz;
   vec3 norm=vec3(dot(cross(b.xyz,c.xyz),n),dot(cross(c.xyz,a.xyz),n),dot(cross(a.xyz,b.xyz),n));
   normalInView=normalMatrix*normalize(norm);
   tiles=colors[int(detail.w)];
   gl_Position=projectionMatrix*modelViewMatrix*vec4(xyz,1.);
 }`,_f=`
 uniform sampler2D atlas;
 uniform float rows;
 uniform bool clay;
 varying vec3 normalInView;
 varying vec4 tiles;
 vec3 sampleSwatch(float i,vec2 uv){
   vec2 slot=vec2(mod(i,8.)+.5,rows-.5-floor(i/8.));
   return textureLod(atlas,(slot+uv)/vec2(8.,rows),.83).rgb;
 }
 void main(){
   vec3 n=normalize(normalInView);
   if(!gl_FrontFacing)n=-n;
   vec3 rgb;
   if(clay){
     float diffuse=dot(n,normalize(vec3(-.52,.76,.45)));
     float spec=pow(max(0.,dot(n,normalize(vec3(-.55,.6,1.)))),26.);
     float edge=pow(1.-max(0.,min(1.,n.z)),2.);
     rgb=vec3(.86,.92,1.)*(.055+.44*pow(clamp(.46+.54*diffuse,0.,1.),1.48)+.19*spec+.085*edge);
   }else{
     vec2 p=n.xy*min(.48,.456/max(length(n.xy),.001));
     int slot=int(tiles.x+.5);
     int skin=int(tiles.w+.5);
     rgb=mix(sampleSwatch(float(slot),p),sampleSwatch(floor(tiles.y+.5),p),tiles.z);
     // Preserve the cast surfaces from Blender. Apply a soft shoulder to excess
     // specular response in linear RGB, without dimming the optical surfaces.
     bool lit=skin==0 ? ((slot>=11 && slot<=13)||slot==24) :
              (skin==1 ? (slot==18||slot==20) : (slot==11||slot==13));
     if(lit){
       vec3 emission=skin==0 ? vec3(.02,.86,.76) : skin==1 ? vec3(1.,.48,.035) :
                 skin==2 ? vec3(.03,.62,1.) : skin==3 ? vec3(.65,.23,1.) : skin==4 ? vec3(.29,.88,1.) : vec3(1.,.001,.045);
       if(skin>=4){
         float lens=slot==13?1.:0.;
         vec3 glass=skin==4?vec3(.76,.97,1.):vec3(1.,.14,.24);
         rgb=rgb*.20+emission*(.48+.35*tiles.z)+glass*(.20*lens+.06*tiles.z);
       }else rgb=mix(rgb,emission,.23)+emission*(.07+.44*tiles.z);
     }else{
       float peak=max(rgb.r,max(rgb.g,rgb.b));
       float shoulder=smoothstep(.22,1.0,peak);
       vec3 dye=vec3(1.);
       if(skin==0){
         if(slot==0||slot==14)dye=vec3(1.08,1.12,1.15);
         if(slot==6||slot==7)dye=vec3(.74,1.06,1.04);
         if(slot==1||slot==2)dye=vec3(.83,.90,.91);
       }else if(skin==1){
         if(slot<=3)dye=vec3(.96,.63,.68);
         if(slot==4)dye=vec3(1.16,.77,.83);
         if(slot==9||slot==10)dye=vec3(1.05,.92,.61);
       }else if(skin==2){
         if(slot==0||slot==1)dye=vec3(.67,.84,1.);
         if(slot==2)dye=vec3(.58,.71,.81);
         if(slot==6||slot==7)dye=vec3(.77,.85,.92);
         if(slot==8||slot==9)dye=vec3(.88,.88,.81);
       }else if(skin==3){
         if(slot==0||slot==1)dye=vec3(1.16,.91,1.32);
         if(slot==2)dye=vec3(.83,.75,.92);
         if(slot==3||slot==4||slot==5)dye=vec3(.72,.74,.89);
         if(slot==8||slot==9||slot==10)dye=vec3(1.09,.85,.79);
       }
       if(skin<4){
          rgb*=dye;
          rgb*=1.-.17*shoulder;
       }
     }
   }
   gl_FragColor=vec4(rgb,1.);
   #include <colorspace_fragment>
 }`,il=i=>(i=mf(i,0,1),i*i*(3-2*i)),gi=(i,e,t,n,s)=>il((i-e)/(t-e))*(1-il((i-n)/(s-n)));function vf(i,e){return i?i===5?.46*gi(e,6.48,6.82,6.89,7.2)+gi(e,7.25,9.64,9.91,10.31):i===4?gi(e,1.1,2.6,3.5,4.65):i===3?gi(e,4.08,4.85,5.58,6.36):(1.24*(i===1?gi(e,4.3,4.88,5.57,6.62):gi(e,1.45,2.67,3.4,4.6))+.95*gi(e,9.62,10.12,10.56,11.51))/2.19:0}var yf=new _t({transparent:!0,depthWrite:!1,side:St,vertexShader:"varying vec2 p;void main(){p=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",fragmentShader:`varying vec2 p;void main(){float d=dot(p,p);gl_FragColor=vec4(.029,.039,.058,(.12*exp(-4.*d)+.11*exp(-14.*d))*(1.-smoothstep(.6,1.,d)));
 #include <colorspace_fragment>
 }`});function sl(i,e,t,n,s=0){let r=new yt(new An(t,n),yf);return r.rotation.order="YXZ",r.rotation.x=-Math.PI/2,r.rotation.y=s,r.position.set(i,-.002,e),r}var Ds=class{constructor(e,t){Ea(e);let n=new DataView(e).getUint32(0,!0),s=JSON.parse(new TextDecoder().decode(new Uint8Array(e,4,n-4)));function r(f,p){let x=new f(e,n,p);return n+=x.byteLength,n=Math.ceil(n/4)*4,x}let{names:a,materials:o,count:c,rows:l,frames:h,groups:u}=s;this.meta=s,this.stride=c*12,this.keys=r(Float32Array,h*this.stride),this.current=new Float32Array(this.stride),this.poses=new Wn(this.current,3,c,Tt,Ot),this.isCross=a.includes("Aster_Latch"),this.bow=a.indexOf("Aster_ThanCung"),this.palm=a.indexOf("Gauntlet.R"),this.colors=Array.from({length:48},()=>new it(0,0,0,0));for(let f=0;f<o.length;f++)this.colors[f].set(o[f][0],o[f][1],0,s.style??0);if(this.mat=new _t({vertexShader:gf,fragmentShader:_f,side:St,toneMapped:!1,uniforms:{atlas:{value:t},rows:{value:l},colors:{value:this.colors},clay:{value:!1},poses:{value:this.poses}}}),this.scene=new oi,this.meshes=u.map(([f,p])=>{let x=new Gt;x.setAttribute("geom",new ft(r(Int16Array,f*4),4)),x.setAttribute("detail",new ft(r(Int8Array,f*4),4)),x.setIndex(new ft(r(Uint32Array,p),1)),x.boundingSphere=new cn(new F,6);let _=new yt(x,this.mat);return _.frustumCulled=!1,_.matrixAutoUpdate=!1,this.scene.add(_),_}),n!==e.byteLength||this.bow<0||this.palm<0)throw Error("T\u1EC7p m\xF4 h\xECnh kh\xF4ng h\u1EE3p l\u1EC7");this.wing=a.indexOf("Falconry"),this.helmet=a.indexOf("Visage"),this.left=a.indexOf("Gauntlet.L"),this.floor=[sl(.02,0,1.09,.72)];for(let f of["Boot.L","Boot.R"]){let p=a.indexOf(f)*12;this.floor.push(sl(this.keys[p+3],this.keys[p+11]+.057,.3,.37))}this.scene.add(...this.floor)}pose(e,t,n){let{keys:s,current:r,stride:a,mat:o,colors:c,meta:l,meshes:h}=this,u=e*30,f=u<295?u:u<316?295+(u-295)*6:u+105,p=Math.min(l.frames-2,Math.floor(f)),x=f-p;for(let m=0,d=p*a;m<a;m++,d++)r[m]=s[d]+(s[d+a]-s[d])*x;this.poses.needsUpdate=!0,o.uniforms.clay.value=n;for(let m=0;m<l.materials.length;m++){let[,,d,w]=l.materials[m];c[m].z=vf(d,e-w)}o.uniformsNeedUpdate=!0,h[0].visible=[0,1,4,5].includes(t),h[1].visible=t===0||t===2,h[2].visible=[0,1,3,4].includes(t);for(let[m,d]of[[1,this.wing],[2,this.bow]]){let w=h[m];if(w.matrix.identity(),t===m+1){let T=d*12;w.matrix.set(...r.subarray(T,T+12),0,0,0,1).invert(),t===3&&this.isCross&&w.matrix.premultiply(xf)}w.matrixWorldNeedsUpdate=!0}for(let m of this.floor)m.visible=t===0||t===1;let _;if(t===4||t===5){let m=d=>$o(r[12*d+3],r[12*d+7],r[12*d+11]);_=t===4?m(this.isCross?this.palm:this.bow).lerp(m(this.left),.5):m(this.helmet).add($o(0,.022,0))}return{clock:e,focus:_,style:l.style??0}}};var _i=[[[-477,1454,-193],[-468,1367,-277],[-453,1818,306],[-429,1821,347],[-428,1821,348],[-392,1417,-315],[-306,8,143],[-301,5,157],[-264,1314,-401],[-251,3,179],[-232,1708,-239],[-199,1365,-391],[-150,1801,-203],[-141,1789,-228],[-61,292,-283],[-61,288,-281],[-57,1729,-299],[53,5,-106],[95,5,-108],[99,2,-96],[117,7,120],[130,8,88],[506,2004,406],[513,2024,393],[521,2112,233],[531,2114,142],[541,2080,311],[601,2098,254],[613,2060,319],[625,2077,272],[640,2090,169],[640,2090,170],[649,1271,418],[652,1268,415],[673,1263,386],[720,1891,239],[754,1946,117],[754,1945,118],[759,1693,-226],[761,1678,-226],[822,1405,-28],[843,1548,-156],[851,1693,-166],[852,1678,-167],[883,1593,-105],[92,2,-100],[-287,4,175],[-304,6,144],[-435,1365,-307],[-449,1366,-296],[-459,1457,-214],[116,311,-277],[129,11,109],[-253,9,202],[-200,8,-38],[-193,1766,-216],[-138,1795,-222],[-154,1795,-213],[-204,4,-31],[-307,9,166],[708,1266,337],[699,1212,345],[-214,20,-32],[137,1008,900],[149,1008,894],[203,1006,860],[141,991,901],[153,992,894],[126,989,907],[100,21,156],[131,9,88],[110,5,120],[47,5,-105],[99,6,-108],[98,7,-109],[-209,4,-29],[-303,8,133],[-309,9,153],[-371,1414,-328],[-411,1419,-300],[-407,1360,-327],[-49,290,-283],[-48,286,-281],[114,294,-275],[113,290,-273],[-1408,1091,962],[124,12,121],[105,5,-100],[-279,15,214],[-206,5,-32],[-291,14,208],[-164,1746,-260],[-184,1745,-247],[-190,1775,-208],[115,11,131],[103,3,-96],[126,7,109],[81,0,65],[101,7,-108],[103,10,-108],[43,6,-105],[709,1262,334],[699,1207,330],[106,4,-96],[91,14,154],[130,8,98],[102,10,-109],[-282,14,213],[94,1005,916],[69,1009,921],[45,1009,925],[97,987,916],[73,990,921],[48,990,925],[13,973,917],[36,963,910]],[[-938,1507,521],[-913,1895,530],[-898,1930,536],[-896,1116,512],[-885,1080,510],[-677,2261,527],[-676,2261,528],[-492,1359,-291],[-480,2642,-321],[-343,2963,-291],[-306,8,143],[-306,380,496],[-303,9,132],[-301,5,157],[-300,20,207],[-291,3085,14],[-268,3095,-306],[-254,3097,77],[-254,3121,-243],[-251,3,179],[-230,3092,-423],[-227,2744,-639],[-199,3096,138],[-158,3147,3],[-74,295,-339],[81,3074,-716],[81,0,65],[95,5,-108],[99,2,-96],[100,3016,-767],[117,7,120],[129,2949,-809],[171,2480,-924],[247,3312,-537],[248,3313,-531],[249,3152,-696],[263,2438,-937],[341,2256,-908],[1329,3207,225],[1383,1892,88],[1403,2216,-821],[1494,2381,-833],[1666,3144,245],[1673,3145,242],[1675,3139,245],[1702,3029,-701],[1725,3156,-603],[1738,2598,122],[1742,3265,-324],[1759,3237,-385],[1764,3232,-381],[1786,3119,141],[1788,3113,145],[1818,2825,52],[1838,2789,-703],[1851,2356,-718],[1877,2917,-608],[1880,2912,-604],[1909,2396,-661],[1923,2386,-471],[1942,2568,-626],[1967,2490,-533],[1971,2655,-512],[1974,2524,-472],[-1029,1489,816],[-1029,1490,815],[-1029,1491,816],[-1027,1468,840],[-1027,1468,841],[-1027,1470,841],[-1025,1509,792],[-1025,1510,793],[-1022,1448,865],[-1022,1450,865],[-1014,1430,888],[-1003,1413,912],[-1003,1415,912],[-992,1398,930],[-992,1401,930],[-980,1383,943],[-980,1385,943],[-961,1364,950],[-961,1366,950],[-943,1343,954],[-928,1320,954],[-918,1294,947],[91,14,154],[126,7,109],[99,6,-108],[-309,9,153],[-155,382,-312],[138,302,-326],[-1009,1423,900],[-1009,1422,900],[-1008,1424,901],[-282,14,213],[149,1003,911],[196,1030,891],[138,1039,942],[128,1069,962],[101,1067,972],[116,1108,977],[89,1106,987],[-33,1438,1040],[7,1354,1043],[23,1254,1036],[-5,1253,1043],[100,21,156],[115,11,131],[106,4,-96],[105,5,-100],[47,5,-105],[-206,5,-32],[-287,4,175],[-253,9,202],[-383,1377,-439],[-151,1426,-580],[129,11,109],[92,2,-100],[131,9,88],[130,8,98],[53,5,-106],[101,7,-108],[103,3,-96],[110,5,120],[-204,4,-31],[-291,14,208],[-298,11,121],[-934,1332,955],[-200,8,-38],[-303,8,133],[-214,20,-32],[124,12,121],[43,6,-105],[-209,4,-29],[-307,9,166],[-279,15,214],[-310,12,166],[-304,6,144],[113,1014,938],[88,1007,941],[82,1035,961],[56,1028,961],[72,1065,980],[-123,1487,1020],[-63,1436,1043],[-51,1352,1054],[-77,1344,1053],[-35,1252,1047],[-61,1245,1046],[-13,1155,1021],[-39,1148,1020],[-14,1070,986],[-39,1071,984]],[[130,8,98],[115,11,131],[106,4,-96],[105,5,-100],[101,7,-108],[-300,21,207],[-279,15,214],[-200,8,-38],[-282,14,213],[-310,12,166],[-304,6,144],[876,1529,126],[877,1525,127],[875,1524,124],[874,1513,206],[871,1543,179],[882,1532,159],[882,1534,163],[880,1540,162],[879,1540,159],[754,1455,452],[766,1453,440],[769,1453,436],[766,1459,436],[763,1416,440],[761,1421,444],[188,1813,-187],[-349,1384,-463],[-109,1435,-587],[322,1551,-537],[348,1537,-512],[392,1561,-471],[398,1568,-463],[-507,1358,-259],[-383,1377,-439],[-151,1426,-580],[97,1490,-608],[283,1545,-561],[357,1565,-505],[362,1573,-497],[-397,1471,-382],[-190,1515,-525],[-191,1514,-525],[-189,1519,-523],[37,1573,-564],[38,1578,-560],[209,1628,-525],[210,1625,-528],[209,1624,-529],[281,1662,-469],[281,1659,-473],[245,1680,-452],[-74,299,-340],[-74,295,-338],[-155,382,-312],[138,302,-326],[213,383,-288],[-647,2232,447],[-646,2232,449],[-628,2235,444],[-935,1331,954],[-979,1383,943],[-1027,1469,840],[-1027,1470,840],[-1021,1517,780],[-1021,1518,781],[107,6,-96],[92,2,-100],[129,11,109],[99,6,-108],[110,5,120],[43,6,-105],[47,5,-105],[-309,9,153],[-206,5,-32],[-204,4,-31],[-214,20,-32],[-253,9,202],[-287,4,175],[874,1533,127],[873,1533,125],[869,1545,178],[874,1476,185],[879,1503,137],[870,1487,222],[-879,1511,479],[-859,1150,482],[-545,2227,412],[-541,2223,392],[-559,2232,416],[-616,2237,429],[-573,2235,407],[-601,2238,421],[-582,2237,425],[-597,2238,431],[-612,2237,437],[-709,2207,479],[-709,2207,478],[-878,1867,505],[-533,2211,439],[-712,2203,481],[-713,2203,480],[-712,2204,480],[-934,1332,955],[-980,1383,942],[-979,1385,943],[-1009,1423,900],[-1009,1422,900],[-1008,1424,901],[-1027,1469,839],[124,12,121],[131,9,88],[53,5,-106],[91,14,154],[-209,4,-29],[-291,14,208],[-301,22,207],[-303,8,133],[-298,11,121],[783,1292,313],[100,21,156],[126,7,109],[98,7,-109],[103,3,-96],[-307,9,166],[-248,0,130],[138,1002,915],[113,1014,938],[151,1021,919],[88,1007,941],[82,1035,961],[127,1038,945],[56,1028,961],[72,1065,980],[96,1066,973],[134,1072,955],[117,1068,965],[84,1106,988],[122,1111,970],[105,1108,980],[-53,1555,997],[-28,1555,993],[26,1554,970],[12,1555,979],[-6,1555,988],[-123,1487,1020],[-63,1436,1043],[-38,1437,1040],[16,1438,1018],[3,1438,1027],[-15,1437,1035],[-51,1352,1054],[14,1354,1037],[-4,1354,1045],[-77,1344,1053],[-35,1252,1047],[-10,1253,1043],[12,1254,1038],[-61,1245,1046],[-13,1155,1021],[-39,1148,1020],[-14,1070,986],[-39,1071,984]],[[-333,509,28],[-333,504,31],[-328,546,24],[-326,540,51],[-326,542,54],[-325,496,79],[-320,536,84],[-318,532,90],[-310,485,-125],[-307,481,-131],[-302,516,-137],[-302,552,89],[-301,568,-54],[-298,514,-144],[-297,511,-145],[-285,535,-139],[-278,525,-149],[-223,633,-20],[-222,626,-54],[-217,618,65],[-179,-70,85],[-179,-70,85],[-178,-70,85],[-177,580,-143],[-177,586,136],[-176,584,137],[-168,-25,150],[-168,-77,84],[-168,-77,84],[-167,-77,84],[-167,-77,84],[-165,-40,149],[-165,-40,149],[-163,-39,151],[-163,-39,151],[-155,-49,149],[-154,-47,150],[-149,555,-169],[-149,-49,147],[-147,-56,-84],[-134,653,-49],[-129,-77,-82],[-128,-40,-148],[-127,603,120],[-126,-39,-150],[-126,-38,-150],[-122,-77,-82],[-118,-49,-147],[-117,-47,-148],[-117,-48,-148],[-112,-49,-145],[-106,663,15],[-77,635,80],[-65,664,13],[-57,658,32],[-50,402,183],[-48,640,71],[-44,650,37],[-44,639,65],[-39,636,-84],[-38,641,-72],[-22,619,-91],[-20,618,-91],[72,298,-189],[76,195,184],[85,463,-148],[86,466,135],[88,210,-190],[115,358,166],[341,73,126],[342,72,125],[354,45,95],[360,96,112],[360,91,-119],[360,90,-118],[360,6,31],[360,5,-3],[361,91,-118],[361,37,77],[369,79,88],[381,179,63],[383,186,-65],[383,185,-65],[384,30,-19],[385,186,53],[385,29,-8],[389,43,-30],[391,42,13],[391,42,12]],[[-381,466,8],[-380,482,31],[-380,462,38],[-378,439,5],[-373,473,-85],[-178,-70,85],[-178,-70,85],[-155,-82,83],[-148,-55,-84],[-129,-78,-82],[-102,-99,83],[-97,945,-842],[-76,1073,758],[-76,1072,760],[-72,1077,756],[-70,893,854],[-66,1048,-793],[-65,1045,-804],[-22,575,-956],[-19,-112,82],[-19,-112,82],[-3,1185,-653],[1,1188,-651],[17,920,-970],[30,449,-991],[47,859,976],[47,1083,880],[48,1082,882],[54,458,984],[67,847,-1002],[77,320,960],[92,273,-920],[96,489,-1050],[105,1115,852],[108,1115,853],[110,1034,918],[118,992,-937],[119,1201,-776],[123,1203,-773],[124,662,1048],[125,1198,-781],[126,1203,-774],[129,1202,-776],[129,1098,873],[149,276,983],[185,1194,-768],[197,605,1054],[225,303,-1035],[227,512,-1061],[233,170,-962],[233,467,-1062],[237,1081,837],[253,307,1024],[278,205,975],[285,264,-1014],[295,429,-1048],[296,980,-897],[299,1043,845],[309,203,975],[312,428,1035],[327,783,-984],[331,954,897],[341,1014,-792],[353,921,-878],[356,494,1017],[359,698,994],[362,168,919],[368,589,-1006],[376,190,-922],[377,76,-795],[395,71,-708],[401,852,-850],[407,885,825],[408,136,849],[410,641,957],[426,316,-937],[440,296,918],[444,107,719],[454,159,-785],[467,143,-728],[482,492,804],[484,261,851],[487,378,-893],[504,240,-732],[505,219,703],[511,304,-738]],[[154,-663,16],[105,-698,39],[104,-698,40],[-46,-467,-18],[104,-697,38],[-54,-404,-33],[153,-663,80],[104,720,39],[104,720,40],[698,66,75],[698,69,75],[699,69,73],[698,69,71],[-634,67,72],[-634,68,73],[-634,67,74],[-634,66,73],[696,65,78],[696,69,78],[696,69,68],[224,-665,79],[209,-687,45],[240,-654,16],[248,-672,33],[234,-677,45],[266,-645,80],[280,-656,45],[311,-622,79],[313,-639,33],[299,-646,45],[328,-610,80],[349,-616,33],[358,-586,16],[431,-514,34],[364,-605,32],[387,-580,32],[339,-622,45],[373,-596,46],[368,-582,79],[431,-514,35],[369,-576,16],[365,-584,80],[283,-655,33],[300,-627,80],[187,-692,30],[189,-695,33],[157,-700,34],[173,-698,45],[141,-700,44],[141,-700,34],[34,-677,39],[206,-668,16],[210,-670,80],[206,-670,80],[34,-677,41],[206,711,33],[254,691,33],[254,691,45],[275,660,16],[273,665,79],[272,664,80],[280,679,33],[320,638,79],[324,654,45],[339,645,33],[374,585,84],[394,599,46],[380,591,16],[442,524,35],[366,626,33],[387,608,32],[366,626,45],[381,594,79],[378,595,80],[292,673,45],[141,722,34],[189,717,33],[157,722,34],[173,720,45],[157,722,44],[141,722,44],[210,692,80],[189,717,45],[699,65,73],[696,65,68],[-24,-8,-67],[-537,174,367],[-522,308,294],[-545,194,357],[-548,242,339],[-410,29,377],[-523,142,371],[-530,156,370],[-404,35,379],[-480,77,367],[-504,335,269],[-398,31,378],[-405,38,379],[-544,220,355],[-541,266,335],[-534,285,324],[-542,196,362],[-406,26,376],[-542,244,346],[-546,263,328],[-525,140,367],[-540,173,363],[-548,218,349],[-484,358,246],[3,660,-76],[-123,674,-26],[-58,680,-55],[72,598,-89],[118,525,-95],[-35,676,-64],[-104,678,-37],[-104,680,-36],[-100,682,-28],[-134,667,-9],[-81,682,-46],[-200,625,14],[-213,614,22],[112,518,-97],[16,651,-79],[-36,670,-65],[-343,527,186],[-343,527,187]]];var Ca=[[[-362,18,72],[-354,8,87],[-350,4,87],[-335,29,122],[-257,59,-186],[-243,7,-179],[-240,4,-177],[-238,22,-191],[-232,3,-175],[-195,1005,-256],[-187,14,-171],[95,8,366],[126,29,392],[139,25,391],[138,1542,-218],[160,0,365],[195,29,392],[208,59,397],[212,2,365],[211,4,78],[243,15,311],[242,14,333],[-853,1646,485],[-852,1549,485],[-853,1556,485],[-852,1653,485],[-850,1548,487],[-850,1654,487],[-848,1657,486],[-790,1547,552],[-789,1649,553],[-785,1663,549],[-784,1649,556],[-785,1662,550],[-780,1663,551],[-778,1549,558],[-770,1655,560],[-768,1659,558],[-754,1558,563],[-752,1548,563],[-359,15,50],[-249,63,-192],[-234,18,-189],[-195,1009,-256],[-181,1008,-258],[-140,18,-154],[-75,2083,-16],[-74,2083,-16],[-71,2082,-126],[-73,2090,-66],[-71,2026,111],[-70,2056,-188],[-47,2081,-125],[-43,2081,-16],[-44,2089,-65],[-28,1949,-216],[64,2037,-47],[109,2,365],[124,27,391],[126,1984,-70],[149,1958,-45],[215,7,78],[221,4,365],[221,57,392],[225,7,365],[225,8,366],[350,1500,-163],[356,1254,-186],[471,1140,-124],[473,1142,-122],[507,899,-12],[508,909,-13],[-358,14,50],[-354,7,86],[-351,15,30],[-336,27,120],[-240,22,-190],[-181,1004,-258],[-163,0,-148],[-74,1363,609],[33,1655,619],[32,1657,618],[42,1558,621],[41,1657,616],[41,1659,615],[45,1649,617],[51,1559,619],[214,22,65],[215,22,66],[238,18,354],[246,1650,514],[273,1621,514],[331,1660,443],[336,1652,448],[353,1623,452],[358,1608,451],[396,1667,214],[398,1666,153],[401,1622,364],[407,1615,356],[412,1599,358],[417,1614,164],[-880,1544,428],[-879,1634,438],[-878,1536,429],[-878,1537,438],[-879,1544,438],[-878,1641,438],[-878,1642,429],[-877,1644,428],[-874,1645,439],[-863,1591,222],[-846,1564,133],[-846,1584,123],[-846,1632,225],[-842,1565,118],[-825,1630,127],[-760,1564,4],[-757,1580,10],[-579,1616,-95],[-341,2,91],[-212,1982,-210],[-210,2025,58],[-208,2029,12],[-207,2017,79],[-139,2039,-203],[-129,2051,-192],[-124,2054,-187],[-7,2064,-144],[3,2054,-182],[9,2050,-187],[20,2035,-199],[20,2039,-197],[69,2017,89],[74,2025,68],[75,2029,21],[94,1982,-199],[97,1981,-198],[100,4,365],[191,0,78],[301,1703,-144],[331,1703,-73],[352,1461,-168],[444,817,-51],[467,840,-38],[484,1199,-106],[504,897,-17],[507,899,-10],[506,909,-3],[508,911,-11]],[[-3018,139,-1472],[-3013,137,-1470],[-3012,140,-1474],[-3011,231,-1549],[-3009,227,-1548],[-3008,232,-1549],[-3007,228,-1548],[-2980,148,-1471],[-2923,1009,-559],[-2915,990,-518],[-2838,40,-554],[-2801,958,-932],[-2782,3,-451],[-2778,0,-452],[-2433,969,-992],[-2368,1013,-895],[-2264,2,379],[-2253,1,387],[-2253,25,406],[-2250,15,404],[-2243,26,412],[-2158,7,396],[-2154,1,384],[-2128,1238,568],[-2127,1288,541],[-2093,1,354],[-1969,1352,435],[-1834,1139,674],[-1833,2,75],[-1807,0,2],[-1800,3,-7],[-1787,16,2],[-1787,984,760],[-1784,21,12],[-1570,1239,306],[-3066,226,-1547],[-3065,225,-1547],[-3061,242,-1544],[-3054,140,-1449],[-3054,169,-1490],[-3053,210,-1543],[-3048,129,-1414],[-3016,172,-1507],[-2999,143,-1473],[-2989,833,-562],[-2982,769,-553],[-2937,898,-486],[-2892,1032,-578],[-2871,858,-1008],[-2867,1037,-613],[-2835,31,-565],[-2745,990,-919],[-2490,1,-908],[-2410,3,-855],[-2363,789,-982],[-2352,873,-965],[-2281,1034,507],[-2271,834,566],[-2267,0,363],[-2260,818,577],[-2241,21,410],[-2229,1346,307],[-2218,1357,300],[-2217,1385,216],[-2178,1014,598],[-2152,13,401],[-2070,1298,530],[-1995,987,688],[-1944,1385,3],[-1870,1357,382],[-1842,1,83],[-1840,877,739],[-1828,0,-37],[-1819,18,87],[-1788,798,707],[-1770,1007,752],[-1634,877,647],[-1620,865,614],[-1616,1299,312],[-1591,834,35],[-1592,1288,299],[-1584,822,48],[-1569,987,498],[-3041,164,-1206],[-3017,123,-1423],[-3012,123,-1424],[-3011,236,-1548],[-3007,234,-1549],[-3006,866,-681],[-2984,939,-637],[-2984,946,-648],[-2964,161,-1475],[-2917,1015,-565],[-2837,881,-1012],[-2803,2,-546],[-2507,995,-964],[-2422,3,-865],[-2403,1034,-882],[-2400,3,-843],[-2234,13,406],[-2159,18,406],[-2139,1267,553],[-2088,13,370],[-1826,14,91],[-1817,1303,473],[-1805,3,-20],[-1804,1237,556],[-1801,2,-7],[-1796,989,757],[-1795,8,11],[-1784,26,0],[-1693,798,665],[-1643,833,631],[-1636,1298,336],[-1628,849,623],[-1614,936,632],[-1575,1264,306],[-1535,853,308],[-1535,947,255],[-3110,216,-1454],[-3110,225,-1497],[-3108,237,-1492],[-3107,216,-1494],[-3098,183,-1457],[-3082,152,-1409],[-3036,124,-1402],[-2971,219,-1524],[-2970,229,-1528],[-2965,962,-677],[-2848,870,-1018],[-2774,993,-899],[-2688,1031,-837],[-2455,972,-996],[-2449,980,-987],[-2365,1172,342],[-2348,1114,397],[-2239,7,400],[-2101,1299,531],[-2090,0,344],[-2077,13,363],[-2064,1396,324],[-2060,1412,214],[-2033,1416,258],[-1866,936,744],[-1863,1416,182],[-1847,1411,231],[-1832,1397,97],[-1815,1315,-42],[-1809,1400,149],[-1794,1396,203],[-1788,16,15],[-1732,939,736],[-1728,792,681],[-1687,1139,608],[-1658,979,703],[-1655,984,701],[-1650,989,693],[-1594,679,380],[-1593,1103,95],[-1588,1107,106],[-1575,1267,297],[-1548,822,362],[-1545,718,205],[-1544,967,143],[-1539,958,155],[-1534,771,240]],[[-291,0,569],[-220,1108,653],[-198,1094,384],[-157,1769,431],[-142,1778,436],[-136,1775,438],[-134,1769,438],[-1221,0,553],[-1221,0,558],[-1221,5,549],[-1219,5,546],[-1217,5,565],[-1215,7,568],[-1215,29,537],[-1214,15,537],[-1211,29,573],[-1200,29,580],[-1196,35,583],[-1174,87,507],[-1022,1485,554],[-1006,1429,574],[-839,1398,610],[-803,2014,527],[-792,2036,520],[-788,2032,526],[-769,2041,524],[-764,2043,523],[-753,2044,522],[-743,2043,521],[-740,1968,545],[-43,1799,572],[-43,1778,577],[-29,1799,498],[-22,1856,535],[-21,1857,537],[-22,1857,538],[-8,1849,542],[-7,1849,539],[3,1838,548],[5,1838,537],[8,1193,641],[16,1830,542],[15,1830,547],[22,1817,538],[25,1806,555],[24,1819,543],[28,1806,538],[29,1807,551],[44,1209,452],[89,1219,635],[91,1198,635],[108,164,541],[108,1227,484],[115,1230,488],[118,0,565],[120,1198,489],[133,50,567],[181,261,577],[249,1205,599],[248,1233,597],[247,1246,584],[249,1219,598],[251,1233,583],[252,1205,582],[252,1219,583],[-1047,1492,446],[-1042,1492,408],[-1043,1497,417],[-1022,1491,383],[-989,0,434],[-970,153,396],[-903,1366,372],[-827,2011,498],[-822,2035,458],[-816,2011,419],[-814,2035,488],[-814,2043,459],[-808,2043,483],[-806,2035,432],[-801,2043,438],[-798,2050,462],[-784,2050,480],[-777,2043,432],[-775,2012,414],[-776,2035,424],[-769,2050,454]],[[106,4,-96],[92,2,-100],[129,11,109],[124,12,121],[47,5,-105],[53,5,-106],[-206,5,-32],[-204,4,-31],[-209,4,-29],[-310,12,166],[-282,14,213],[-291,14,208],[-307,9,166],[-214,20,-32],[-299,21,208],[653,1297,396],[657,1294,394],[656,1300,390],[647,1269,407],[74,1780,-181],[-220,1479,-332],[-237,1442,-338],[-341,1387,-337],[-281,1391,-342],[-182,1606,-305],[-373,1332,-337],[-343,1330,-341],[-397,1322,-307],[-408,1419,-259],[-406,1424,-260],[-58,290,-274],[-57,286,-272],[114,311,-267],[112,293,-264],[192,414,-228],[188,376,-226],[190,394,-228],[-407,1783,268],[-407,1783,269],[-390,1785,262],[91,14,154],[81,0,65],[110,5,120],[43,6,-105],[102,10,-109],[99,6,-108],[98,7,-109],[-279,15,214],[-310,11,153],[-309,9,153],[-253,9,202],[-287,4,175],[-303,8,133],[638,1303,400],[638,1304,399],[657,1300,388],[-160,1763,-242],[-159,1771,-233],[-162,1739,-262],[-204,1712,-244],[-138,1750,-254],[-137,1796,-214],[-93,1805,-209],[-93,1811,-199],[-94,1797,-218],[-92,1815,-188],[-138,1790,-225],[-139,1772,-242],[-94,1787,-225],[-70,1821,-156],[-623,1063,387],[-577,729,426],[-583,727,415],[-579,707,409],[-374,1787,254],[-466,1760,307],[-467,1760,306],[-628,1402,386],[-626,1422,379],[130,8,98],[131,9,88],[126,7,109],[115,11,131],[100,21,156],[103,10,-108],[107,6,-96],[-300,21,207],[-301,22,207],[-200,8,-38],[-298,11,121],[694,1293,322],[694,1290,319],[692,1293,328],[703,1269,324],[705,1269,329],[704,1272,326],[703,1271,335],[701,1249,321],[692,1214,346],[694,1214,340],[694,1217,343],[693,1220,346],[14,1800,90],[18,1711,-219],[105,5,-100],[103,3,-96],[101,7,-108],[-304,6,144],[674,1284,293],[692,1292,317],[691,1296,325],[704,1273,332],[705,1269,330],[704,1267,333],[700,1243,321],[36,1774,116],[67,1801,-56],[-20,1833,24],[-4,1819,64],[17,1831,13],[47,1813,50],[-21,1834,-21],[240,1090,783],[-98,1039,887],[77,983,913],[52,987,918],[28,987,921],[6,994,919],[101,984,905],[151,995,877],[139,990,886],[122,986,896],[51,978,914],[-529,1350,691],[-443,1258,747],[-440,1262,747],[-512,1318,712],[-552,1398,641],[-545,1363,676],[-537,1346,692],[-527,1324,698],[-547,1357,671]],[[306,1810,369],[313,1792,409],[313,1789,409],[315,1822,407],[315,1785,410],[317,1823,408],[319,1885,272],[319,1789,413],[321,1823,411],[322,1892,276],[323,1821,412],[324,1841,396],[325,1812,414],[326,1288,160],[329,1275,156],[329,1274,158],[330,1892,243],[332,1840,401],[332,1272,149],[332,1272,149],[339,1263,144],[339,1262,145],[339,1262,145],[344,1262,141],[352,1700,64],[357,1702,57],[363,1260,211],[363,1901,306],[368,1247,206],[380,1237,192],[380,1237,192],[396,1922,263],[398,1916,172],[399,1916,172],[401,1917,170],[414,1925,232],[444,1919,141],[444,1920,142],[446,1886,362],[453,1919,293],[454,1874,364],[456,1438,-48],[457,1762,4],[460,1748,-6],[462,1261,342],[466,1249,336],[466,1249,336],[471,1242,327],[478,1239,319],[479,1240,319],[514,1909,256],[519,1908,251],[519,1278,366],[522,1279,366],[525,1270,358],[526,1271,358],[530,1271,355],[532,1913,216],[532,1913,216],[533,1268,348],[534,1266,343],[605,1705,295],[651,1397,-178],[651,1398,-178],[659,1751,155],[694,1664,165],[695,1482,-172],[695,1483,-172],[709,1352,-157],[710,1352,-157],[716,1447,153],[719,1348,-151],[730,1346,-142],[731,1353,-147],[732,1352,-146],[733,1346,-141],[736,1352,-144],[736,1348,-138],[760,1362,-109],[766,1369,-99],[774,1512,-76],[779,1484,-103],[782,1471,-99],[782,1493,-87],[790,1410,-50],[791,1407,-58]],[[-286,404,281],[-314,370,328],[-297,369,321],[-487,591,346],[-315,370,327],[-507,664,334],[-506,652,335],[-368,1746,221],[-408,1782,267],[-393,1785,257],[-407,1783,268],[-407,1783,269],[-390,1785,262],[-550,1544,306],[-560,1468,300],[-559,1492,300],[-620,1075,381],[-623,1063,387],[-125,559,184],[-235,381,271],[-246,375,279],[-272,369,296],[-211,399,255],[-253,372,297],[-281,369,313],[-218,388,277],[-376,388,364],[-286,368,305],[-376,388,363],[-234,406,250],[-241,401,254],[-577,729,426],[-583,727,415],[-579,707,409],[-538,698,356],[-203,405,305],[-205,404,308],[-550,660,387],[-160,452,224],[-379,1786,246],[-339,1782,220],[-365,1787,237],[-317,1773,206],[-346,1786,238],[-360,1788,246],[-374,1787,254],[-301,1768,214],[-332,1783,231],[-466,1760,307],[-467,1760,306],[-335,1538,193],[-325,1753,194],[-628,1402,386],[-626,1422,379],[-295,1762,250],[-621,1419,370],[-195,1609,140],[-195,1608,140],[-354,1783,226],[-243,1714,171],[156,1411,208],[144,1419,201],[140,1411,199],[150,1405,203],[154,1412,205],[165,1524,290],[161,1532,310],[164,1473,225],[179,1464,232],[179,1463,232],[182,1518,328],[177,1516,336],[184,1517,319],[146,1515,258],[206,1476,295],[206,1473,313],[204,1478,287],[191,1494,277],[243,1093,778],[240,1090,783],[239,1061,757],[247,1088,772],[246,1085,776],[244,1082,781],[256,1121,683],[201,1022,824],[-98,1039,887],[150,991,874],[77,983,913],[52,987,918],[28,987,921],[6,994,919],[101,984,905],[151,995,877],[139,990,886],[122,986,896],[121,982,893],[100,979,901],[76,978,909],[51,978,914],[-529,1350,691],[-443,1258,747],[-440,1262,747],[-512,1318,712],[-552,1398,641],[-545,1363,676],[-537,1346,692],[-527,1324,698],[-547,1357,671]]];var cl=["duo/base.webp","duo/VN.png","duo/BN.webp","duo/HN.webp","ung/base.png","ung/viet.png","ung/phong-loi.png","ung/nhat-thuc.png"],ll=i=>i<4?"duo/duo"+i+".bin":"ung/flight"+(i-4)+".bin",hl=Math.PI/180,ul=.064,Sf=(i,e,t)=>i+(e-i)*t;function rl(i,e,t){let n=pn.clamp((t-i)/(e-i),0,1);return n*n*(3-2*n)}var al=(i,e,t,n,s)=>rl(i,e,s)*(1-rl(t,n,s)),Qo=["doi-hinh","nhan-vat","linh-thu","vu-khi"],jo=()=>({mode:0,az:0,el:ul,t:0,mono:!1,solo:-1,zoom:1,dx:0,dy:0});function e1(i,e){i.az=hl*({front:0,angle:32,side:-90,rear:180,top:0}[e]??0),i.el=e==="top"?1.567:e==="angle"?.235:e==="side"||i.mode>=2?0:ul,i.zoom=1,i.dx=0,i.dy=0}function ol(i,e){let t=i.az;i.mode===2&&(t+=hl*(e?-90:34));let n=new F(Math.sin(t)*Math.cos(i.el),Math.sin(i.el),Math.cos(t)*Math.cos(i.el)),s=new F(Math.cos(t),0,-Math.sin(t)),r=new F().crossVectors(n,s);return{dir:n,right:s,up:r}}function In(i,e){let t=1/0,n=t,s=-t,r=-t;for(let a of i)for(let o of a){let c=(e.right.x*o[0]+e.right.y*o[1]+e.right.z*o[2])*.001,l=(e.up.x*o[0]+e.up.y*o[1]+e.up.z*o[2])*.001;t=Math.min(t,c),n=Math.min(n,l),s=Math.max(s,c),r=Math.max(r,l)}return[t,n,s,r]}var Ko=(i,e,t)=>i.map((n,s)=>Sf(n,e[s],t));function Tf(i,e,t){let{mode:n,t:s}=i,r=al(4.8,5.75,11.16,12,s),a=n===1?0:1-al(.86,1.91,11.4,12,s);if(n===3)return In([e?_i[5]:xn[2]],t);if(n===2)return e?Ko(In([_i[3]],t),In([_i[4]],t),r):In([xn[1]],t);let o=e?n?In([_i[2]],t):Ko(In([_i[0]],t),In([_i[1]],t),r):In(n?[xn[0],xn[3]]:[xn[0],xn[3],xn[1]],t);if(a>0){let c=3*e;o=Ko(o,In(n?[Ca[c],Ca[c+2]]:Ca.slice(c,c+3),t),a)}return o}function dl(i,e,t){let n=i.solo>=0,s=e/t,r=n?1:s>3.75&&e>=1350?4:s>=1.02&&e>=565?2:1,a=n?1:4/r,o=e/r,c=t/a,l=n?0:Math.min(c*.198,e<650||c<188?24:32),h=Math.max(1,c-l),u=o,f=[ol(i,0),ol(i,1)],p=f.map((S,I)=>Tf(i,I,S));if(i.mode<2&&!n){let S=Math.min(p[0][1],p[1][1]),I=Math.max(p[0][3],p[1][3]);p.forEach(B=>{B[1]=S,B[3]=I})}let x=p.map(S=>S[2]-S[0]),_=p.map(S=>S[3]-S[1]),m=+(i.solo>=4),d=n?.92:.931,w=n?+!m:pn.clamp((x[0]+.105)/(x[0]+x[1]+.21),.29,.695),A=(n?Math.min(u/x[m],h/_[m]):Math.min(w*u/x[0],(1-w)*u/x[1],h/Math.max(..._)))*d*i.zoom,R=[];for(let S=0;S<8;S++){if(n&&S!==i.solo)continue;let I=+(S>=4),B=n?0:S%4,b=p[I],y=f[I],P=o*(B%r+(I?w:0)),z=c*Math.floor(B/r),k=u*(I?1-w:w);R.push({k:S,x:P,y:z,w:k,h,unit:A,label:l,basis:y,u:(b[0]+b[2])*.5-i.dx*k/A,v:(b[1]+b[3])*.5+i.dy*h/A})}return{cells:R,rows:a,cols:r,share:w,unit:A,label:l}}function fl(i,e){let{w:t,h:n,basis:s,unit:r,u:a,v:o}=e,c=s.right.clone().multiplyScalar(a).addScaledVector(s.up,o);i.position.copy(c).addScaledVector(s.dir,12),i.lookAt(c),i.left=-t/(2*r),i.right=-i.left,i.top=n/(2*r),i.bottom=-i.top,i.updateProjectionMatrix(),i.updateMatrixWorld()}function pl(i,e,t){let n=t.mode===3&&e<4?4:t.mode;i.pose(t.t,n,t.mono)}var Ne=i=>document.getElementById(i),s1=i=>Array.from(document.querySelectorAll(i)),yi=pn.clamp,wf={back:"M15.5 5 8.5 12l7 7",next:"M8.5 5l7 7-7 7",less:"M5 12h14",more:"M5 12h14M12 5v14",reset:"M3 11a9 9 0 1 1 2.5 7M3 4v7h7",play:"M6 4.2Q6 3 7.4 3.65L20 11.1q1.4.9 0 1.8L7.4 20.35Q6 21 6 19.8Z",pause:"M6 4h4v16H6ZM14 4h4v16h-4Z",expand:"M4 15v5h5M15 4h5v5M5 19 19 5",fit:"M3 9V4h5M16 4h5v5M3 15v5h5M16 20h5v-5",close:"M5 5l14 14M19 5 5 19",tiles:"M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z",half:"M12 2.5a9.5 9.5 0 1 0 0 19 9.5 9.5 0 0 0 0-19M12 2.5v19"};function Ua(i){let e=i==="play"||i==="pause";return'<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true" fill="'+(e?"currentColor":"none")+'" stroke="'+(e?"none":"currentColor")+'" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="'+wf[i]+'"/>'+(i==="half"?'<path fill="currentColor" d="M12 3a9 9 0 0 0 0 18z"/>':"")+"</svg>"}s1("[data-i]").forEach(i=>i.innerHTML=Ua(i.dataset.i));var Af=["Nguy\xEAn b\u1EA3n","Vi\u1EC7t Nam","B\u1EA1ch Ng\u1ECDc","H\u1EAFc Ng\u1EE5c","Nguy\xEAn b\u1EA3n","Vi\u1EC7t Nam","Phong L\xF4i","Nh\u1EADt Th\u1EF1c"],Ef=["S\u01B0 V\u01B0\u01A1ng","H\u1ED9 Qu\u1ED1c","Thanh Ng\u1ECDc","Li\u1EC7t Di\u1EC7m","Thi\xEAn \u01AFng","L\u1EA1c Th\u1EA7n","L\xF4i \u0110\xECnh","Th\u1EF1c Nh\u1EADt"],_l=["su-tu","thanh-dong","bach-ngoc","hac-nguc","dai-bang","lac-vu","phong-loi","nhat-thuc"],ml=i=>i<4?"S\u01B0 t\u1EED":"\u0110\u1EA1i b\xE0ng",n1=document.querySelector("main"),Wt=document.querySelector("canvas"),vl=Ne("labels"),Ia=[],yl=[],r1=s1("[data-angle]"),bl=s1("[data-mode]"),Pa=new Array(8).fill(null),Dn=1,Jt=1,Un=!1,Us=!1,Xt=!0,Fs=!0,Ns=0,tn="front",At,xl=new qi(-1,1,1,-1,.05,40),de=jo(),Ra=(i,e)=>i.setAttribute("aria-pressed",String(e));for(let i=0;i<8;i++){let e=document.createElement("div"),t=new Image;e.className="slot",e.innerHTML='<button><img src="./'+(i<4?"leo":"ung")+'.svg" alt=""><span></span>'+Ua("expand")+"</button>",t.className="poster",t.alt="",t.draggable=!1,t.src="./eight/"+i+".webp?v=48";let n=e.firstChild;n.onclick=()=>Os(i),vl.append(t,e),Ia.push({slot:e,image:t,button:n,text:n.querySelector("span")})}for(let i=0;i<3;i++){let e=document.createElement("div");e.className="rule",vl.append(e),yl.push(e)}var t1=i=>de.mode===3?Ef[i]:Af[i];function es(){Ia.forEach(({button:i,text:e},t)=>{i.title="Xem ri\xEAng "+ml(t)+" \xB7 "+t1(t),i.setAttribute("aria-label",i.title),e.textContent=t1(t)}),Ne("focus").hidden=de.solo<0,de.solo>=0&&(Ne("current").textContent=ml(de.solo)+" \xB7 "+t1(de.solo)),bl.forEach(i=>Ra(i,de.mode===Number(i.dataset.mode))),r1.forEach(i=>Ra(i,tn===i.dataset.angle)),Ra(Ne("mono"),de.mono),Ne("mono").lastChild.textContent=de.mono?"M\xE0u g\u1ED1c":"B\u1ECF m\xE0u",Ne("play").innerHTML=Ua(Un?"pause":"play"),Ne("play").title=Un?"T\u1EA1m d\u1EEBng":"Ph\xE1t",Ne("play").setAttribute("aria-label",Ne("play").title)}function a1(){history.replaceState(null,"","#"+[Qo[de.mode],de.solo>=0?_l[de.solo]:"",de.mono?"khoi":""].filter(Boolean).join("/"))}function Ml(){let[i,...e]=location.hash.slice(1).split("/");de.mode=Math.max(0,Qo.indexOf(i)),de.solo=_l.findIndex(t=>e.includes(t)),de.mono=e.includes("khoi"),de.t=e.includes("keo")?9.8:e.includes("gam")?4.8:0,de.mode===2?tn="angle":tn="front",e.includes("sau")&&(tn="rear"),e.includes("tren")&&(tn="top"),e.includes("nghieng")&&(tn="angle"),Un=!1,Ns=0,e1(de,tn),es(),Xt=!0}function o1(i){tn=i,e1(de,i),es(),Xt=!0}function Os(i){de.solo=i,de.zoom=1,de.dx=de.dy=0,a1(),es(),Xt=!0}function Na(i){Un=Us&&i,Un&&de.t>=12&&(de.t=0),Ns=0,es(),Xt=!0}function Sl(i){Na(!1),de.t=yi(i,0,12),Xt=!0}function Fa(i){de.zoom=yi(de.zoom*i,.6,4),de.zoom<=1&&(de.dx=de.dy=0),Xt=!0}bl.forEach(i=>i.onclick=()=>{de.mode=Number(i.dataset.mode),o1(de.mode===2?"angle":"front"),a1()});r1.forEach(i=>i.onclick=()=>o1(i.dataset.angle));Ne("mono").onclick=()=>{de.mono=!de.mono,es(),a1(),Xt=!0};Ne("all").onclick=()=>Os(-1);Ne("prev").onclick=()=>Os((de.solo+7)%8);Ne("next").onclick=()=>Os((de.solo+1)%8);Ne("reset").onclick=()=>o1(de.mode===2?"angle":"front");Ne("less").onclick=()=>Fa(1/1.2);Ne("more").onclick=()=>Fa(1.2);Ne("play").onclick=()=>Na(!Un);Ne("seek").oninput=()=>Sl(Number(Ne("seek").value)/30);Ne("seek").onpointerdown=()=>Na(!1);function La(i){document.body.classList.toggle("wide",i),Ne("fit").innerHTML=Ua(i?"close":"fit"),Ne("fit").title=i?"Tho\xE1t to\xE0n m\xE0n h\xECnh":"To\xE0n m\xE0n h\xECnh",Ne("fit").setAttribute("aria-label",Ne("fit").title),Fs=!0}Ne("fit").onclick=async()=>{if(document.fullscreenElement){await document.exitFullscreen();return}if(document.body.classList.contains("wide")){La(!1);return}try{await document.documentElement.requestFullscreen()}catch{La(!0)}};document.onfullscreenchange=()=>La(!!document.fullscreenElement);var Da=new Map;Wt.onwheel=i=>{i.preventDefault(),Fa(Math.exp(-yi(i.deltaY,-135,135)*.0025))};Wt.oncontextmenu=i=>i.preventDefault();Wt.onpointerdown=i=>{Wt.setPointerCapture(i.pointerId),Da.set(i.pointerId,new Ye(i.clientX,i.clientY))};Wt.onpointermove=i=>{let e=Da.get(i.pointerId);if(!e)return;let t=new Ye(i.clientX,i.clientY),n=t.x-e.x,s=t.y-e.y,r=[...Da.values()].find(a=>a!==e);if(r||i.shiftKey||i.buttons===2){if(r){let o=e.distanceTo(r);o>3&&Fa(t.distanceTo(r)/o)}let a=r?2:1;de.dx=yi(de.dx+n/a/Dn,-.9,.9),de.dy=yi(de.dy+s/a/Jt,-.9,.9)}else tn="",de.az-=n*.009,de.el=yi(de.el+s*.009,-1.565,1.565),r1.forEach(a=>Ra(a,!1));e.copy(t),Xt=!0};Wt.onpointerup=Wt.onpointercancel=Wt.onlostpointercapture=i=>Da.delete(i.pointerId);Wt.ondblclick=()=>Ne("reset").click();window.onhashchange=Ml;window.onkeydown=i=>{if(i.key==="Escape"){document.body.classList.contains("wide")?La(!1):de.solo>=0&&Os(-1);return}i.target.matches("button,a,input,select")||(i.key===" "&&(i.preventDefault(),Na(!Un)),["ArrowRight","ArrowLeft"].includes(i.key)&&Sl(de.t+(i.key==="ArrowRight"?1:-1)/30))};new ResizeObserver(()=>Fs=!0).observe(n1);function Pn(i,e,t){i.style[e]!==t&&(i.style[e]=t)}var Ln=i=>Math.round(i*10)/10+"px";function Cf(){if(Fs){if(Fs=!1,Xt=!0,Dn=n1.clientWidth,Jt=n1.clientHeight,!Dn||!Jt)return;At&&(At.setPixelRatio(Math.min(devicePixelRatio,2.5,Math.sqrt(36e5/Dn/Jt))),At.setSize(Dn,Jt,!1))}if(!Xt||!Dn||!Jt)return;Xt=!1;let i=de.solo<0?0:Math.min(54,Jt*.14),{cells:e,rows:t,label:n}=dl(de,Dn,Jt-i),s=de.solo<0;yl.forEach((r,a)=>{r.hidden=a+1>=t,r.hidden||Pn(r,"top",Ln(Jt*(a+1)/t))}),Ia.forEach(({slot:r,image:a},o)=>{r.hidden=!s,a.classList.toggle("shown",!Pa[o]&&(!At||!de.mode&&de.t===0&&tn==="front"&&!de.mono&&de.zoom===1)&&(s||o===de.solo))}),At&&(At.setScissorTest(!1),At.clear(),At.setScissorTest(!0));for(let r of e){let{k:a,x:o,w:c,h:l,unit:h}=r,u=r.y+i,f=Pa[a],p=Ia[a],x=o+c/2;if(s){let _=Math.min(c*.68,Dn<760||Jt<450?53:72);Pn(p.slot,"left",Ln(yi(x,_,Dn-_))),Pn(p.slot,"top",Ln(u+l-Math.max(0,(l-2.3*h)*.16))),Pn(p.slot,"height",Ln(n)),Pn(p.button,"height",Ln(Math.min(n-1,29)))}if(!f){Pn(p.image,"left",Ln(x)),Pn(p.image,"top",Ln(u+l*.5)),Pn(p.image,"width",Ln(h*(a<4?4.04:1.72))),Pn(p.image,"height",Ln(h*2.43));continue}pl(f,a,de),fl(xl,r),At.setViewport(o,Jt-u-l,c,l),At.setScissor(o,Jt-u-l,c,l),At.render(f.scene,xl)}Ne("clock").textContent=de.t.toFixed(2).replace(".",",")+" / 12 s",Ne("seek").value=Math.round(de.t*30),Ne("seek").style.setProperty("--p",de.t/12*100+"%")}function Tl(i){Un&&!document.hidden&&(Ns&&(de.t=(de.t+Math.min(.15,(i-Ns)/1e3)*Number(Ne("speed").value))%12),Ns=i,Xt=!0),Cf(),requestAnimationFrame(Tl)}var i1=new Set,vi=new Set;function Rf(){let i=Pa.filter(Boolean).length;Us=i===8,Ne("progress").hidden=Us||vi.size>0&&!i1.size,Ne("progress").lastChild.textContent="\u0110ang t\u1EA3i 3D \xB7 "+i+"/8",Ne("play").disabled=!Us,Ne("issue").hidden=!vi.size,vi.size&&(Ne("issue").firstChild.textContent="Ch\u01B0a t\u1EA3i \u0111\u01B0\u1EE3c "+vi.size+" b\u1ED9.")}async function If(i){let e=new Ms().loadAsync("./"+cl[i]),t=async()=>{let a=await fetch("https://raw.githubusercontent.com/holinhcz/bach-nong-chi/86ca9c8b1d3fed96efdad035725ba3c1528ecf06/thu-vien-3d/tep/game-co-khi-v48/"+ll(i));if(!a.ok)throw Error("model");return new Response(a.body.pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()},[n,s]=await Promise.all([e,t()]);n.colorSpace=Rt,n.generateMipmaps=i>=4,n.minFilter=i>=4?dn:It;let r=new(i>=4?Ds:Ls)(s,n);r.keys=r.keys.slice();for(let a of r.meshes)for(let o of[...Object.values(a.geometry.attributes),a.geometry.index])o.onUpload(function(){this.array=null});Pa[i]=r,Xt=!0}async function Pf(i){for(;i.length;){let e=i.shift();i1.add(e);try{await If(e),vi.delete(e)}catch{vi.add(e)}finally{i1.delete(e),Rf()}}}function wl(i){for(let e=0;e<Math.min(2,i.length+1);e++)Pf(i)}Ne("retry").onclick=()=>{!At||At.getContext().isContextLost()?location.reload():wl([...vi])};function gl(){Un=!1,Us=!1,At||(document.body.classList.add("static"),Wt.style.pointerEvents="none",window.onhashchange=null,window.onkeydown=null,Object.assign(de,jo()),tn="front",es(),Fs=!0,Ne("player").before(Ne("issue"))),Ne("progress").hidden=!0,Ne("issue").hidden=!1,Ne("issue").firstChild.textContent="C\u1EA7n WebGL 2 \u0111\u1EC3 xoay v\xE0 ph\xE1t chuy\u1EC3n \u0111\u1ED9ng."}Ml();try{At=new Sa({canvas:Wt,antialias:!0,alpha:!0,powerPreference:"high-performance"}),At.autoClear=!1,Wt.addEventListener("webglcontextlost",gl),Wt.addEventListener("webglcontextrestored",()=>location.reload());let i=[0,4,1,5,2,6,3,7];de.solo>=0&&i.unshift(...i.splice(i.indexOf(de.solo),1)),wl(i)}catch{gl()}requestAnimationFrame(Tl);})();
