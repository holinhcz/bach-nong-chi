import json,pathlib,struct,sys
directory=pathlib.Path(sys.argv[1]);catalog=json.loads(pathlib.Path(sys.argv[2]).read_text())
result={}
for id,*_ in catalog:
 b=(directory/f'{id}.glb').read_bytes()
 magic,v,n,j,ty=struct.unpack_from('<4sIIII',b)
 assert magic==b'glTF' and v==2 and n==len(b),id
 h=json.loads(b[20:20+j]);prims=[p for m in h['meshes'] for p in m['primitives']]
 assert prims and all('COLOR_0' in p['attributes'] for p in prims),id
 bounds=[h['accessors'][p['attributes']['POSITION']] for p in prims]
 z=[round(min(a['min'][i] for a in bounds),5) for i in range(3)]
 hi=[round(max(a['max'][i] for a in bounds),5) for i in range(3)]
 result[id]=dict(tri=sum(h['accessors'][p['indices']]['count']//3 for p in prims),min=z,max=hi)
 assert (directory/f'{id}.blend').stat().st_size>20000
if len(sys.argv)>3:
 expected=json.loads(pathlib.Path(sys.argv[3]).read_text())
 for id,r in result.items():
  assert r['tri']==expected[id]['tri'],(id,r,expected[id])
  for k in ['min','max']:assert max(abs(a-b) for a,b in zip(r[k],expected[id][k]))<.0001,(id,k)
print(json.dumps(result,indent=2))
