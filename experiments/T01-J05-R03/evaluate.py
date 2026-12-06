"""Phase-correct diagnostic of original native rows. No new treatment."""
import copy,hashlib,importlib.util,json,sys,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sp=importlib.util.spec_from_file_location("original_sensor_eval",ROOT/"T01-J05-R02/evaluate_sensor.py")
orig=importlib.util.module_from_spec(sp);sp.loader.exec_module(orig)
# Preserve the old check, including initial physical and chemical reference.
# Substitute only the initial observation's reserve field in the comparison view,
# after separately checking the actual pre-debit observation against frozen E0.
def check(r,old,raw):
    cfg=next(c for c in orig.CASES if c[0]==r["id"])
    rec=r["initial"]["native"];o=r["observation0"];a=r["initial"]["actuator"]
    # J03 scalar initial E is already post-debit; derive pre-debit from frozen case.
    _,initial,_,_=orig.detailed(cfg,r["dt"],raw[r["dt"]])
    e0=initial["E"]+4
    post=rec["states"]["A"]["E"]
    phase=post==e0-4 and a["debit"]==4 and orig.near(a["escrow"],.1) and orig.near(o["public"]["reserve_J"],.025*e0) and orig.near(o["public"]["reserve_J"]-.025*post,.1)
    old0=orig.sense(rec,o,r["enabled"])
    before=copy.deepcopy(rec);before["states"]["A"]["E"]=e0
    new0=orig.sense(before,o,r["enabled"])
    # Hook at the existing comparison site, not in the native model.
    sense=orig.sense
    def corrected(rr,oo,en):
        if rr is rec and oo is o:return new0
        return sense(rr,oo,en)
    orig.sense=corrected
    try:result=orig.check(r,old,raw)
    finally:orig.sense=sense
    result["C2"] &= phase and not old0["ok"] and new0["ok"]
    result["phase"]=dict(E0=e0,post=post,observed=o["public"]["reserve_J"],old_ok=old0["ok"],corrected_ok=new0["ok"],phase_ok=phase,failed_steps=[x["step"] for x in result["observations"] if not x["ok"]])
    return result
def main():
    file,archive=sys.argv[1:3];_,raw=orig.bank();rows={};checks=[]
    # Keep at most one archived J03 selected row and one native R02 row decoded.
    # Scan archive per selected case; bounded by the 22-row original archive.
    def oldrow(key):
        with open(archive,"rb") as f:
            for line in f:
                r=json.loads(line)
                if (r["id"],r["dt"])==key:return r
                del r
        raise ValueError("missing archive row")
    with open(file,"rb") as f:
        for line in f:
            r=json.loads(line);key=(r["id"],r["dt"],r["enabled"]);assert key not in rows
            old=oldrow(key[:2]);q=check(r,old,raw);checks.append(dict(id=key[0],dt=key[1],enabled=key[2],**q))
            rows[key]=(r["baseline"]["state"],r["initial"],r["baseline"]["final"],r["command"])
            del r,old
    want={(name,dt,e) for name in ("grown-plus","ungrown-plus") for dt in (.001,.0005) for e in (False,True)}
    obs=[(q["dt"],x) for q in checks if q["enabled"] for x in q["observations"]]
    before=[x for dt,x in obs if x["step"]*dt<.145];after=[x for dt,x in obs if x["step"]*dt>=.145];post=[x for dt,x in obs if x["step"]*dt>.54]
    def counts(q):return {k:sum(x["kind"]==k for x in q) for k in ("in-range","overrange","absent","ambiguous")}
    coverage=any(x["kind"]=="in-range" for x in before) and any(x["kind"]=="in-range" for x in after) and any(x["kind"] in ("overrange","absent") for x in after) and any(x["kind"] in ("overrange","absent") for x in post)
    with open(file,"rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
    m=json.loads((ROOT.parent/"results/T01-J05-R02/native-summary.json").read_text())
    C={"C1":h==m["raw_sha256"],"C2":coverage and all(q["C2"] for q in checks),"C3":set(rows)==want and all(q["C3"] for q in checks) and all(rows[k[:2]+(False,)]==rows[k[:2]+(True,)] for k in want if k[2]),"C4":all(q["C4"] for q in checks),"C5":set(rows)==want and h==m["raw_sha256"]==m["replay_sha256"]}
    print("VERDICT="+json.dumps(dict(criteria=C,coverage=dict(before=counts(before),after=counts(after),after_latch=counts(post)),rows=[{k:v for k,v in q.items() if k!="observations"} for q in checks],pass_all=all(C.values())),sort_keys=True,separators=(",",":")))
    if not all(C.values()):sys.exit(1)
if __name__=="__main__":main()
