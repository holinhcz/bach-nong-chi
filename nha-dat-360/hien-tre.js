// Join the two static glTF layers for download only. Preserve the unposed
// hinges, original vertex colours and _SOLO attributes from the exporter.
function unpack(bytes){
  const length=new DataView(bytes).getUint32(12,true);
  const json=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,length)));
  return [json,new Uint8Array(bytes,28+length)];
}

export function combineHouse(structure,contents){
  const [house,base]=unpack(structure),[props,extra]=unpack(contents);
  const offsets={};
  for(const k of ['bufferViews','accessors','images','textures','materials','meshes','nodes']){
    offsets[k]=house[k].length;
  }
  for(const v of props.bufferViews)v.byteOffset+=base.length;
  for(const a of [...props.accessors,...props.images])a.bufferView+=offsets.bufferViews;
  for(const t of props.textures)t.source+=offsets.images;
  for(const m of props.materials){
    const p=m.pbrMetallicRoughness;
    for(const t of [p.baseColorTexture,p.metallicRoughnessTexture,m.normalTexture]){
      if(t)t.index+=offsets.textures;
    }
  }
  for(const mesh of props.meshes)for(const p of mesh.primitives){
    p.material+=offsets.materials;
    p.indices+=offsets.accessors;
    for(const attr of Object.keys(p.attributes))p.attributes[attr]+=offsets.accessors;
  }
  for(const n of props.nodes){
    if(n.mesh!==undefined)n.mesh+=offsets.meshes;
    if(n.children)n.children=n.children.map(i=>i+offsets.nodes);
  }
  house.nodes[0].name='Nha_hien_tre';
  props.nodes[0].name='Do_dac';
  house.nodes[0].children.push(offsets.nodes);
  for(const k of Object.keys(offsets))house[k].push(...props[k]);
  const size=house.buffers[0].byteLength=base.length+extra.length;
  const text=new TextEncoder().encode(JSON.stringify(house));
  const padding=new Uint8Array((4-text.length%4)%4).fill(32);
  const length=text.length+padding.length;
  return new Blob([new Uint32Array([0x46546c67,2,28+length+size,length,0x4e4f534a]),
    text,padding,new Uint32Array([size,0x004e4942]),base,extra],{type:'model/gltf-binary'});
}
