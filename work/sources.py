from pathlib import Path
from collections import Counter
import re,xml.etree.ElementTree as X
m=Path(r'E:\Modlists\RDR2\mods')
rb=next(m.glob('Realistic Ballistics*'))/'lml/RealisticBallisticsAPS'
oc=next(m.glob("Outlaw*s Catalogue*"))/"lml/Outlaw's Catalogue - A Mega Merge Project"
ci=m/'Catalogue Improvements/lml/Catalogue Improvements'
rd=m/'Red Dead Online Improvements/lml/Red Dead Online Improvements - CI'
def parse(p):
 return X.fromstring(re.sub(r'<(/?)(0x[\da-fA-F]+)(?=[\s/>])',r'<\1UNK_MEMBER_\2',p.read_text(encoding='utf-8-sig')))
def key(e):return (e.get('key') or next((v.text for v in e if v.tag.lower() in ('name','key','modelname','poolname','shopid') and v.text),'')).upper()
def sig(n):return n.tag.lower(),tuple(sorted(n.attrib.items())),(n.text or '').strip(),tuple(map(sig,n))
if __name__=='__main__':
 for name,a,b in [('weapons',parse(oc/'weapons.ymt'),parse(rb/'weapons.ymt')),('catalog',parse(oc/'catalog_sp.ymt'),parse(rb/'catalog_sp.ymt'))]:
  lists = [(x.tag,x,b.find(x.tag)) for x in a if len(x) and b.find(x.tag) is not None and x.tag not in ('Infos','catalog')]
  if name=='weapons':lists += [('Infos'+str(i),x[0],y[0]) for i,(x,y) in enumerate(zip(a.find('Infos'),b.find('Infos')))]
  else:lists += [('catalog/items',a.find('catalog/items'),b.find('catalog/items'))]
  for n,x,y in lists:
   u={key(e):e for e in x};v={key(e):e for e in y}
   print(name,n,len(x),len(y),'keyed',len(u),len(v),'only winner',len(u.keys()-v.keys()),'only rb',len(v.keys()-u.keys()),'diff',sum(sig(u[k])!=sig(v[k]) for k in u.keys()&v.keys()))
   if n.startswith('Infos'): print('winner extras',list(u.keys()-v.keys())[:25])
