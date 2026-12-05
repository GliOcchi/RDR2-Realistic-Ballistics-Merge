from sources import *
for p in (rb/'weapon_rifle_elephant.ymt',rd/'data/weapon_rifle_elephant.ymt'):
 a=parse(p)
 w=a.findall('Infos/Item/Infos/Item')[-1]
 print(p,[n.text for n in w.find('AttachPoints').iter('Name')])
for f in ('weapon_pistol_m1899.ymt','weapon_revolver_lemat.ymt'):
 a=parse(rb/f)
 w=a.findall('Infos/Item/Infos/Item')[-1]
 print(f,[(p.findtext('AttachBone'),len(p.find('Components'))) for p in w.find('AttachPoints')])
