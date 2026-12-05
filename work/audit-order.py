from pathlib import Path
import xml.etree.ElementTree as X
from collections import defaultdict
m=Path(r'E:\Modlists\RDR2')
lm=m/'overwrite/lml/mods.xml'
r=X.parse(lm).getroot()
order=[n.text for n in r.find('LoadOrder')]
active=[s[1:] for s in (m/'profiles/Default/modlist.txt').read_text(encoding='utf-8-sig').splitlines() if s.startswith('+')]
files={}
for mod in reversed(active):
 for p in (m/'mods'/mod/'lml').rglob('install.xml'):
  files[p.relative_to(m/'mods'/mod/'lml').as_posix().casefold()]=(mod,p)
targets=defaultdict(list)
for _,(mod,p) in files.items():
 try: x=X.parse(p).getroot()
 except X.ParseError:continue
 folder=p.parent.relative_to(m/'mods'/mod/'lml').as_posix()
 for n in x.iter('FileReplacement'):
  t=n.findtext('GamePath','').casefold()
  if t:targets[t].append(folder)
for t,folders in targets.items():
 if len(set(folders))>1 and any(f in ('RealisticBallisticsAPS','Plantas e Fauna Sem Estacoes',"Outlaw's Catalogue - A Mega Merge Project") for f in folders):
  print(t, ' | '.join(sorted(set(folders),key=lambda n:order.index(n) if n in order else -1)))
print('missing from order:',[p.parent.relative_to(m/'mods'/mod/'lml').as_posix() for mod,p in files.values() if p.parent.relative_to(m/'mods'/mod/'lml').as_posix() not in order][:65])
