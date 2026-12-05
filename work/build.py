from pathlib import Path
from copy import deepcopy
from zipfile import ZipFile, ZIP_DEFLATED
import xml.etree.ElementTree as X
from sources import rb,oc,ci,rd,parse,key,sig,re,m

out=Path('outputs')
manifest=X.Element('EasyInstall')
X.SubElement(manifest,'Name').text='ReBAPS FULL - Default Compatibility'
X.SubElement(manifest,'Version').text='0.1'
X.SubElement(manifest,'IsExtension').text='true'
resource=X.SubElement(X.SubElement(manifest,'Resources'),'Resource')
paths={n.findtext('GamePath').split('/')[-1]:n.findtext('GamePath') for n in parse(rb/'install.xml').iter('FileReplacement')}
files={}
stats={}
def add(name,root,hashed=False):
    X.indent(root,space='  ')
    data=X.tostring(root,encoding='utf-8',xml_declaration=True)
    if hashed:
        data=re.sub(rb'<(/?)UNK_MEMBER_(0x[0-9a-fA-F]+)(?=[\s/>])',rb'<\1\2',data)
        valid=re.sub(rb'<(/?)(0x[0-9a-fA-F]+)(?=[\s/>])',rb'<\1UNK_MEMBER_\2',data)
        assert sig(X.fromstring(valid))==sig(root)
    else:
        assert sig(X.fromstring(data))==sig(root)
    files[name]=data
    node=X.SubElement(resource,'FileReplacement')
    X.SubElement(node,'GamePath').text=paths[name]
    X.SubElement(node,'FilePath').text=name

def append_unique(dst, src, identify=key, predicate=lambda e:True):
    known={identify(n) for n in dst}
    count=0
    for n in src:
        k=identify(n)
        if k and k not in known and predicate(n):
            dst.append(deepcopy(n))
            known.add(k)
            count+=1
    return count

custom=re.compile(r'RIFLE_(?:BAR|REMINGTON|TOMMY)',re.I)
def relevant(n):
    return bool(custom.search(X.tostring(n,encoding='unicode')))

dst,src=map(parse,(oc/'weapons.ymt',rb/'weapons.ymt'))
weapon_fields={'DamageModes','AccuracyInfo','DamageFallOffInfo','WeaponDamageModifiers','WeaponDamageTime','WeaponForce','Speed','BatchSpread','WeaponBulletBending','WindDisturbance','WeaponRanges','BulletDirectionOffsetInDegrees','Caliber'}
ammo_fields={'ImpulseMultiplier','SkinPenetration','BleedOutTimeMultiplier','DeadeyeDrainModifier','UNK_MEMBER_0x08FAE4B6'}
for name in ('AccuracyInfos','DamageFallOffInfos','CockingInfos','DegradationInfos','FamiliarityInfos','RumbleInfos','VertDataInfos'):
    append_unique(dst.find(name),src.find(name))
for base,extra in zip(dst.find('Infos'),src.find('Infos'),strict=True):
    old={key(n):n for n in base[0]}
    for new in extra[0]:
        current=old.get(key(new))
        if current is None:
            assert key(new).startswith('WEAPON_RB_PROXY_') or relevant(new)
            base[0].append(deepcopy(new))
            continue
        fields=ammo_fields if new.get('type')=='CAmmoInfo' else weapon_fields
        for field in new:
            if field.tag not in fields:continue
            previous=current.find(field.tag)
            if previous is None:
                current.append(deepcopy(field))
            else:
                pos=list(current).index(previous)
                current.remove(previous)
                current.insert(pos,deepcopy(field))
slots=lambda r:r.find('SlotNavigateOrder')[0]
assert append_unique(slots(dst),slots(src),lambda e:(e.findtext('Entry') or '').upper(),relevant)==3
slots(dst)[:] = sorted(slots(dst), key=lambda n:int(n.find('OrderNumber').get('value')))
names=[key(n) for n in dst.findall('Infos/Item/Infos/Item')]
assert len(names)==len(set(names))==260
add('weapons.ymt',dst,hashed=True)

dst,src=map(parse,(oc/'catalog_sp.ymt',rb/'catalog_sp.ymt'))
def lower_tree(n):
    n=deepcopy(n)
    for v in n.iter():
        if v.tag.lower()=='item':v.tag='Item'
    return n
def graft(dst,src):
    count=0
    for child in src:
        if not relevant(child):continue
        ident=key(child) or (child.findtext('type') or child.findtext('item') or '').upper()
        candidates=[n for n in dst if n.tag.lower()==child.tag.lower()]
        if ident:
            candidates=[n for n in candidates if (key(n) or (n.findtext('type') or n.findtext('item') or '').upper())==ident]
        if len(candidates)==1:
            count+=graft(candidates[0],child)
        elif not candidates and (ident or child.tag.lower()!='item'):
            dst.append(lower_tree(child))
            count+=1
    return count
base_items=dst.find('catalog/items')
entries=[lower_tree(n) for n in src.find('catalog/items') if custom.search(key(n))]
assert append_unique(base_items,entries)==19
for col in ('cataloglayout','shopsinventories','UNK_MEMBER_0xA14EADD4'):
    stats[col]=graft(dst.find(col),src.find(col))
assert all(stats.values())
add('catalog_sp.ymt',dst,hashed=True)

for name,base,extra,sections in (
    ('weaponcomponents.meta',rd/'weaponcomponents.meta',rb/'Components/weaponcomponents.meta',('Data','Infos','Engravings')),
    ('weaponarchetypes.meta',ci/'stream_weapons/weaponarchetypes.meta',rb/'Models/weaponarchetypes.meta',('InitDatas',)),
    ('pickups.meta',ci/'pickups.meta',rb/'Loot/pickups.meta',('pickupData','actionData','rewardData')),
):
    dst,src=map(parse,(base,extra))
    count=0
    for section in sections:
        donor=src.find(section)
        target=dst.find(section)
        if target is None:
            if donor is not None and len(donor):
                dst.append(deepcopy(donor))
                count+=len(donor)
        else:
            count+=append_unique(target,donor)
    stats[name]=count
    add(name,dst)

for name in ('quickselectitems.ymt','quickselectslots.ymt'):
    dst,src=map(parse,(ci/name,rb/'WWheel'/name))
    if name=='quickselectslots.ymt':
        for base,extra in zip(dst.find('Slots'),src.find('Slots'),strict=True):
            append_unique(base[0],extra[0],lambda n:n.findtext('Id'),relevant)
        slots_found=[n.text for n in dst.iter('Id') if n.text and custom.search(n.text)]
        assert len(slots_found)==6
    else:
        for base,extra in zip(dst.find('ItemGroups'),src.find('ItemGroups'),strict=True):
            append_unique(base[0],extra[0])
        base=dst.find('SubSlotInfoGroup')
        seen={sig(n) for n in base}
        for n in src.find('SubSlotInfoGroup'):
            if sig(n) not in seen:
                base.append(deepcopy(n))
                seen.add(sig(n))
    add(name,dst)

name='gameconfig.xml'
source=next(next(m.glob('Syyyke*')).rglob(name))
for a,b in zip(parse(source).find('ConfigArray'),parse(rb/name).find('ConfigArray'),strict=True):
    p,q=a.find('Config/PoolSizes'),b.find('Config/PoolSizes')
    assert (p is None and q is None) or sig(p)==sig(q)
files[name]=source.read_bytes()
node=X.SubElement(resource,'FileReplacement')
X.SubElement(node,'GamePath').text=paths[name]
X.SubElement(node,'FilePath').text=name
X.indent(manifest,space='  ')
files['install.xml']=X.tostring(manifest,encoding='utf-8',xml_declaration=True)
assert len({n.findtext('GamePath') for n in resource})==len(files)-1==8
print(len(names),stats)
zip_path=out/'ReBAPS-FULL-Default-Compatibility-0.1.zip'
prefix='lml/ReBAPS FULL - Default Compatibility/'
with ZipFile(zip_path,'w',ZIP_DEFLATED) as archive:
    for name,data in files.items():
        archive.writestr(prefix+name,data)
with ZipFile(zip_path) as archive:
    assert archive.testzip() is None
    assert all(archive.read(prefix+name)==data for name,data in files.items())

