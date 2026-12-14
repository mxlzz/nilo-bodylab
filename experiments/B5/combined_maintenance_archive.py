"""Recover exact original B5-M scientific evidence and emit lossless relay chunks."""
import base64,hashlib,io,json,pathlib,sys,tarfile,zipfile
P=pathlib.Path
def digest(b):return hashlib.sha256(b).hexdigest()
ZIP="688f9f9be9ecc2c57defd638cea41b0d211ab7bc3b4b9c7782c4e76404a2b87b"
GZIP="505a26354df969c68608a0dfeb2364bd36ff437727387e2e11cfd0321070d7f1"
SOURCE="86864d17b578d06149c38f1f1e856c7f5e1fffbb"
def unpack(data,out):
    assert len(data)<8_000_000 and digest(data)==GZIP
    # Stream uncompressed members to disk to retain exact evidence under the existing RAM cap.
    entries={};total=0;out.mkdir()
    with tarfile.open(fileobj=io.BytesIO(data),mode="r:gz") as t:
        for m in t:
            if m.isdir():continue
            assert m.isfile() and m.size<=128_000_000
            p=P(m.name);name=str(p)
            assert not p.is_absolute() and ".." not in p.parts and name not in entries
            total+=m.size
            assert total<512_000_000 and len(entries)<600
            dest=out/p;dest.parent.mkdir(parents=True,exist_ok=True)
            h=hashlib.sha256();n=0
            with t.extractfile(m) as src,dest.open("xb") as dst:
                while True:
                    b=src.read(1<<20)
                    if not b:break
                    h.update(b);dst.write(b);n+=len(b)
            assert n==m.size;entries[name]=h.hexdigest()
    manifest={}
    for line in (out/"manifest.sha256").read_text().splitlines():
        h,n=line.split("  ",1);name=str(P(n));assert name not in manifest;manifest[name]=h
    assert set(manifest)==set(entries)-{"manifest.sha256"}
    assert all(entries[n]==h for n,h in manifest.items())
    assert (out/"source.txt").read_text().strip()==SOURCE
    print("B5_M_ARCHIVE_HASH_PASS=true",flush=True)
    print("B5_M_ARCHIVE_FILES="+str(len(entries))+" RAW_BYTES="+str(total),flush=True)
    return entries
def index(data):
    size=24000
    chunks=[data[i:i+size] for i in range(0,len(data),size)]
    meta=dict(gzip_sha256=GZIP,gzip_bytes=len(data),chunk_bytes=size,chunks=len(chunks),chunk_sha256=[digest(c) for c in chunks],source=SOURCE)
    return meta,chunks
def main():
    mode=sys.argv[1];p=P(sys.argv[2]);out=P(sys.argv[3])
    if mode=="relay":
        raw=p.read_bytes();assert len(raw)==3652711 and digest(raw)==ZIP
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.namelist()==["b5m.tar.gz"];data=z.read("b5m.tar.gz")
        unpack(data,out)
        meta,chunks=index(data)
        print("B5_M_INDEX="+json.dumps(meta,separators=(",",":"),sort_keys=True),flush=True)
        for i,c in enumerate(chunks):print("B5_M_CHUNK_"+str(i).zfill(5)+"="+base64.b64encode(c).decode(),flush=True)
    elif mode=="stored":
        meta=json.loads((p/"index.json").read_text())
        chunks=[base64.b64decode((p/f"chunk-{i:05d}.b64").read_text().strip(),validate=True) for i in range(meta["chunks"])]
        data=b"".join(chunks);expected,_=index(data);assert meta==expected
        assert {x.name for x in p.glob("chunk-*.b64")}=={f"chunk-{i:05d}.b64" for i in range(meta["chunks"])}
        unpack(data,out)
    else:raise ValueError(mode)
if __name__=="__main__":main()
