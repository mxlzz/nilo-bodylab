"""Harness only: convert frozen manifest treatment factors into explicit operations.
Runtime receives input and operations, never case/variant labels or oracle outputs.
"""
import base64,gzip,json,hashlib,copy
from pathlib import Path
from driver import TIMES,validate_operations
ROOT=Path(__file__).resolve().parents[2]
def load_manifest():
    p=ROOT/"results/T01-K01-R01/manifest.json.gz.b64"
    raw=gzip.decompress(base64.b64decode(p.read_text().strip(),validate=True))
    if hashlib.sha256(raw).hexdigest()!="bb42cbbc0bab6717d870bd389278a803548378ec75ffae0d2a8961edc3157223":raise ValueError("frozen manifest hash")
    return json.loads(raw)
def operations(row):
    b=row["input"]["bindings"];k=row["continuation"]
    if k not in (None,"local-wear","local-no-wear","remote-wear"):raise ValueError("unknown treatment")
    e=None if k is None else dict(at=.56,carrier=b["donor"],anchor=b["port"],offset_m=[-.75 if k=="remote-wear" else -.5,0.])
    o=dict(times=copy.deepcopy(TIMES),end_s=row["end_s"],exchange=e,wear_owners=[b["core_owner"]] if k in ("local-wear","remote-wear") else [])
    return validate_operations(row["input"],row["dt"],o)
