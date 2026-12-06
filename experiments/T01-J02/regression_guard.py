"""Extend frozen J01 guard; compare new same-host J01 replay with accepted archive."""
import base64,gzip,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load(path):return json.loads(Path(path).read_text())
def sha(path):
    with open(path,"rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def cap(path,t,m):
    x,y=Path(path).read_text().split();return 0<=float(x)<=t and 0<int(y)<=m
def main():
    inherited=load("joint-regression.json");witness=load("witness.json");j=load("j-verdict.json")
    manifest=load(ROOT/"results/T01-J01/manifest.json")
    encoded="".join("".join((ROOT/p).read_text().split()) for p in manifest["raw_files"])
    archived=hashlib.sha256(gzip.decompress(base64.b64decode(encoded,validate=True))).hexdigest()
    actual=sha("j-original.jsonl");replay=sha("j-replay.jsonl")
    j_ok=archived==manifest["raw_sha256"]==manifest["replay_sha256"]==actual==replay=="209782fdaeac190b0b2d6c96b0e620b420873ab360e7267c591feac29b1943d2" and j["pass_all"] is True and len(j["criteria"])==8 and all(v is True for v in j["criteria"].values()) and all(cap(p,90,262144) for p in ("j-original.time","j-replay.time")) and cap("j-eval.time",15,131072)
    criteria={**inherited["criteria"],"j":j_ok}
    result=dict(criteria=criteria,pass_all=inherited["pass_all"] is True and witness["pass_all"] is True and all(criteria.values()),archive=archived,raw=actual,replay=replay,j_criteria=j["criteria"])
    Path("j02-regression.json").write_text(json.dumps(result,sort_keys=True)+"\n")
    print("J02_REGRESSION="+json.dumps(result,sort_keys=True))
    return 0 if result["pass_all"] else 1
if __name__=="__main__":raise SystemExit(main())
