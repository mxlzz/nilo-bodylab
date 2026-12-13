"""Recover exact original B5-R archive, verify manifest and emit bounded lossless relay chunks."""
import base64,hashlib,io,json,pathlib,sys,tarfile,zipfile
P=pathlib.Path
def digest(b):return hashlib.sha256(b).hexdigest()
ZIP="e3942b3c322ce9477ea20d2dfe4a06b54caa81d09d4495b08395f14c71d1add6"
GZIP="b586bb332a4afc4cffc23c4ce89151bb5b3708f94b11a1515c4ce4184b98895f"
SOURCE="3651b82ecfa65b1c249abe7bc74e77c2f153c1cb"
def unpack(data,out):
    assert len(data)<1_000_000 and digest(data)==GZIP
    entries={}
    with tarfile.open(fileobj=io.BytesIO(data),mode="r:gz") as t:
        for m in t:
            if m.isdir():continue
            assert m.isfile() and m.size<=8_000_000
            p=P(m.name)
            assert not p.is_absolute() and ".." not in p.parts and str(p) not in entries
            entries[str(p)]=t.extractfile(m).read()
    assert 0<len(entries)<200 and sum(map(len,entries.values()))<32_000_000
    manifest={}
    for line in entries["manifest.sha256"].decode().splitlines():
        h,n=line.split("  ",1);name=str(P(n));assert name not in manifest;manifest[name]=h
    assert set(manifest)==set(entries)-{"manifest.sha256"}
    assert all(digest(entries[n])==h for n,h in manifest.items())
    assert entries["source.txt"].decode().strip()==SOURCE
    out.mkdir()
    for n,b in entries.items():
        dest=out/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
    print("B5_R_FINE_ARCHIVE_HASH_PASS=true",flush=True)
    print("B5_R_FINE_ARCHIVE_FILES="+str(len(entries))+" RAW_BYTES="+str(sum(map(len,entries.values()))),flush=True)
    return entries
def index(data):
    size=12000
    chunks=[data[i:i+size] for i in range(0,len(data),size)]
    meta=dict(gzip_sha256=GZIP,gzip_bytes=len(data),chunk_bytes=size,chunks=len(chunks),chunk_sha256=[digest(c) for c in chunks],source=SOURCE)
    return meta,chunks
def main():
    mode=sys.argv[1];p=P(sys.argv[2]);out=P(sys.argv[3])
    if mode=="relay":
        raw=p.read_bytes();assert len(raw)==215737 and digest(raw)==ZIP
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.namelist()==["b5r.tar.gz"];data=z.read("b5r.tar.gz")
        unpack(data,out)
        meta,chunks=index(data)
        print("B5_R_INDEX="+json.dumps(meta,separators=(",",":"),sort_keys=True),flush=True)
        for i,c in enumerate(chunks):print("B5_R_CHUNK_"+str(i).zfill(5)+"="+base64.b64encode(c).decode(),flush=True)
    elif mode=="stored":
        meta=json.loads((p/"index.json").read_text())
        chunks=[base64.b64decode((p/f"chunk-{i:05d}.b64").read_text().strip(),validate=True) for i in range(meta["chunks"])]
        data=b"".join(chunks);expected,_=index(data);assert meta==expected
        assert {x.name for x in p.glob("chunk-*.b64")}=={f"chunk-{i:05d}.b64" for i in range(meta["chunks"])}
        unpack(data,out)
    else:raise ValueError(mode)
if __name__=="__main__":main()
