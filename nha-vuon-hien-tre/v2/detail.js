/* Exact library variants for close viewing. Fruits, leaves, and textures come from the source GLB. */
window.NhaVuonTrees=(()=>{
  const base='https://raw.githubusercontent.com/holinhcz/bach-nong-chi/3a212fde0eacdbc11b1c8537b02154ad3ed17d6d/thu-vien-3d/tep/';
  const labels={
    'dua-truong-thanh':'Dừa trưởng thành','dua-sai-qua':'Dừa sai quả',
    'chuoi-moc-bui':'Chuối mọc bụi','chuoi-triu-buong':'Chuối trĩu buồng',
    'mit-dai':'Mít dai','vu-sua-lo-ren':'Vú sữa Lò Rèn','xoai-cat':'Xoài cát',
    'man-roi':'Mận roi','sa-po-che':'Sa pô chê','buoi-da-xanh':'Bưởi da xanh',
    'buoi-da-xanh-nghieng':'Bưởi da xanh dáng nghiêng','oi-ta':'Ổi ta','oi-ta-nghieng':'Ổi ta dáng nghiêng'
  };
  const useMaterial = mat => {
    if (!mat || !/leaf|leaves|foliage|frond|^lá\b/i.test(mat.name) || mat.userData.gardenLeafTone) return;
    mat.userData.gardenLeafTone=true;
    // Preserve source winding: vú sữa has separate green tops and copper undersides.
    mat.onBeforeCompile=shader=>{
      shader.fragmentShader=shader.fragmentShader.replace('#include <color_fragment>',`
        #include <color_fragment>
        float gardenLuminance=max(dot(diffuseColor.rgb,vec3(0.2126,0.7152,0.0722)),0.0001);
        float gardenSoftTone=0.095*pow(gardenLuminance/0.095,0.68);
        diffuseColor.rgb*=clamp(mix(1.0,gardenSoftTone/gardenLuminance,0.78),0.51,1.83);
      `);
    };
    mat.customProgramCacheKey=()=> 'garden-v3-leaf-luminance';
    mat.needsUpdate=true;
  };
  const toneObject = object => object.traverse(o=>{
    if (!o.isMesh) return;
    (Array.isArray(o.material)?o.material:[o.material]).forEach(useMaterial);
  });
  const url=k=>base+encodeURIComponent(k)+'.glb';
  function create(T, model) {
    const {GLTFLoader, Vector3, Box3, Object3D}=T;
    const loader=new GLTFLoader();
    const anchors=new Map();
    const cached=new Map(), active=new Map(), failed=new Map(), requests=new Map();
    const limit=(matchMedia('(pointer: coarse)').matches||innerWidth<720)?2:3;
    const toKey=o=>(o.userData?.library||'').replace(/-lod[12]$/,'');
    model.traverse(o=>{
      const key=toKey(o);if(!Object.hasOwn(labels,key)||anchors.has(key))return;
      const anchor=new Object3D();anchor.name='Cây thư viện nguyên bản · '+key;
      const old=o.children.slice();
      old.forEach(c=>{c.userData.gardenTreeOriginal=true;});
      o.add(anchor);anchors.set(key,{root:o,old,anchor,key});
    });
    let selected=null,time=0,sequence=0;
    const textureList=m=>Object.values(m).filter(x=>x?.isTexture);
    function dispose(asset) {
      const gg=new Set(),mm=new Set(),tt=new Set(),img=new Set();
      asset.traverse(o=>{if(!o.isMesh)return;gg.add(o.geometry);for(const m of Array.isArray(o.material)?o.material:[o.material])mm.add(m);});
      gg.forEach(x=>x.dispose());mm.forEach(x=>{textureList(x).forEach(t=>tt.add(t));x.dispose();});
      tt.forEach(x=>{const image=x.source?.data;if(image?.close)img.add(image);x.dispose();});img.forEach(x=>x.close());
    }
    function trim() {
      if(cached.size<=5)return;
      for(const [k,o] of cached) {
        if(active.has(k)||k===selected)continue;
        cached.delete(k);dispose(o);
        if(cached.size<=5)break;
      }
    }
    function load(key) {
      if(cached.has(key)){const x=cached.get(key);cached.delete(key);cached.set(key,x);return Promise.resolve(x);}
      if(requests.has(key))return requests.get(key);
      const p=loader.loadAsync(url(key)).then(g=>{
        const o=g.scene; const extras=[];
        o.traverse(n=>{
          if(n.isMesh){
            if(/^(Grass|Cỏ)([._ -]|$)/i.test(n.name))extras.push(n);
            n.castShadow=true;n.receiveShadow=true;
          }
        });
        extras.forEach(n=>n.removeFromParent());
        toneObject(o);
        cached.set(key,o);failed.delete(key);return o;
      }).catch(err=>{failed.set(key,Date.now());throw err;}).finally(()=>requests.delete(key));
      requests.set(key,p);return p;
    }
    function apply(k,detail) {
      if(active.has(k))return false;
      const rec=anchors.get(k);if(!rec)return false;
      rec.anchor.add(detail);rec.old.forEach(o=>o.visible=false);
      rec.anchor.updateWorldMatrix(true,true);active.set(k,detail);return true;
    }
    function hide(k) {
      const rec=anchors.get(k),asset=active.get(k);if(!rec||!asset)return;
      asset.removeFromParent();rec.old.forEach(o=>o.visible=true);active.delete(k);
    }
    function observe(pos,refresh) {
      const now=performance.now();if(now-time<220)return;time=now;
      const sorted=[...anchors.values()].map(x=>{
        const pt=x.root.getWorldPosition(new Vector3());pt.y+=1.9;
        return [x.key,pos.distanceTo(pt)];
      }).filter(x=>x[1]<15.5||x[0]===selected).sort((a,b)=>a[1]-b[1]);
      const wanted=new Set(selected?[selected,...sorted.filter(x=>x[0]!==selected).slice(0,limit-1).map(x=>x[0])]:sorted.slice(0,limit).map(x=>x[0]));
      for (const k of active.keys()) if(!wanted.has(k)) hide(k);
      for (const k of wanted) {
        if (active.has(k) || requests.has(k)||Date.now()-(failed.get(k)||0)<15000) continue;
        if(requests.size>=2)break;
        load(k).then(o=>{if(wanted.has(k)&&(k===selected||pos.distanceTo(anchors.get(k).root.getWorldPosition(new Vector3()))<20)&&apply(k,o))refresh();trim();})
          .catch(()=>{});
      }
      trim();
    }
    async function focus(k) {
      const current=++sequence;
      if(!anchors.has(k))throw Error('Không tìm thấy cây trong vườn.');
      selected=k;
      const full=await load(k);
      if(current!==sequence)return null;
      apply(k,full);
      const specimen=full.clone(true);specimen.updateMatrixWorld(true);
      const box=new Box3().setFromObject(specimen,true);
      const center=box.getCenter(new Vector3()),size=box.getSize(new Vector3());
      const fruits=new Box3(),parts=[];
      specimen.traverse(o=>{
        if(o.isMesh&&/^(fruit|bunch|quả|trái)/i.test(o.name)){
          parts.push(o);fruits.union(new Box3().setFromObject(o,true));
        }
      });
      let fruit=null;
      if(!fruits.isEmpty()){
        const middle=fruits.getCenter(new Vector3()),ext=fruits.getSize(new Vector3()),v=new Vector3();
        let best=-Infinity,point=middle.clone();
        for(const o of parts){
          const a=o.geometry.attributes.position;
          for(let i=0;i<a.count;i+=Math.max(1,Math.floor(a.count/8000))){
            v.fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld);
            const score=.57*(v.x-middle.x)+.80*(v.z-middle.z)+.24*(v.y-middle.y);
            if(score>best){best=score;point.copy(v);}
          }
        }
        const spread=Math.min(1.85,Math.max(.9,ext.x*.38,ext.y*.46,ext.z*.38));
        fruit={center:point,size:new Vector3(spread,spread,spread)};
      }
      trim();return {center,size,specimen,fruit};
    }
    function release(){selected=null;sequence++;}
    function isOriginal(o) {
      for(let a=o;a&&a!==model;a=a.parent){if(a.userData?.gardenTreeOriginal)return true;}
      return false;
    }
    return {focus,observe,release,isOriginal,list:[...anchors.keys()],active:()=>[...active.keys()]};
  }
  function mount(detail,focusFn,fruitFn,exitFn) {
    const button=document.querySelector('#tree-button'),panel=document.querySelector('#tree-controls');
    const select=document.querySelector('#tree-species'),status=document.querySelector('#tree-status');
    detail.list.forEach(k=>{const o=document.createElement('option');o.value=k;o.textContent=labels[k];select.append(o);});
    button.disabled=!detail.list.length;
    button.onclick=()=>{
      panel.hidden=!panel.hidden;button.setAttribute('aria-expanded',String(!panel.hidden));
      if(!panel.hidden)select.focus();
    };
    let rev=0;
    async function choose() {
      const k=select.value;if(!k)return;const no=++rev;
      status.textContent='Đang mở mẫu gốc '+labels[k]+'…';
      try {
        const b=await detail.focus(k);if(no!==rev||!b)return;
        focusFn(b);
        document.querySelector('#tree-fruit').hidden=!b.fruit;
        document.querySelector('#tree-fruit').onclick=()=>fruitFn(b.fruit);
        document.querySelector('#tree-exit').hidden=false;
        status.textContent=labels[k]+' · mẫu gốc đầy đủ. Kéo để xoay, phóng gần để soi.';
      } catch {
        if(no!==rev)return;
        status.textContent='Chưa tải được mẫu đầy đủ. Bấm “Mở cây” để thử lại.';
      }
    }
    select.onchange=choose;
    document.querySelector('#tree-open').onclick=choose;
    document.querySelector('#tree-exit').onclick=()=>{rev++;exitFn();};

  }
  return {create,mount,toneObject,url};
})();
