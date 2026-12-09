"""Recover indexed lossless archive from committed chunks, then use frozen evaluator."""
import base64,hashlib,json,sys,tarfile
from pathlib import Path
root=Path(sys.argv[1]); target=Path(sys.argv[2]); packed=target.parent/"packed.tar.gz"
idx=json.loads((root/"index.json").read_text())
expected={f"chunk-{i:05d}.b64" for i in range(idx["chunks"])}
assert {p.name for p in root.glob("chunk-*.b64")}==expected
with packed.open("wb") as f:
    for i in range(idx["chunks"]):
        b=base64.b64decode((root/f"chunk-{i:05d}.b64").read_text().strip(),validate=True)
        assert len(b)==min(idx["chunk_bytes"],idx["gzip_bytes"]-i*idx["chunk_bytes"])
        f.write(b)
with packed.open("rb") as f:
    assert hashlib.file_digest(f,"sha256").hexdigest()==idx["gzip_sha256"]
assert packed.stat().st_size==idx["gzip_bytes"]
target.mkdir()
seen=set(); total=0
with tarfile.open(packed,"r|gz") as tar:
    for m in tar:
        assert m.isfile() and m.name in idx["files"] and m.name not in seen
        p=Path(m.name); assert not p.is_absolute() and ".." not in p.parts
        q=idx["files"][m.name]; assert m.size==q["bytes"]
        dest=target/p; dest.parent.mkdir(parents=True,exist_ok=True)
        b=tar.extractfile(m).read(); assert len(b)==m.size and hashlib.sha256(b).hexdigest()==q["sha256"]
        dest.write_bytes(b);seen.add(m.name);total+=len(b)
assert seen==set(idx["files"]) and total==idx["raw_bytes"]
print("B1_ARCHIVE_HASH_PASS=true",flush=True)
