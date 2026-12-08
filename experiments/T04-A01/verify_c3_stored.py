"""Clean offline verification of indexed C3 archive, then original evaluator."""
import base64,hashlib,json,sys,tarfile
from pathlib import Path
from evaluate_c3 import readback
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def main(dt,src,tmp):
    idx=json.loads((src/"index.json").read_bytes());expected=json.loads((src/"runner-verdict.json").read_bytes())
    tmp.mkdir(parents=True,exist_ok=False);packed=tmp/"archive.tar.gz"
    files=sorted(src.glob("chunk-*.b64"));assert [x.name for x in files]==["chunk-%05d.b64"%i for i in range(idx["chunks"])]
    with packed.open("wb") as f:
        for i,p in enumerate(files):
            z=base64.b64decode(p.read_text().strip(),validate=True)
            assert len(z)==min(idx["chunk_bytes"],idx["gzip_bytes"]-i*idx["chunk_bytes"])
            f.write(z)
    assert packed.stat().st_size==idx["gzip_bytes"] and sha(packed)==idx["gzip_sha256"]
    dest=tmp/"members";dest.mkdir();seen=set()
    with tarfile.open(packed,"r|gz") as t:
        for m in t:
            assert m.isfile() and m.name in idx["files"] and m.name not in seen
            p=Path(m.name);assert not p.is_absolute() and ".." not in p.parts
            out=dest/p;out.parent.mkdir(parents=True,exist_ok=True)
            with out.open("wb") as f:
                z=t.extractfile(m)
                while block:=z.read(1<<20):f.write(block)
            v=idx["files"][m.name];assert m.size==out.stat().st_size==v["bytes"] and sha(out)==v["sha256"]
            seen.add(m.name)
    assert seen==set(idx["files"]) and sum(v["bytes"] for v in idx["files"].values())==idx["raw_bytes"]
    verdict=json.loads((dest/"verdict.json").read_bytes());assert {k:v for k,v in verdict.items() if k not in ("workers","physical")}==expected
    readback(dt,dest,tmp/"restored")
if __name__=="__main__":main(float(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))
