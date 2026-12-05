from sources import *
from collections import Counter
for p in Path('work').glob('*.ci.xml'):
 b=next(n for n in parse(p).iter() if n.get('type','').endswith('0x04EB080E'))
 a=next(n for n in b if n.tag.endswith('0xC0251E62'))
 for n in a:
  print(p.name,n[0].text,len(n[1]),Counter(c[0].text for c in n[1]).get(None,0),[c[1].get('value') for c in n[1] if not c[0].text])
