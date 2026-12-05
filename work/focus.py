from sources import *
exec(Path('work/hashcheck.py').read_text().split('for s in')[0])
for f in ('weapon_pistol_m1899.ymt','weapon_revolver_lemat.ymt'):
 a=parse(rb/f).find('Infos/Item/Infos/Item')
 b=next(n for n in parse(Path('work')/(f+'.ci.xml')).iter() if n.get('type','').endswith('0x04EB080E'))
 for k in ('Audio','AnimationLookupHash','AttachPoints','IsSpecialWeapon','IsOutlawWeapon','WeaponFlags','Model'):
  x=a.find(k);y=next((n for n in b if n.tag.endswith(f'0x{h(k):08X}')),None)
  print(f,k, X.tostring(x,encoding='unicode')[:250] if x is not None else '-', X.tostring(y,encoding='unicode')[:480] if y is not None else '-')
