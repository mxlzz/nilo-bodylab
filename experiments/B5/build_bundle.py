"""Deterministic extracted-source bundle; no vendored binaries or build dependency."""
import hashlib,json,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
FILES=(
"reference/README.md","reference/body.py","reference/active.py","reference/persistent.py","reference/diverse.py","reference/developing.py","reference/community.py","reference/run.py","reference/run_active.py","reference/run_persistent.py","reference/run_diverse.py","reference/run_developing.py","reference/run_community.py","reference/example.json","reference/example_diverse.json","reference/example_developing.json","reference/example_community.json","experiments/T01-C01/runtime.py","experiments/T01-C01/run.py","experiments/T01-C01/config.json","experiments/V01-A01a/run.py","experiments/V01-A01a/controller.py","experiments/D01-A01/run.py","experiments/G07-A01/compiler.py","experiments/U3-C01/requirements.txt")
def digest(b):return hashlib.sha256(b).hexdigest()
def build(out):
    data={p:(ROOT/p).read_bytes() for p in FILES}
    data["MANIFEST.json"]=(json.dumps({p:dict(bytes=len(b),sha256=digest(b)) for p,b in data.items()},sort_keys=True,indent=2)+"\n").encode()
    with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_STORED) as z:
        for p,b in sorted(data.items()):
            i=zipfile.ZipInfo(p,(1980,1,1,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;z.writestr(i,b)
def verify(root):
    m=json.loads((root/"MANIFEST.json").read_bytes())
    if set(m)!=set(FILES) or {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}!=set(FILES)|{"MANIFEST.json"}:raise ValueError("bundle membership")
    for p,q in m.items():
        b=(root/p).read_bytes()
        if q!=dict(bytes=len(b),sha256=digest(b)):raise ValueError("bundle content "+p)
if __name__=="__main__":
    if sys.argv[1]=="build":build(Path(sys.argv[2]))
    elif sys.argv[1]=="verify":verify(Path(sys.argv[2]))
    else:raise ValueError("mode")
