"""Guard the inherited regression and F01 ray witnesses, independent of native code."""
import base64,gzip,hashlib,json,math
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]
def load(path):return json.loads(Path(path).read_text())
def sha(path):
    with open(path,"rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def cap(path,t,m):
    x,y=Path(path).read_text().split();return 0<=float(x)<=t and 0<int(y)<=m
def archive(path):
    m=load(REPO/path)
    c=m["contrast"] if "contrast" in m else m
    data="".join("".join((REPO/f).read_text().split()) for f in c["raw_files"])
    actual=hashlib.sha256(gzip.decompress(base64.b64decode(data,validate=True))).hexdigest()
    assert actual==c["raw_sha256"]==c["replay_sha256"]
    return actual
def main():
    cd=load("cd-verdict.json");ev=load("e-verdict.json")
    ah=archive("results/T01-E08/manifest.json")
    e_ok=sha("e-original.jsonl")==sha("e-replay.jsonl")==ah and ev["pass_all"] is True and all(v is True for v in ev["criteria"].values()) and all(cap(p,60,262144) for p in ("e-original.time","e-replay.time")) and cap("e-eval.time",10,131072)
    c={**cd["criteria"],"e":e_ok}
    regression=dict(criteria=c,pass_all=cd["pass_all"] is True and all(c.values()),cd=cd,e=dict(archive=ah,raw=sha("e-original.jsonl"),replay=sha("e-replay.jsonl"),criteria=ev["criteria"],caps=all(cap(p,60,262144) for p in ("e-original.time","e-replay.time")) and cap("e-eval.time",10,131072)))
    f=load("f-verdict.json");fh=archive("results/T01-F01/manifest.json")
    # F01 exact native replay, full unchanged evaluator including occlusion-pair
    # comparison and original C01 guard. The six selected initial rays
    # are the static positive/occluded/far witnesses in the J01 protocol.
    wants={"horizontal":.5,"occluded-a":.3,"far":None};seen=set();rows=[]
    with open("f-original.jsonl") as stream:
        for line in stream:
            r=json.loads(line);k=r["id"];dt=r["dt"]
            if k not in wants:continue
            key=(k,dt);assert key not in seen;seen.add(key)
            obs=r["obs0"];v=obs["range_m"];want=wants[k]
            ok=set(obs)=={"range_m","velocity_body_m_s","reserve_J"} and (v is None if want is None else v is not None and abs(v-want)<=1e-8)
            rows.append(dict(id=k,dt=dt,range=v,expected=want,pass_case=ok))
    w_ok=seen=={(k,d) for k in wants for d in (.001,.0005)} and len(rows)==6 and all(r["pass_case"] for r in rows) and f["pass_all"] is True and all(v is True for v in f["criteria"].values()) and sha("f-original.jsonl")==sha("f-replay.jsonl") and all(cap(p,15,262144) for p in ("f-original.time","f-replay.time")) and all(cap(p,30,262144) for p in ("f-subclass.time","f-subclass-replay.time")) and all(cap(p,10,131072) for p in ("f-eval.time","f-subclass-eval.time"))
    witness=dict(pass_all=w_ok,cases=len(rows),rows=rows,criteria=f["criteria"],archive_sha=fh,raw_sha=sha("f-original.jsonl"),replay_sha=sha("f-replay.jsonl"))
    for name,obj in (("joint-regression.json",regression),("witness.json",witness)):
        Path(name).write_text(json.dumps(obj,sort_keys=True)+"\n")
        print(name+"="+json.dumps(obj,sort_keys=True))
    return 0 if regression["pass_all"] and witness["pass_all"] else 1
if __name__=="__main__":raise SystemExit(main())
