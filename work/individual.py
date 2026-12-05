from sources import *
from copy import deepcopy
from zipfile import ZipFile,ZIP_DEFLATED
def hash_id(s,lower=True):
 if s.lower().startswith('0x'):return s.upper().replace('0X','0x')
 v=0
 for c in (s.lower() if lower else s).encode():
  v=(v+c)&0xffffffff;v=(v+(v<<10))&0xffffffff;v^=v>>6
 v=(v+(v<<3))&0xffffffff;v^=v>>11
 return f'0x{(v+(v<<15))&0xffffffff:08X}'
def decoded_id(s):
 return s.rsplit('_',1)[-1] if s else ''
def child(n,name):
 return next(x for x in n if decoded_id(x.tag)==hash_id(name,False))
def records(root):
 return {key(n):n for n in root.findall('Infos/Item/Infos/Item') if n.get('type')=='CWeaponInfo'}
out=Path('outputs')
prefix='lml/RealisticBallisticsAPS/'
with ZipFile(out/'ReBAPS-FULL-MO2-Overlay-0.2.zip') as z:
 files={n:z.read(n) for n in z.namelist()}
component_root=X.fromstring(files[prefix+'Components/weaponcomponents.meta'])
component_ids={hash_id(key(n)) for n in component_root.find('Infos')}
for cp in (ci/'stream_weapons').glob('*weaponcomponents.meta'):
 try:
  rr=parse(cp); ids={hash_id(n.findtext('Name')) for n in rr.iter('Item') if n.findtext('Name')}; component_ids.update(ids); print(cp.name,len(ids))
 except Exception as e: print(cp.name,e)
donors={'weapon_pistol_m1899.ymt':None,'weapon_revolver_lemat.ymt':None,
        'weapon_revolver_navy.ymt':ci/'stream_weapons','weapon_rifle_elephant.ymt':rd/'data'}
for filename,donor in donors.items():
 target=parse(rb/filename)
 original=parse(rb/filename)
 if donor is None:
  binary=parse(Path('work')/(filename+'.ci.xml'))
  by_id={decoded_id(child(n,'Name').text):n for n in binary.iter() if decoded_id(n.get('type'))==hash_id('CWeaponInfo',False)}
 else:
  by_id=records(parse(donor/filename))
 edits=[]
 for name,weapon in records(target).items():
  attach=weapon.find('AttachPoints')
  if donor is None:
   source=by_id[hash_id(name)]
   new=X.Element('AttachPoints')
   for point in child(source,'AttachPoints'):
    if not child(point,'AttachBone').text:
     assert all(not child(n,'Name').text and child(n,'Default').get('value')=='False' for n in child(point,'Components'))
     continue
    bone=decoded_id(child(point,'AttachBone').text)
    p=X.SubElement(new,'Item')
    X.SubElement(p,'AttachBone').text=bone
    components=X.SubElement(p,'Components')
    for n in child(point,'Components'):
     if not child(n,'Name').text:
      assert child(n,'Default').get('value')=='False'
      continue
     c=X.SubElement(components,'Item')
     X.SubElement(c,'Name').text=decoded_id(child(n,'Name').text)
     X.SubElement(c,'Default',{'value':child(n,'Default').get('value').lower()})
  else:
   source=by_id[name]
   new=deepcopy(source.find('AttachPoints'))
   for field in ('Audio','AnimationLookupHash','IsSpecialWeapon','IsOutlawWeapon'):
    a,b=weapon.find(field),source.find(field)
    if a is not None and b is not None and sig(a)!=sig(b):
     a.attrib=b.attrib.copy()
     a.text=b.text
     edits.append((name,field))
  prior={hash_id(n.text):n.text for n in attach.iter('Name')}
  bones={hash_id(n.text):n.text for n in attach.iter('AttachBone')}
  for n in new.iter('Name'):
   n.text=prior.get(hash_id(n.text),n.text)
  for n in new.iter('AttachBone'):
   n.text=bones.get(hash_id(n.text),n.text)
  pos=list(weapon).index(attach)
  weapon.remove(attach);weapon.insert(pos,new)
  edits.append((name,'AttachPoints'))
  before=records(original)[name]
  assert all(sig(n)==sig(weapon.find(n.tag)) for n in before if (name,n.tag) not in edits)
  unknown={hash_id(n.text) for n in new.iter('Name')}-component_ids
  print(name,'attach',len(list(new.iter('Name'))),'unknown components',len(unknown),sorted(unknown))
  
 assert records(target).keys()==records(original).keys()
 for name,weapon in records(target).items():
  old_ids={hash_id(n.text) for n in records(original)[name].find('AttachPoints').iter('Name')}
  new_ids=[hash_id(n.text) for n in weapon.find('AttachPoints').iter('Name')]
  assert set(new_ids)-component_ids <= old_ids, (name,set(new_ids)-component_ids-old_ids)
  assert all(n != '0x00000000' for n in new_ids)
 X.indent(target,space='  ')
 files[prefix+filename]=X.tostring(target,encoding='utf-8',xml_declaration=True)
 print(filename,edits)
with ZipFile(out/'ReBAPS-FULL-MO2-Overlay-0.3.zip','w',ZIP_DEFLATED) as z:
 for path,data in files.items():z.writestr(path,data)
with ZipFile(out/'ReBAPS-FULL-MO2-Overlay-0.3.zip') as z:
 assert z.testzip() is None and len(z.namelist())==12
 for f in donors: X.fromstring(z.read(prefix+f))


