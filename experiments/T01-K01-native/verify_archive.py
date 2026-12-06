"""Reconstruct exact indexed evidence archive from repository; no native runtime."""
import base64,hashlib,json,sys,tarfile
from pathlib import Path
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def unpack(stored,out):
    index=json.loads((stored/"index.json").read_text())
    names=[f"chunk-{i:05d}.b64" for i in range(index["chunks"])]
    assert sorted(p.name for p in stored.glob("chunk-*.b64"))==names
    out.mkdir(parents=True,exist_ok=False)
    archive=out/"archive.tar.gz"
    with archive.open("wb") as f:
        for i,name in enumerate(names):
            data=base64.b64decode((stored/name).read_text().strip(),validate=True)
            assert len(data)==min(index["chunk_bytes"],index["gzip_bytes"]-i*index["chunk_bytes"])
            f.write(data)
    assert archive.stat().st_size==index["gzip_bytes"] and sha(archive)==index["gzip_sha256"]
    raw=out/"raw";raw.mkdir();seen=set()
    with tarfile.open(archive,"r|gz") as t:
        for m in t:
            assert m.isfile() and m.name in index["files"] and m.name not in seen
            rel=Path(m.name);assert not rel.is_absolute() and ".." not in rel.parts
            expected=index["files"][m.name];assert m.size==expected["bytes"]
            p=raw/rel;p.parent.mkdir(parents=True,exist_ok=True)
            with t.extractfile(m) as src,p.open("wb") as dst:
                while b:=src.read(65536):dst.write(b)
            assert sha(p)==expected["sha256"]
            seen.add(m.name)
    assert seen==set(index["files"]) and sum((raw/n).stat().st_size for n in seen)==index["raw_bytes"]
    print("STORED_ARCHIVE="+json.dumps(dict(files=len(seen),gzip_sha256=sha(archive),gzip_bytes=archive.stat().st_size,raw_bytes=index["raw_bytes"],exact=True),sort_keys=True),flush=True)
    return raw
if __name__=="__main__":unpack(Path(sys.argv[1]),Path(sys.argv[2]))
