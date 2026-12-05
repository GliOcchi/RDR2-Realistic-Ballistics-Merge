from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET
from sources import rb
folder='lml/RealisticBallisticsAPS/'
manifest=ET.parse(rb/'install.xml')
allowed={folder+n.findtext('FilePath') for n in manifest.iter('FileReplacement')}
with ZipFile('outputs/ReBAPS-FULL-MO2-Overlay-0.2.zip') as old, ZipFile('outputs/ReBAPS-FULL-MO2-Overlay-0.3.zip') as new:
 assert new.testzip() is None
 paths=set(new.namelist())
 assert len(paths)==12 and paths <= allowed
 assert all(new.read(n)==old.read(n) for n in old.namelist())
 for n in paths-set(old.namelist()):
  assert ET.fromstring(new.read(n)).tag=='CWeaponInfoBlob'
 print('12 original manifest paths verified, 8 byte-identical and 4 weapon merges.')
