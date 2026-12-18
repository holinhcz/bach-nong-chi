/* V2 landscape: Bách Nông Chí library geometry and editable Blender placement. */
window.NhaVuonV2 = (() => {
  const here = new URL('./', document.currentScript.src);
  const assets = 'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/3a212fde0eacdbc11b1c8537b02154ad3ed17d6d/thu-vien-3d/tep/';
  const treeFiles = {
    cau:'cau-truong-thanh-lod2', 'cau-gia':'cau-gia-lod2', xoai:'xoai-cat-lod2',
    tram:'tram-tan-rong-lod2', tre:'tre-lang-lod2', dua:'dua-truong-thanh-lod2'
  };
  const photo = i => new URL('photo-'+String(i).padStart(2,'0')+'.jpg?v=5',here).href;
  const photoViews = [
    'Nhìn từ trước bên phải','Nhìn từ trước bên trái','Nhìn từ sau bên trái','Nhìn từ sau bên phải',
    'Mặt bằng từ trên cao','Cổng tre và hàng cây cao','Sân trước, xoài và cau','Hiên tre',
    'Từ đầu hồi bên phải','Bậc cửa và chõng tre','Giàn bầu và vườn rau','Dọc luống rau','Lối sau nhà',
    'Chuồng gà','Vườn cây phía sau','Cầu ván trên ao','Từ bờ ao nhìn về nhà','Ao cá giữa hai cây dừa',
    'Nhìn dọc hàng dâm bụt','Từ sân nhìn ra cổng','Toàn cảnh nhà vườn và cảnh quan'
  ];
  const frames=window.GardenBlenderFrames || Array.from({length:21},(_,i)=>i+1);
  const frameTitle=i=>photoViews[frames[i]-1];
  const albumIndex=number=>Math.max(0,frames.indexOf(number));
  const quickPhotos=[1,6,8,11,16,15,14,5].map(number=>frames.includes(number)?number:(frames.includes(21)&&number===1?21:6));
  const fullFront={cau:'cau-truong-thanh','cau-gia':'cau-gia',xoai:'xoai-cat'};
  const front=p=>p[2]>13 && p[2]<30 && Math.abs(p[0])<14;
  async function start(T) {
    const {GLTFLoader, Texture, InstancedMesh, Object3D, Matrix4, Vector3, Quaternion, Mesh, SphereGeometry, MeshBasicMaterial, DirectionalLight, colorSpace} = T;
    const loader=new GLTFLoader();
    const get = n => new URL(n,here).href;
    const skyP = new Promise((resolve,reject)=>{
      const img=new Image();
      img.onload=()=>{
        const tx=new Texture(img);
        tx.mapping=300; // UV mapping on the panorama sphere
        tx.colorSpace=colorSpace; tx.needsUpdate=true; resolve(tx);
      };
      img.onerror=()=>reject(Error('Không tải được bầu trời'));
      img.src=get('sky-blender.jpg');
    });
    const profileP=fetch(get('lighting-blender.json')).then(r=>{if(!r.ok)throw Error('Thiếu bản ánh sáng xuất từ Blender');return r.json();});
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
    const frontP=Promise.all(Object.entries(fullFront).map(async ([k,id])=>[k,(await loader.loadAsync(window.NhaVuonTrees.url(id))).scene]));
    const [sky,profile,data,land,...models]=await Promise.all([
      skyP,profileP,dataP,loader.loadAsync(get('land.glb')),
      ...modelKeys.map(k=>loader.loadAsync(assets+treeFiles[k]+'.glb')),
      ...grassKeys.map(k=>loader.loadAsync(get(k+'.glb')))
    ]);
    const root=new Object3D();root.name='Cảnh quan Nhà vườn · bản Blender';
    const dome=new Mesh(new SphereGeometry(155,48,24),new MeshBasicMaterial({
      map:sky,side:1,toneMapped:false,depthWrite:false,depthTest:false
    }));
    dome.name='Panorama bản render Blender';dome.frustumCulled=false;dome.renderOrder=-900;root.add(dome);
    land.scene.traverse(o=>{if(o.isMesh){
      o.receiveShadow=true;o.castShadow=false;
      o.material.onBeforeCompile=shader=>{
        shader.vertexShader='varying vec3 groundP;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n groundP=(modelMatrix*vec4(position,1.0)).xyz;');
        const fn=[
          'varying vec3 groundP;',
          'float soilHash(vec2 p){return fract(sin(dot(p,vec2(17.27,91.7)))*4473.154);}',
          'float soilNoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);return mix(mix(soilHash(i),soilHash(i+vec2(1.,0.)),f.x),mix(soilHash(i+vec2(0.,1.)),soilHash(i+vec2(1.,1.)),f.x),f.y);}'
        ].join('\n')+'\n';
        shader.fragmentShader=fn+shader.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n vec2 gXY=groundP.xz; float soil=0.68+0.42*soilNoise(gXY*7.)+0.20*soilNoise(gXY*27.)+0.17*soilNoise(gXY*1.2); diffuseColor.rgb*=soil;');
      };
      o.material.customProgramCacheKey=()=> 'garden-v3-soil';
    }});
    root.add(land.scene);
    const scratch=new Matrix4(), mat=new Matrix4(), at=new Vector3(), scale=new Vector3(), rot=new Quaternion(), axis=new Vector3(0,1,0);
    const mobile=matchMedia('(pointer: coarse)').matches || innerWidth<720;
    function batch(scene,points,size,shadow,grass,sourceExact=false) {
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
        if(!o.isMesh || (!sourceExact && !grass && /^(Grass|Cỏ)([._ -]|$)/i.test(o.name)))return;
        if(grass)o.material.side=2;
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
    const detailedFront=Object.fromEntries(await frontP);
    modelKeys.forEach((k,i)=>{
      const mdl=models[i].scene;
      const pts=data.trees[k];const full=detailedFront[k];
      batch(mdl,full?pts.filter(p=>!front(p)):pts,36,true,false);
      if(full){batch(full,pts.filter(front),36,true,false,true);}
    });
    grassKeys.forEach((k,i)=>batch(models[modelKeys.length+i].scene,data.grass[k],12,false,true));
    return {
      sky:null,
      profile,
      followSky(camera){dome.position.copy(camera.position);},
      applyLighting(scene,hemi,key,renderer) {
        const a=profile.ambient;
        hemi.color.setRGB(...a.color);
        hemi.groundColor.setRGB(a.color[0]*.76,a.color[1]*.76,a.color[2]*.76);
        hemi.intensity=a.strength*1.60;
        renderer.toneMappingExposure=1.055*Math.pow(2,profile.exposureEV-profile.sourceEV);
        const setSun=(light,record)=>{
          light.position.set(...record.position);light.color.setRGB(...record.color);light.intensity=record.energy*(2.65/3);
          if(light.castShadow)light.shadow.radius=Math.max(1,record.angularSize*12);
        };
        setSun(key,profile.suns[0]);
        const fill=new DirectionalLight();setSun(fill,profile.suns[1]);scene.add(fill);
        return renderer.toneMappingExposure;
      },
      addTo(scene, model) {
        model.traverse(o=>{
          if(o.isMesh && !Array.isArray(o.material) &&
             ['Các lớp đất dưới nền','Đất cắt lớp','Cỏ lẫn rơm'].includes(o.material?.name)) o.visible=false;
        });
        scene.add(root);
        scene.background=null;
        const badge=document.querySelector('header small');
        if(badge) badge.textContent='NÔNG BÁCH CHÍ / NAM BỘ · BLENDER';
        document.documentElement.dataset.gardenVersion='5';
      },
      counts:{trees:Object.values(data.trees).flat().length,grass:Object.values(data.grass).flat().length,foregroundFull:Object.entries(data.trees).filter(([k])=>detailedFront[k]).flatMap(([,ps])=>ps.filter(front)).length}
    };
  }
  return {start,photo,photoViews:frames.map((_,i)=>frameTitle(i)),quickPhotos,frames,albumIndex};
})();
