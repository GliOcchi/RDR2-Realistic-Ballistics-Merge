from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from hashlib import sha256
import xml.etree.ElementTree as ET

out = Path('outputs')
original = next(Path(r'D:\Downloads\Wabbajack Downloads\RDR2').glob('Realistic Ballistics*FULL*FIXED*.zip'))
installed = next(Path(r'E:\Modlists\RDR2\mods').glob('Realistic Ballistics*'))
old_patch = out / 'ReBAPS-FULL-Default-Compatibility-0.1.zip'
overlay = out / 'ReBAPS-FULL-MO2-Overlay-0.2.zip'
with ZipFile(original) as source, ZipFile(old_patch) as patch:
    original_manifest = next(n for n in source.namelist() if n.endswith('/RealisticBallisticsAPS/install.xml'))
    patch_manifest = next(n for n in patch.namelist() if n.endswith('/install.xml'))
    original_prefix = original_manifest.rsplit('/', 1)[0] + '/'
    patch_prefix = patch_manifest.rsplit('/', 1)[0] + '/'
    original_targets = {n.findtext('GamePath').lower(): n.findtext('FilePath') for n in ET.fromstring(source.read(original_manifest)).iter('FileReplacement')}
    patched = {}
    for node in ET.fromstring(patch.read(patch_manifest)).iter('FileReplacement'):
        target = node.findtext('GamePath').lower()
        relative = original_targets[target]
        assert original_prefix + relative in source.namelist()
        virtual_path = 'lml/RealisticBallisticsAPS/' + relative
        assert (installed / virtual_path).is_file()
        patched[virtual_path] = patch.read(patch_prefix + node.findtext('FilePath'))
    assert len(patched) == 8
    assert source.read(original_manifest) == (installed / 'lml/RealisticBallisticsAPS/install.xml').read_bytes()
with ZipFile(overlay, 'w', ZIP_DEFLATED) as archive:
    for name, data in patched.items():
        archive.writestr(name, data)
with ZipFile(overlay) as archive:
    assert archive.testzip() is None
    assert set(archive.namelist()) == set(patched)
    assert all(archive.read(name) == data for name, data in patched.items())
    print(*archive.namelist(), sep='\n')
