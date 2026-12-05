from sources import *
def h(s):
 v=0
 for c in s.encode():
  v=(v+c)&0xffffffff; v=(v+(v<<10))&0xffffffff; v^=v>>6
 v=(v+(v<<3))&0xffffffff;v^=v>>11
 return (v+(v<<15))&0xffffffff
for s in ('CWeaponInfoBlob','CWeaponInfo','Infos','Name','Audio','AttachPoints','AnimationLookupHash','WEAPON_PISTOL_M1899','WEAPON_REVOLVER_LEMAT'): print(s,hex(h(s)))
for f in ('weapon_pistol_m1899.ymt','weapon_revolver_lemat.ymt'):
 r=parse(Path('work')/(f+'.ci.xml'))
 for n in r.iter():
  if n.get('type','').endswith(f'0x{h("CWeaponInfo"):08X}'):
   print(f,len(n),[(x.tag,x.text,x.attrib,len(x)) for x in n if any(x.tag.endswith(f'0x{h(k):08X}') for k in ('Name','Audio','AttachPoints','AnimationLookupHash'))])

