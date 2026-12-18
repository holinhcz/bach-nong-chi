/* V2 landscape: Bách Nông Chí library geometry and editable Blender placement. */
window.NhaVuonV2 = (() => {
  const here = new URL('./', document.currentScript.src);
  const assets = 'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/3a212fde0eacdbc11b1c8537b02154ad3ed17d6d/thu-vien-3d/tep/';
  const treeFiles = {
    cau:'cau-truong-thanh-lod2', 'cau-gia':'cau-gia-lod2', xoai:'xoai-cat-lod2',
    tram:'tram-tan-rong-lod2', tre:'tre-lang-lod2', dua:'dua-truong-thanh-lod2'
  };
  const photo = i => new URL('photo-'+String(i).padStart(2,'0')+'.jpg',here).href;
  const photoViews = [
    'Nhìn từ trước bên phải','Nhìn từ trước bên trái','Nhìn từ sau bên trái','Nhìn từ sau bên phải',
    'Mặt bằng từ trên cao','Cổng tre và hàng cây cao','Sân trước, xoài và cau','Hiên tre',
    'Từ đầu hồi bên phải','Bậc cửa và chõng tre','Giàn bầu và vườn rau','Dọc luống rau','Lối sau nhà',
    'Chuồng gà','Vườn cây phía sau','Cầu ván trên ao','Từ bờ ao nhìn về nhà','Ao cá giữa hai cây dừa',
    'Nhìn dọc hàng dâm bụt','Từ sân nhìn ra cổng','Toàn cảnh nhà vườn và cảnh quan'
  ];
  const quickPhotos=[1,6,8,11,16,15,14,5];
  async function start(T) {
    const {GLTFLoader, Texture, InstancedMesh, Object3D, Matrix4, Vector3, Quaternion, colorSpace} = T;
    const loader=new GLTFLoader();
    const get = n => new URL(n,here).href;
    const skyP = new Promise((resolve,reject)=>{
      const img=new Image();
      img.onload=()=>{
        const tx=new Texture(img);
        tx.mapping=303; // Three.EquirectangularReflectionMapping
        tx.colorSpace=colorSpace; tx.needsUpdate=true; resolve(tx);
      };
      img.onerror=()=>reject(Error('Không tải được bầu trời'));
      img.src=get('sky.jpg');
    });
    const dataP = fetch(get('layout.json.gz')).then(async r=>{
      if (!r.ok) throw Error('Không tải được bố trí cảnh quan');
      const bytes=await r.arrayBuffer();
      const hdr=new Uint8Array(bytes,0,2);
      return hdr[0]===31 && hdr[1]===139
        ? new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
        : JSON.parse(new TextDecoder().decode(bytes));
    });
    const modelKeys=Object.keys(treeFiles);
    const grassKeys=['low','tuft','rough'];
    const [sky,data,land,...models]=await Promise.all([
      skyP,dataP,loader.loadAsync(get('land.glb')),
      ...modelKeys.map(k=>loader.loadAsync(assets+treeFiles[k]+'.glb')),
      ...grassKeys.map(k=>loader.loadAsync(get(k+'.glb')))
    ]);
    const root=new Object3D();root.name='Cảnh quan Nhà vườn · V2';
    land.scene.traverse(o=>{if(o.isMesh){o.receiveShadow=true;o.castShadow=false;}});
    root.add(land.scene);
    const scratch=new Matrix4(), mat=new Matrix4(), at=new Vector3(), scale=new Vector3(), rot=new Quaternion(), axis=new Vector3(0,1,0);
    const mobile=matchMedia('(pointer: coarse)').matches || innerWidth<720;
    function batch(scene,points,size,shadow,grass) {
      const cells=new Map();
      points.forEach((p,i)=>{
        const x=p[0], y=p[1], z=p[2];
        if (grass) {
          // Retain the actual meshes around the home, but thin distant clumps.
          const near=Math.abs(x)<18 && z>-29 && z<36;
          const stride=mobile?(near?4:8):(near?2:5);
          if (i%stride) return;
        }
        const key=Math.floor((x+size*.5)/size)+':'+Math.floor((z+size*.5)/size);
        if(!cells.has(key)) cells.set(key,[]); cells.get(key).push(p);
      });
      scene.updateMatrixWorld(true);
      scene.traverse(o=>{
        if(!o.isMesh || (!grass && /^(Grass|Cỏ)([._ -]|$)/i.test(o.name)))return;
        o.material.side=2; // foliage surfaces are thin and visible from both sides.
        for (const pts of cells.values()) {
          const inst=new InstancedMesh(o.geometry,o.material,pts.length);
          inst.castShadow=shadow && pts.some(p=>Math.hypot(p[0],p[2])<34);
          inst.receiveShadow=true;
          pts.forEach(([x,y,z,s,a],i)=>{
            at.set(x,y,z);const spread=grass?(mobile?1.32:1.19):1;scale.set(s*spread,s,s*spread);rot.setFromAxisAngle(axis,a);
            scratch.compose(at,rot,scale);
            mat.multiplyMatrices(scratch,o.matrixWorld);
            inst.setMatrixAt(i,mat);
          });
          inst.instanceMatrix.needsUpdate=true; inst.computeBoundingSphere();
          root.add(inst);
        }
      });
    }
    modelKeys.forEach((k,i)=>batch(models[i].scene,data.trees[k],36,true,false));
    grassKeys.forEach((k,i)=>batch(models[modelKeys.length+i].scene,data.grass[k],12,false,true));
    return {
      sky,
      addTo(scene, model) {
        model.traverse(o=>{
          if(o.isMesh && !Array.isArray(o.material) &&
             ['Các lớp đất dưới nền','Đất cắt lớp','Cỏ lẫn rơm'].includes(o.material?.name)) o.visible=false;
        });
        scene.add(root);
        scene.background=sky;scene.backgroundIntensity=1.03;
        const badge=document.querySelector('header small');
        if(badge) badge.textContent='NÔNG BÁCH CHÍ / NAM BỘ · V2';
        document.documentElement.dataset.gardenVersion='2';
      },
      counts:{trees:Object.values(data.trees).flat().length,grass:Object.values(data.grass).flat().length}
    };
  }
  return {start,photo,photoViews,quickPhotos};
})();
