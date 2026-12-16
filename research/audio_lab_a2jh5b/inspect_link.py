"""Run with PYTHONPATH containing the effective cfw/tools and pyelftools/capstone."""
from pathlib import Path
import hashlib,sys,subprocess
from ppf import PPF
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
from elftools.elf.elffile import ELFFile
d=Path(sys.argv[1])
image=d/'PlayPlus_FreePlay_01.ppf'
assert hashlib.sha256(image.read_bytes()).hexdigest()=='6042e06212d80a15fea20c40223542da7511d856307c3ed6e85b68cfb99c5524'
mp=(d/'link.map').read_text()
assert hashlib.sha256(mp.encode()).hexdigest()=='be38f47876698d50fe6a4bf06d80b8c0323268d10fa58a7c5ccc5921cee2fb9e'
for suffix in ['mod.bc','lfoui.bc','merged.bc','internal.bc','merged.o']:
 f=d/('rt1062_ext_'+suffix)
 rows=subprocess.check_output(['llvm-nm',str(f)],text=True).splitlines()
 print(suffix,[l for l in rows if 'lfo_out' in l])
obj=d/'rt1062_ext_merged.o'
for arg in ['-r','-s','-S']:
 rows=subprocess.check_output(['llvm-readelf','-W',arg,str(obj)],text=True).splitlines()
 print(arg,'out references',sum('lfo_out' in l for l in rows))
 assert not any('lfo_out' in l for l in rows)
assert 'lfo_out' not in mp
for line in mp.splitlines():
 if any(line.endswith(' '+s) for s in ['cfw_pages_mod','cfw_mod_save_data','peek','cfw_lfo_render','lfo_advance','cfw_mod_tick','cfw_mod_block','cfw_mod_note','cfw_lfo_eval']) or ('reloc ' in line and any(' '+s+' ' in line for s in ['lfo_advance','cfw_mod_block','cfw_mod_note','cfw_mod_tick','cfw_lfo_render'])):
  print(line)
md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
elf=ELFFile(obj.open('rb'))
n=sum(ins.mnemonic in ('tbb','tbh') for sec in elf.iter_sections() if sec.name.startswith('.text') for ins in md.disasm(sec.data(),0))
print('H2A merged object table branch scan',n)
assert n==0
p=PPF(str(image))
for a,b in [(0x60192458,0x60192460),(0x601924fc,0x60192514),(0x60194748,0x60194778),(0x60194db4,0x60194dfe),(0x601950b4,0x601950f0),(0x60195276,0x6019527a),(0x60196d44,0x60196d60),(0x6018f97a,0x6018f97e),(0x6018f9ca,0x6018f9ce)]:
 for i in md.disasm(p.read(a,b-a),a):
  print(hex(i.address),i.bytes.hex(),i.mnemonic,i.op_str)
