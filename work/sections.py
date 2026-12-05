from sources import *
import struct
for f in ('weapon_pistol_m1899.ymt','weapon_revolver_lemat.ymt'):
 d=(ci/'stream_weapons'/f).read_bytes()
 print(f,len(d),d[:100].hex(' '),[(k,d.find(k)) for k in [b'PSIN',b'PSO\x00',b'PMAP',b'PSCH',b'CHKS',b'STRF']])
