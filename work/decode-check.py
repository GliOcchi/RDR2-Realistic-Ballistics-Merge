from sources import *
for f in ('weapon_pistol_m1899.ymt','weapon_revolver_lemat.ymt'):
 a=parse(rb/f);b=parse(Path('work')/(f+'.ci.xml'))
 print(f,b.tag,[(n.tag,len(n)) for n in b][:30])
 for n in b.findall('.//Infos/Item/Infos/Item'):
  print(n.get('type'),key(n),[(v.tag,(v.text or '').strip()[:30]) for v in n][:14])
