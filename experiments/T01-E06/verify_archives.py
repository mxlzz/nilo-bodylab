"""B/C integrity independently of norm witness."""
import base64,gzip,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return (ROOT/p).read_bytes()
def rows(b):return [json.loads(l) for l in b.splitlines()]
def f01():
    m=json.loads(read("results/T01-F01/manifest.json"))
    parts=["".join(read(p).decode().split()) for p in m["raw_files"]]
    data=gzip.decompress(base64.b64decode("".join(parts),validate=True));r=rows(data)
    ids={(a["id"],a["dt"]) for a in r}
    trace=all(len(a["trace"])==round(.2/a["dt"]) for a in r)
    expected="a53b7a445659ce21fe639f6615d789e048758b2d645b193c95a67df17cbc60ee"
    return dict(sha256=sha(data),expected=expected,rows=len(r),unique=len(ids),trace_complete=trace,pass_all=sha(data)==expected==m["raw_sha256"] and len(r)==len(ids)==26 and trace)
def t02():
    data=read("results/T02-A01/raw.jsonl");r=rows(data)
    valid=[a for a in r if a["variant"] in ("original","permuted")];bad=[a for a in r if a["variant"]=="invalid"]
    expected="f15c11ed527e8e7512b7ef70519a06c62a5440fb8f3fe562c8ba213c242ba778"
    return dict(sha256=sha(data),expected=expected,rows=len(r),valid=len(valid),invalid=len(bad),pass_all=sha(data)==expected and len(r)==25 and len(valid)==8 and len(bad)==17 and len({(a["id"],a["variant"]) for a in r})==25)
def safe(fn):
    try:return fn()
    except Exception as e:return dict(pass_all=False,error=type(e).__name__+": "+str(e))
o=dict(B=safe(f01),C=safe(t02))
print(json.dumps(o,sort_keys=True))
sys.exit(0 if all(a["pass_all"] for a in o.values()) else 1)
