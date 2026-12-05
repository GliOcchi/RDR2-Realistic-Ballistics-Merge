from sources import *
from collections import Counter
for f,p in [('weapon_revolver_navy.ymt',ci/'stream_weapons'),('weapon_rifle_elephant.ymt',rd/'data'),('weapon_pistol_m1899.ymt',ci/'stream_weapons'),('weapon_revolver_lemat.ymt',ci/'stream_weapons')]:
 a=parse(rb/f); print(f,[(n.tag,len(n)) for n in a],[(key(n),n.get('type')) for n in a.findall('Infos/Item/Infos/Item')])
 try:b=parse(p/f)
 except (X.ParseError,UnicodeError):continue
 print('other',[(n.tag,len(n)) for n in b],[(key(n),n.get('type')) for n in b.findall('Infos/Item/Infos/Item')])
 for x,y in zip(a.findall('Infos/Item/Infos/Item'),b.findall('Infos/Item/Infos/Item')):
  print('diff',[(n.tag,(n.text or '').strip()[:30]) for n in y if x.find(n.tag) is None or sig(n)!=sig(x.find(n.tag))])
