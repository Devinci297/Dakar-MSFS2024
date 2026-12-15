from pathlib import Path
import json
import numpy as np
from xml.etree import ElementTree as ET

base = Path(__file__).resolve().parent
src = base / 'Dakar2024' / 'PackageSources'
lib = src / 'dakar-lib'
if not __debug__:
    raise RuntimeError('Run without -O to enable validation checks.')
from PIL import Image

out={};textures=set();models={};lights=set()
for xml in sorted([*lib.glob('*/*.xml'), *(src/'visitors').glob('*/*.xml')]):
 m=ET.parse(xml).getroot();stats=[];previous=1000;units=None;models[m.get('guid')]=xml.stem
 for lod in m.find('LODS'):
  q=float(lod.get('minSize'));assert q<previous;previous=q
  fp=xml.parent/lod.get('ModelFile');j=json.loads(fp.read_text())
  assert fp.with_suffix('.bin').stat().st_size==j['buffers'][0]['byteLength']
  blob=fp.with_suffix('.bin').read_bytes()
  def read(i):
   a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
   return np.frombuffer(blob,dtype={5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']],count=v['byteLength']//{5126:4,5123:2,5125:4,5121:1}[a['componentType']],offset=v['byteOffset']).reshape(a['count'],-1)
  for t in j.get('images',[]):
   im=(fp.parent/t['uri']).resolve();assert im.exists()
   with Image.open(im) as img:assert all(not x&(x-1) for x in img.size)
   textures.add(im.name)
  nv=nt=0
  for mesh in j['meshes']:
   for prim in mesh['primitives']:
    a=prim['attributes'];f=read(prim['indices']).reshape(-1,3);p=read(a['POSITION']);nv+=len(p);nt+=len(f)
    assert f.min()>=0 and f.max()<len(p)
    for attr,ix in a.items():
     v=read(ix);assert len(v)==len(p) and np.isfinite(v).all(),(fp,attr,v.shape,p.shape,np.isfinite(v).all())
     if attr in ['NORMAL','TANGENT']:assert abs(np.linalg.norm(v[:,:3],axis=1)-1).max()<.001
  ls=[n for n in j['nodes'] if 'ASOBO_street_light' in n.get('extensions',{})]
  if units is None:units=ls
  assert units==ls,xml.stem
  for n in ls:
   assert n['extensions']['ASOBO_street_light']['day_night_cycle'];lights.add(n['name'])
  if xml.stem.startswith('DkrGuest'):
   assert len(j['skins'])==1 and len(j['animations'])==1
   anim=j['animations'][0]
   assert anim['name']==m.find('Animation').get('name')==xml.stem
   assert len(anim['channels'])==159
   assert any(np.ptp(read(s['output']),axis=0).max()>.001 for s in anim['samplers'])
  if xml.stem in ('DkrVoirie','DkrViaduc'):
   assert len(ls)==(77 if xml.stem=='DkrVoirie' else 0)
   roads={a['name'] for a in j['materials'] if 'Road' in a.get('extensions',{}).get('ASOBO_tags',{}).get('tags',[])}
   assert roads==({'Bitume'} if xml.stem=='DkrViaduc' else {'Bitume','Stationnement'})
  if xml.stem=='Drapeaux' and not stats:
   anim=j['animations'][0];assert len(anim['channels'])==54
   for sm in anim['samplers']:
    t=read(sm['input']);q0=read(sm['output'])
    assert np.allclose(q0[0],q0[-1]) and t[0,0]==0 and t[-1,0]==6 and np.ptp(q0[:,1])>.05
  if xml.stem=='CapVert':
   prim=j['meshes'][0]['primitives'][0]
   p=read(prim['attributes']['POSITION']);f=read(prim['indices']).reshape(-1,3)
   m=j['materials'][prim['material']]
   assert ('Canopy' in [a['name'] for a in j['materials']])==(len(stats)<5)
   assert m.get('alphaMode','OPAQUE')=='OPAQUE'
   assert m['extensions']['ASOBO_material_shadow_options']['noCastShadow']
   assert np.max(p[:,1])<.04
   assert m['extensions']['ASOBO_tags']['tags']==['Collision','Ground']
   assert np.allclose(p[:,1].max(),0,atol=.04) and p[:,1].min()<-75
   assert np.min(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])[:,1])>0
  if xml.stem=='Phare':
   a=j['animations'][0]
   assert a['name']=='MamellesFlW5s' and a['channels'][0]['target']['path']=='rotation'
   sm=a['samplers'][0];times=read(sm['input']).ravel();quats=read(sm['output'])
   assert times[0]==0 and times[-1]==5 and np.all(np.diff(times)>0)
   assert np.allclose(quats[:,1],np.sin(times*np.pi/5),atol=1e-6) and np.allclose(quats[:,3],np.cos(times*np.pi/5),atol=1e-6)
   ray,halo=[n['extensions']['ASOBO_street_light'] for n in ls[:2]]
   assert ray['rotation_speed']==halo['rotation_speed']==12 and halo['flare_only'] and ray['flare_enabled']
   assert ray['intensity']==1450000 and halo['cone_angle']>ray['cone_angle']
   assert ls[0]['translation']==ls[1]['translation'] and ls[0]['rotation']==ls[1]['rotation']
  if xml.stem in ('Avenue','Baobabs','Parvis','Phare','Summit','Meva') and len(stats)<2:
   decal=next(n for n in j['nodes'] if n['name'].startswith('Lettrage_'))
   face=j['meshes'][decal['mesh']]['primitives'][0]
   assert len(read(face['indices']))==6*dict(Avenue=1,Baobabs=18,Parvis=2,Phare=1,Summit=1,Meva=1)[xml.stem]
   assert 'TEXCOORD_0' in face['attributes']
  if stats:assert nt<stats[-1]['triangles']
  stats.append(dict(minSize=q,vertices=nv,triangles=nt,lights=len(ls)))
 assert q==0;out[xml.stem]=stats
scene=ET.parse(src/'scene'/'ouakam.xml').getroot()
assert set(x.get('name') for x in scene.iter('LibraryObject'))==set(models)
assert len(lights)==172 and len(textures)==94 and len(models)==23,(len(lights),len(textures))
print('Source validation passed',len(models),sum(len(x) for x in out.values()),len(lights),len(textures))

sheets = list((src/'SimObjects/Landmarks/Devinci_Dakar_Cup/texture').glob('*.png'))
assert len(sheets) == 95, 'Expected 95 match textures'
for sheet in sheets:
    with Image.open(sheet) as image:
        image.verify()
print('Verified', len(sheets), 'match texture sheets.')
