"""Recover exact original B5-C coarse archive, verify manifest and emit bounded lossless relay chunks."""
import base64,hashlib,io,json,pathlib,sys,tarfile,zipfile
P=pathlib.Path
def digest(b):return hashlib.sha256(b).hexdigest()
ZIP="33c7ee2c7ab7cd51c56ecda32b80fb367513da46d163859b79f3e69d815f06ce"
GZIP="875d1ea85bc2ca0118b6eb1992c883f3eba7775cedb99440e10f747bea32a1ce"
SOURCE="4fb40aa400562a305a6213fb47b4c3f23759b434"
def unpack(data,out):
    assert len(data)<8_000_000 and digest(data)==GZIP
    entries={}
    with tarfile.open(fileobj=io.BytesIO(data),mode="r:gz") as t:
        for m in t:
            if m.isdir():continue
            assert m.isfile() and m.size<=32_000_000
            p=P(m.name)
            assert not p.is_absolute() and ".." not in p.parts and str(p) not in entries
            entries[str(p)]=t.extractfile(m).read()
    assert 0<len(entries)<400 and sum(map(len,entries.values()))<128_000_000
    manifest={}
    for line in entries["manifest.sha256"].decode().splitlines():
        h,n=line.split("  ",1);name=str(P(n));assert name not in manifest;manifest[name]=h
    assert set(manifest)==set(entries)-{"manifest.sha256"}
    assert all(digest(entries[n])==h for n,h in manifest.items())
    assert entries["source.txt"].decode().strip()==SOURCE
    from acquisition_r01_archive import unpack as unpack_r01
    with __import__("tempfile").TemporaryDirectory() as tmp:
        nested=P(tmp)/"r01";unpack_r01(entries["r01-original.tar.gz"],nested)
        for n,b in entries.items():
            if n.startswith("coarse/") and not n.startswith("coarse/negative/") and n!="coarse/verdict.json":
                assert (nested/n).read_bytes()==b,n
        assert (nested/"coarse/negative/request.json").read_bytes()==entries["r01-negative/request.json"]
        original=(nested/"original-failure.zip").read_bytes()
        assert digest(original)=="5b993d484619f728b2cec95a9f9a9ac5afd19374473dcba0d460bbd32710358f"
        with zipfile.ZipFile(io.BytesIO(original)) as z:
            assert z.namelist()==["b5a.tar.gz"] and digest(z.read("b5a.tar.gz"))=="86e37f7db15774c0a9686e949d3377091522c0353140808e59c74da91e4ea3b0"
    print("B5_A_ORIGINAL_FAILURES_AND_COARSE_PASS=true",flush=True)
    out.mkdir()
    for n,b in entries.items():
        dest=out/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
    print("B5_A_R02_ARCHIVE_HASH_PASS=true",flush=True)
    print("B5_A_R02_ARCHIVE_FILES="+str(len(entries))+" RAW_BYTES="+str(sum(map(len,entries.values()))),flush=True)
    return entries
def index(data):
    size=24000
    chunks=[data[i:i+size] for i in range(0,len(data),size)]
    meta=dict(gzip_sha256=GZIP,gzip_bytes=len(data),chunk_bytes=size,chunks=len(chunks),chunk_sha256=[digest(c) for c in chunks],source=SOURCE)
    return meta,chunks
def main():
    mode=sys.argv[1];p=P(sys.argv[2]);out=P(sys.argv[3])
    if mode in ("relay","recover"):
        raw=p.read_bytes();assert len(raw)==3200257 and digest(raw)==ZIP
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.namelist()==["b5a.tar.gz"];data=z.read("b5a.tar.gz")
        unpack(data,out)
        if mode=="recover":
            (out/"original.tar.gz").write_bytes(data);return
        meta,chunks=index(data)
        print("B5_A_R02_INDEX="+json.dumps(meta,separators=(",",":"),sort_keys=True),flush=True)
        for i,c in enumerate(chunks):print("B5_A_R02_CHUNK_"+str(i).zfill(5)+"="+base64.b64encode(c).decode(),flush=True)
    elif mode=="stored":
        meta=json.loads((p/"index.json").read_text())
        chunks=[base64.b64decode((p/f"chunk-{i:05d}.b64").read_text().strip(),validate=True) for i in range(meta["chunks"])]
        data=b"".join(chunks);expected,_=index(data);assert meta==expected
        assert {x.name for x in p.glob("chunk-*.b64")}=={f"chunk-{i:05d}.b64" for i in range(meta["chunks"])}
        unpack(data,out)
    else:raise ValueError(mode)
if __name__=="__main__":main()
