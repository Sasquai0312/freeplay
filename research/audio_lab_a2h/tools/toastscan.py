"""Direct-call closure of stock fw_toast_show (0x600d99c0): does it reach an allocator over direct edges,
and which indirect calls remain. Recursive descent per function over conditional/unconditional branches.

P1A-R resolves the 12 redraw blx sites in research/audio_lab_p1ar/tools/toast_redraw_resolve.py
(see research/audio_lab_p1ar/TOAST_REDRAW_CALL_GRAPH.md)."""
import sys,struct
sys.path[:0]=['/agent/repos/freeplay/research/audio_lab_a2g/tools']
from slot_writers import load, BASE
from capstone import *
from capstone.arm import *
img=load('PlayPlus_v1.3.0.ppf', sys.argv[2] if len(sys.argv) > 2 else '/tmp/freeplay-g6d')
md=Cs(CS_ARCH_ARM, CS_MODE_THUMB|CS_MODE_MCLASS); md.detail=True
ALLOC={0x600aab64:'operator new thunk',0x600ad664:'operator new',0x60150bf4:'_malloc_r',0x60150be4:'malloc?'}
def insn(a):
    if not (BASE<=a<BASE+len(img)): return None
    return next(md.disasm(img[a-BASE:a-BASE+4],a,1),None)
def func(entry):
    seen,work,calls,ind=set(),[entry],set(),[]
    while work:
        a=work.pop()
        while a not in seen:
            i=insn(a)
            if i is None: break
            seen.add(a); m=i.mnemonic; nx=a+i.size
            if m in('bl','blx') and i.operands[0].type==ARM_OP_IMM: calls.add(i.operands[0].imm); a=nx; continue
            if m.startswith('blx') : ind.append((hex(a),m+' '+i.op_str)); a=nx; continue
            if m in('b','b.w') or (m.startswith('b') and i.operands and i.operands[0].type==ARM_OP_IMM and m[1:3] in('eq','ne','cs','cc','hs','lo','mi','pl','vs','vc','hi','ls','ge','lt','gt','le')) or m in('cbz','cbnz'):
                t=i.operands[-1].imm
                if m in('b','b.w'):
                    if t<entry-0x40 or t>entry+0x2000: calls.add(t); break
                    a=t; continue
                work.append(t); a=nx; continue
            if m.startswith('tb'): ind.append((hex(a),'table '+i.op_str)); break
            if m=='bx' or (m.startswith('pop') and 'pc' in i.op_str) or (m.startswith('ldr') and i.op_str.startswith('pc')):
                if m=='bx' and i.op_str!='lr': ind.append((hex(a),'bx '+i.op_str))
                break
            a=nx
    return calls,ind
root=int(sys.argv[1],16) if len(sys.argv)>1 else 0x600d99c0
todo,done,allind,hit=[root],{},[],[]
while todo and len(done)<400:
    f=todo.pop()
    if f in done: continue
    if f in ALLOC: hit.append(hex(f)); done[f]=None; continue
    c,ind=func(f); done[f]=(c,ind); allind+= [(hex(f),)+x for x in ind]
    todo+= [t for t in c if t not in done]
print('root',hex(root),'functions',len(done),'allocator reached over direct edges:',hit)
print('indirect sites:',allind)
for f,v in sorted(done.items()):
    if v: print(hex(f),'->',sorted(hex(t) for t in v[0]))
