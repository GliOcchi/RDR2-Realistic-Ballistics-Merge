from pathlib import Path
import re
import os
import subprocess
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED
from datetime import datetime

mo = Path(r'E:\Modlists\RDR2')
order = mo/'overwrite/lml/mods.xml'
profile = mo/'profiles/Default/modlist.txt'
overlay = mo/'mods/ReBAPS'
full = next((mo/'mods').glob('Realistic Ballistics - *'))
base = 'lml/RealisticBallisticsAPS/'
data = order.read_bytes()
txt = data.decode('utf-8-sig')
nl = '\r\n' if '\r\n' in txt else '\n'
original = ET.fromstring(txt)
profile_data = profile.read_bytes()
active = [line[1:] for line in profile_data.decode('utf-8-sig').splitlines() if line.startswith('+')]
assert active.index('ReBAPS') < active.index(full.name)
assert active.index('RDR2 Care Overhaul - Catalog Improvement Compatibility') < active.index("Outlaw's Catalogue - A Merge Project")
assert active.index("Raging Guinea Pig's Ultimate Logical Plant Yields") < active.index('Catalogue Improvements')
with ZipFile('outputs/ReBAPS-FULL-MO2-Overlay-0.2.zip') as patch:
    assert len(patch.namelist()) == 8
    for path in patch.namelist():
        assert path.startswith(base)
        assert (overlay/path).read_bytes() == patch.read(path)
        assert (full/path).is_file()
rebaps = ET.parse(full/base/'install.xml').getroot()
tommy_path = mo/'mods/Tommy Gun Audio Overhaul - LeBakou/lml/TGAO'
tommy = ET.parse(tommy_path/'install.xml').getroot()
assert (tommy_path/tommy.findtext('.//FilePath')).is_file()
plant = 'Plantas e Fauna Sem Estacoes'
assert original.find(f"./Mods/Mod[@folder='{plant}']/Overwrite").text == 'true'
for folder in ('SeasonManager', 'Seasons'):
    pattern = r'(<Mod folder="' + folder + r'">\s*<Name>[^<]+</Name>\s*<Enabled>)true(</Enabled>)'
    txt, count = re.subn(pattern, r'\g<1>false\2', txt)
    assert count == 1
new_entries = [('RealisticBallisticsAPS',rebaps.findtext('Name')),('TGAO',tommy.findtext('Name'))]
assert all(original.find(f"./Mods/Mod[@folder='{folder}']") is None for folder,_ in new_entries)
mods_end = '  </Mods>'
load_end = '  </LoadOrder>'
defs = []
for folder,name in new_entries:
    defs.extend([f'    <Mod folder="{folder}">', f'      <Name>{name}</Name>', '      <Enabled>true</Enabled>', '      <Overwrite>true</Overwrite>', '      <DisabledGroups />', '    </Mod>'])
txt = txt.replace(mods_end, nl.join(defs+[mods_end]),1)
txt = txt.replace(load_end,nl.join([f'    <Mod>{folder}</Mod>' for folder,_ in new_entries]+[load_end]),1)
after = ET.fromstring(txt)
old_order = [n.text for n in original.find('LoadOrder')]
new_order = [n.text for n in after.find('LoadOrder')]
assert new_order == old_order + [folder for folder,_ in new_entries] and len(new_order) == len(set(new_order))
for elem in original.find('Mods'):
    folder = elem.get('folder')
    diff = {n.tag for n in elem if n.text != after.find(f'./Mods/Mod[@folder="{folder}"]/{n.tag}').text}
    assert diff == ({'Enabled'} if folder in ('SeasonManager','Seasons') else set())
backup=Path('outputs')/f'LML-Default-backup-{datetime.now():%Y%m%d-%H%M%S}.zip'
with ZipFile(backup,'x',ZIP_DEFLATED) as z:
    z.writestr('overwrite/lml/mods.xml',data)
    z.writestr('profiles/Default/modlist.txt',profile_data)
with ZipFile(backup) as z:
    assert z.testzip() is None and z.read('overwrite/lml/mods.xml')==data
assert order.read_bytes()==data and profile.read_bytes()==profile_data
expected = txt.encode('utf-8-sig' if data.startswith(b'\xef\xbb\xbf') else 'utf-8')
pending = order.with_name('mods.xml.codex-pending')
with pending.open('xb') as handle:
    handle.write(expected)
os.replace(pending,order)
assert order.read_bytes()==expected and profile.read_bytes()==profile_data
print(backup.resolve())
print(new_order[-5:])
