"""Deterministic lossless streaming tar.gz, indexed base64 transport for public CI logs.
No external package, credentials, uploads, or writable runner permission.
"""
import base64,gzip,hashlib,json,sys,tarfile
from pathlib import Path
CHUNK=60000
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def pack(root,out):
    files=sorted(p for p in root.rglob("*") if p.is_file())
    assert files and all(not p.is_symlink() for p in files)
    index={p.relative_to(root).as_posix():dict(bytes=p.stat().st_size,sha256=sha(p)) for p in files}
    with out.open("wb") as f:
        with gzip.GzipFile(filename="",mode="wb",fileobj=f,mtime=0,compresslevel=6) as gz:
            with tarfile.open(fileobj=gz,mode="w|",format=tarfile.USTAR_FORMAT) as tar:
                for p in files:
                    info=tarfile.TarInfo(p.relative_to(root).as_posix());info.size=p.stat().st_size;info.mode=0o644;info.mtime=0
                    with p.open("rb") as src:tar.addfile(info,src)
    # Verify every original file and archive byte before emitting chunks.
    with tarfile.open(out,"r|gz") as tar:
        seen=set()
        for member in tar:
            assert member.isfile() and member.name in index and member.name not in seen
            seen.add(member.name);f=tar.extractfile(member)
            assert member.size==index[member.name]["bytes"] and hashlib.file_digest(f,"sha256").hexdigest()==index[member.name]["sha256"]
        assert seen==set(index)
    b=out.stat().st_size;chunks=(b+CHUNK-1)//CHUNK
    result=dict(files=index,raw_bytes=sum(q["bytes"] for q in index.values()),gzip_bytes=b,gzip_sha256=sha(out),chunks=chunks,chunk_bytes=CHUNK)
    print("ARCHIVE_INDEX="+json.dumps(result,sort_keys=True,separators=(",",":")),flush=True)
    with out.open("rb") as f:
        for i in range(chunks):
            x=f.read(CHUNK);assert x
            print(f"ARCHIVE_CHUNK_{i:05d}="+base64.b64encode(x).decode(),flush=True)
        assert not f.read(1)
if __name__=="__main__":pack(Path(sys.argv[1]),Path(sys.argv[2]))
