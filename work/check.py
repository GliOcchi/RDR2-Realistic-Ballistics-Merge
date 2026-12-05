from pathlib import Path
from collections import Counter
from zipfile import ZipFile
import re,xml.etree.ElementTree as X
from sources import rb,oc,parse,key,sig
with ZipFile(next(Path('outputs').glob('*.zip'))) as z:
 def root(f):
  s=z.read(next(n for n in z.namelist() if n.endswith('/'+f)))
  return X.fromstring(re.sub(rb'<(/?)(0x[\da-fA-F]+)(?=[\s/>])',rb'<\1UNK_MEMBER_\2',s))
 w=root('weapons.ymt')
 r=parse(rb/'weapons.ymt')
 slots=lambda x:[n.findtext('Entry') for n in x.find('SlotNavigateOrder')[0]]
 assert {s.upper() for s in slots(w) if s and re.fullmatch('SLOT_RIFLE_(BAR|TOMMY|REMINGTON)',s,re.I)} == {'SLOT_RIFLE_BAR','SLOT_RIFLE_TOMMY','SLOT_RIFLE_REMINGTON'}
 for section,field in [('AccuracyInfos','AccuracyInfo'),('CockingInfos','CockingInfo'),('DegradationInfos','DegradationInfo'),('FamiliarityInfos','FamiliarityInfo'),('RumbleInfos','RumbleInfo')]:
  def missing(x):
   keys={key(n) for n in x.find(section)}
   return {n.text.upper() for n in x.iter(field) if n.text and n.text.upper() not in keys}
  assert not (missing(w)-missing(r)-missing(parse(oc/'weapons.ymt')))
 c=root('catalog_sp.ymt')
 pat=re.compile(r'RIFLE_(?:BAR|REMINGTON|TOMMY)',re.I)
 for name in ('cataloglayout','shopsinventories','UNK_MEMBER_0xA14EADD4','catalog/items'):
  def refs(node):return Counter((n.text or '').strip().upper() for n in node.iter() if pat.search((n.text or '').strip()))
  a,b=refs(c.find(name)),refs(parse(rb/'catalog_sp.ymt').find(name))
  assert a == b, name

