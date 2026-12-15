from pathlib import Path
import json
import numpy as np
from xml.etree import ElementTree as ET

base = Path(__file__).resolve().parent
src = base / 'Dakar2024' / 'PackageSources'
lib = src / 'dakar-lib'
if not __debug__:
    raise RuntimeError('Run without -O to enable validation checks.')
from collections import Counter
import math

terminal='{cfc4ba8c-f922-4c97-8c5d-18d7abd3b0ee}'
departures='{5c58fe46-6b3b-4090-ba55-b649e51492a2}'
seated=('{6e1caab5-aebc-43b8-9a17-9511d950c319}','{7f27646d-6417-43df-81c7-dbe593e5dab3}')
screen=(43.835,132.435)

def mesh(name,lod=0):
 f=lib/name/(name+'_LOD%d.gltf'%lod)
 d=json.loads(f.read_text());b=f.with_suffix('.bin').read_bytes()
 def load(i):
  a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
  return np.frombuffer(b,{5126:'f',5123:'H',5125:'I'}[a['componentType']],offset=v.get('byteOffset',0),count=a['count']*(3 if a['type']=='VEC3' else 1))
 tri=[]
 for p in d['meshes'][0]['primitives']:
  pts=load(p['attributes']['POSITION']).reshape(-1,3)
  tri.append(pts[load(p['indices']).reshape(-1,3)][:,:,[0,2,1]]+[0,0,65.9])
 return np.vstack(tri)
def measure(tri):
 a,b,c=tri.transpose(1,0,2)
 u=b-a;v=c-a
 det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
 ok=abs(det)>1e-6
 a,u,v,det=a[ok],u[ok],v[ok],det[ok]
 lo,hi=tri[ok].min(1),tri[ok].max(1)
 def elev(x,d):
  k=(lo[:,0]<=x)&(hi[:,0]>=x)&(lo[:,1]<=d)&(hi[:,1]>=d)
  p=x-a[k,0];q=d-a[k,1]
  f=(p*v[k,1]-q*v[k,0])/det[k];g=(q*u[k,0]-p*u[k,1])/det[k]
  z=a[k,2]+f*u[k,2]+g*v[k,2]
  return z[(f>=-1e-5)&(g>=-1e-5)&(f+g<=1.00001)]
 return elev


def geom(model,node,i=0):
 fn=lib/model/(model+'_LOD'+str(i)+'.gltf')
 j=json.loads(fn.read_text());blob=fn.with_suffix('.bin').read_bytes()
 def arr(n):
  a=j['accessors'][n];v=j['bufferViews'][a['bufferView']]
  return np.frombuffer(blob,{5123:'H',5125:'I',5126:'f'}[a['componentType']],count=a['count']*(3 if a['type']=='VEC3' else 1),offset=v['byteOffset']).reshape(-1,3)
 for me in j['meshes']:
  if me['name']!=node:continue
  for part in me['primitives']:
   yield j['materials'][part['material']]['name'],arr(part['attributes']['POSITION'])[arr(part['indices'])]
rows=json.loads((base/'visitors.json').read_text())

guests={ET.parse(f).getroot().get('guid'):f.stem for f in (src/'visitors').glob('*/*.xml')}
assert len(guests)==9 and len(rows)==142
assert min(math.hypot(a['x']-b['x'], a['d']-b['d']) for i,a in enumerate(rows) for b in rows[:i])>.75
scene=ET.parse(src/'scene'/'ouakam.xml')
objs=[o for o in scene.findall('SceneryObject') if o.find('SimPropContainer') is not None or
      any(l.get('name') in guests for l in o.findall('LibraryObject'))]
assert len(objs)==len(rows)==len({o.get('instanceId') for o in objs})
assert sum(v['ref'] in guests for v in rows)==109
counts=Counter(v['label'] for v in rows)
assert counts['Supporters']==38 and counts['Sommet groupe']==12
assert counts['Sommet banc']==11 and counts['Baobabs banc']==14
for o,v in zip(objs,rows):
 native=o.find('SimPropContainer')
 ref=native.get('guid') if native is not None else o.find('LibraryObject').get('name')
 assert ref==v['ref'] and abs(float(o.get('alt'))-v['z'])<.00051
 if ref in guests:
  assert o.find('NoCrash') is not None
  assert guests[ref].startswith('DkrGuestSit')==v['label'].endswith('banc')
 assert o.get('snapToGround')=='FALSE' and o.get('altitudeIsAgl')=='FALSE'
 assert abs(float(o.get('heading'))-v['heading'])<.00001
 angle=math.radians(344.205272)
 lat=14.722143769+(v['d']*math.cos(angle)+v['x']*math.sin(angle))/110646
 lon=-17.494955308+(v['d']*math.sin(angle)-v['x']*math.cos(angle))/107690
 assert abs(lat-float(o.get('lat')))<1e-8 and abs(lon-float(o.get('lon')))<1e-8
 label=v['label']; x=v['x'];d=v['d']
 if label=='Supporters':
  assert ref in guests and min(math.hypot(x-X,d-143.92) for X in [32,42])>.8
  az=(344.205272+180+math.degrees(math.atan2(screen[0]-x,d-screen[1])))%360
  assert abs(v['heading']-az)<.002
 elif ref in guests:continue
 elif label.endswith('banc'):assert v['ref'] in seated
 elif label.startswith('Gradins'):assert v['ref']==terminal
 else:assert label=='Sommet groupe' and v['ref']==departures
for l in range(2):
 for nm,label in [('Baobabs','Baobabs banc'),('Summit','Sommet banc')]:
  if nm=='Summit':f=measure(np.vstack([q[:,:,[0,2,1]] for k,q in geom('Summit','Belvedere',l)])+[0,0,71.75])
  else:f=measure(mesh(nm,l))
  for v in rows:
   if v['label']!=label:continue
   heights=f(v['x'],v['d'])
   assert len(heights) and min(abs(heights-(v['z']+.46)))<.011,(v,heights)
 f=measure(mesh('Summit',l))
 for v in rows:
  if v['label']=='Sommet groupe':
   heights=f(v['x'],v['d'])+5.85
   assert len(heights) and abs(max(heights)-v['z'])<.05,(v,heights)
print('25 seat surfaces and 12 standing placements on summit/plaza checked')
for l in range(4):
 j=json.loads((lib/'Avenue'/f'Avenue_LOD{l}.gltf').read_text())
 ls=[n for n in j['nodes'] if 'ASOBO_street_light' in n.get('extensions',{}) and abs(abs(n['translation'][0])-6.55)<.001]
 assert len(ls)==20 and all(n['extensions']['ASOBO_street_light']['day_night_cycle'] for n in ls)
 if l<3:
  lens=np.vstack([q for k,q in geom('Avenue','Escalier',l) if k=='Opal']).reshape(-1,3)
  for lamp in ls:assert np.linalg.norm(lens-lamp['translation'],axis=1).min()<.26
 for s in [-1,1]:assert sum(n['translation'][0]*s>0 for n in ls)==10
 for nm in ('Avenue','Parvis'):
  f=measure(mesh(nm,l));e=[]
  for v in rows:
   if not v['label'].startswith('Gradins' if nm=='Avenue' else 'Supporters'):continue
   x,d,z=[v[k] for k in ('x','d','z')]
   e.append(np.min(abs(f(x,d)-z)))
  print('Max anchor height error (m)',nm,l,max(e))
  assert max(e)<.015
