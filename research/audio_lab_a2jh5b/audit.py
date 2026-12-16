"""Run from PR #28 checkout. Check historical integrity and all Mod logs."""
import ast
import csv
import hashlib
from collections import Counter
from pathlib import Path
import subprocess
import tempfile

e = Path(__file__).resolve().parent
base = Path("research/audio_lab_a2jh5a/UPDATED_INTEGRATED_ACCEPTANCE_MATRIX.tsv")
assert hashlib.sha256(base.read_bytes()).hexdigest() == "6bfa9a57b8ce14ecb44a253ca24e09656330836b209bca9795d8cc0622bf954d"
before = base.read_bytes().splitlines(keepends=True)
after = (e/base.name).read_bytes().splitlines(keepends=True)
assert len(before) == len(after) == 120
assert [a.split(b"\t")[0] for a,b in zip(before,after) if a!=b] == [b"H5-A16"]
for p in [base, e/base.name]:
    rows = list(csv.DictReader(p.open(),delimiter="\t"))
    assert len({r["id"] for r in rows}) == 119
    assert all(r["firmware_hash"] == "6042e06212d80a15fea20c40223542da7511d856307c3ed6e85b68cfb99c5524" for r in rows)
    print(p.parent.name,Counter(r["result"] for r in rows))
assert all(r["result"] == "PASS" for r in rows)
def calls(path):
    tree=ast.parse(path.read_text())
    return sorted([n for n in ast.walk(tree) if isinstance(n,ast.Call) and getattr(n.func,'id',None)=='check'],key=lambda n:n.lineno)
src=Path("cfw/tests/vdev_mod.py")
original=calls(src)
assert len(original)==64
with tempfile.TemporaryDirectory() as tmp:
    for i,patch in enumerate(["groups.patch","cc.patch"]):
        out=Path(tmp)/str(i)
        subprocess.run(["patch","-s","-o",str(out),str(src)],stdin=(e/patch).open(),check=True)
        assert [ast.dump(n) for n in calls(out)]==[ast.dump(n) for n in original]
        print(patch,hashlib.sha256(out.read_bytes()).hexdigest())
        src=out
names=[ast.literal_eval(n.args[0]) for n in original]
assert len(set(names))==64
results=[]
for i in range(1,8):
    lines=(e/f"group{i}.log").read_text().splitlines()
    selected=[x for x in lines if x.startswith(("PASS ","FAIL "))]
    assert lines[-1].startswith(f"{len(selected)}/{len(selected)} passed")
    assert all(l.startswith("PASS ") for l in selected)
    results.extend(selected)
    print("group",i,len(selected))
assert len(results)==64
for name,line in zip(names,results):
    assert line=="PASS "+name or line.startswith("PASS "+name+": "), (name,line)
assert len((e/"ASSERTION_EQUIVALENCE.tsv").read_text().splitlines())==65
print("64/64 original checks in order. All 118 inherited rows byte-identical.")

