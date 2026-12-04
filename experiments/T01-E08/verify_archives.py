"""Strict recovery of E01 partial evidence and E07a candidate copy, no raw mutation."""
import base64,gzip,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load(p):return json.loads((ROOT/p).read_bytes())
def read(paths):return gzip.decompress(base64.b64decode("".join("".join((ROOT/p).read_text().split()) for p in paths),validate=True))
def sha(x):return hashlib.sha256(x).hexdigest()
e01=load("results/T01-E01/manifest.json")["contrast"]
e03=load("results/T01-E03/manifest.json")["archive_recovery"]
paths=list(e01["raw_files"])
assert paths[21]=="results/T01-E01/partial-21.gz.b64"
paths[21]=e03["replacement"]
partial=read(paths)
assert sha(partial)==e01["raw_sha256"]=="5824d6616ed8fe5acdde8e18b0618ea92cb24c56e2158f05581207bc5592ff9b"
rows=[json.loads(l) for l in partial.splitlines()]
assert len(rows)==len({(r["id"],r["dt"]) for r in rows})==27
e07=load("results/T01-E07a/verdict.json")
raw=read(e07["raw_files"])
assert sha(raw)==e07["raw_sha256"]=="5d55f33ffc277a93d5f450a4a273d5d551814bd086f3a3c86c64cc957a82374e"
assert len(raw.splitlines())==12
print("E08_ARCHIVES="+json.dumps(dict(E01=dict(sha256=sha(partial),rows=len(rows),complete_cases=[[r["id"],r["dt"]] for r in rows]),E07a=dict(sha256=sha(raw),rows=12)),sort_keys=True))
