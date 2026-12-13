"""Paired comparison of independently verified B5-C resolutions. No native simulation."""
import json,math,sys
from pathlib import Path
def load(p):return json.loads((Path(p)/"verdict.json").read_text())
a,b=map(load,sys.argv[1:3])
assert a["pass_all"] and b["pass_all"] and a["steps"]==4055 and b["steps"]==8110
assert a["negative_count"]==b["negative_count"]==35 and a["restores"]==b["restores"]==9
assert set(a["cases"])==set(b["cases"])=={"C","W","N","S","P"}
maxima=dict(position_m=0.,velocity_m_s=0.,ledger_SI=0.,return_gap_m=0.)
def compare(x,y,key,limit):
    assert math.isfinite(x) and math.isfinite(y)
    d=abs(x-y);assert d<=limit,(key,x,y,limit)
    maxima[key]=max(maxima[key],d)
for name,c in a["cases"].items():
    d=b["cases"][name]
    for k in ("paid","states","stocks","receipts","reactions","trap_at"):assert c[k]==d[k],(name,k)
    assert len(c["growth"])==len(d["growth"])
    for x,y in zip(c["growth"],d["growth"]):
        assert x["step"]*2==y["step"]
        assert {k:v for k,v in x.items() if k!="step"}=={k:v for k,v in y.items() if k!="step"}
    for key in ("positions","velocity","heat","environment","renewals"):
        assert set(c[key])==set(d[key]),(name,key)
    for n,p in c["positions"].items():
        q=d["positions"][n];assert len(p)==len(q)==2
        distance=math.dist(p,q);compare(distance,0.,"position_m",.00061)
    for n,v in c["velocity"].items():compare(v,d["velocity"][n],"velocity_m_s",1e-9)
    for n,v in c["heat"].items():compare(v,d["heat"][n],"ledger_SI",1e-9)
    for n,e in c["environment"].items():
        f=d["environment"][n];assert e["pulses"]==f["pulses"]
        for k in ("impulse_Ns","work_J"):compare(e[k],f[k],"ledger_SI",1e-9)
    for n,gs in c["renewals"].items():
        hs=d["renewals"][n];assert len(gs)==len(hs)
        for x,y in zip(gs,hs):compare(x,y,"return_gap_m",1e-12)
r=dict(pass_all=True,steps=a["steps"]+b["steps"],max_deltas=maxima)
print("B5_C_REFINEMENT="+json.dumps(r,sort_keys=True,separators=(",",":")),flush=True)
if len(sys.argv)>3:Path(sys.argv[3]).write_text(json.dumps(r,sort_keys=True,separators=(",",":")))
