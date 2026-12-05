from sources import *
a,b=[parse(p/'weapons.ymt') for p in (oc,rb)]
for root in (a,b):
 n=root.find('SlotNavigateOrder')[0]
 print(len(n),[X.tostring(x,encoding='unicode').strip()[:180] for x in n if re.search('BAR|TOMMY|REMINGTON',X.tostring(x,encoding='unicode'),re.I)])
for f in (rb/'catalog_sp.ymt',oc/'catalog_sp.ymt'):
 t=parse(f);print(f.name,[key(n) for n in t.find('catalog/items') if 'SHOTGUN_AMMO' in key(n)][:10])
