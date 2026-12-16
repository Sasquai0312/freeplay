import sys,os,hashlib
from pathlib import Path
import stage,unicorn,unicorn.arm_const as A
work=Path(os.environ['VPLAY_DIR'])
files={'/Samples/'+p.name:p.read_bytes() for p in sorted((work.parent/'vplay/mod/wavs').glob('*.wav'),key=lambda p: ('break120.wav','break_st.wav','longpad.wav').index(p.name))}
events=[]
def setup(vp):
 def hook(mu,pc,size,data):
  args=[mu.reg_read(r) for r in (A.UC_ARM_REG_R0,A.UC_ARM_REG_R6,A.UC_ARM_REG_R10)]
  events.append((pc,*args))
  print(vp.ms,hex(pc),bytes(mu.mem_read(pc,size)).hex(),*[hex(x) for x in args])
 for pc in (0x601950b8,0x601950bc,0x601950e2):
  vp.mu.hook_add(unicorn.UC_HOOK_CODE,hook,begin=pc,end=pc)
vp,reason=stage.stage(sys.argv[1],None,str(work/'control.snap'),insns=23000*100000,seconds=3600,quiet=True,sd_files=files,setup=setup)
slot=vp.r32(0x200027fc)+0xac
m=vp.r32(slot)
print('slot',hex(slot),'mod',hex(m),'magic',hex(vp.r32(m)))
assert not reason and len(events)==3 and events[0][1]==920 and events[1][1]==events[2][3]==m and events[2][2]==slot
for p in [work/'control.snap',work/'sd.img']:
 print(p.name,hashlib.sha256(p.read_bytes()).hexdigest())
