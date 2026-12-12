"""Verify original B4 cross-resolution criteria on fully restored verdicts."""
import json, math, sys
from pathlib import Path
def ck(x,m):
    if not x: raise ValueError(m)
a,b=(json.loads((Path(p)/"verdict.json").read_text()) for p in sys.argv[1:])
ck(a["dt"]==.001 and b["dt"]==.0005 and a["pass_all"] and b["pass_all"],"resolution verdict")
ck(a["steps"]==5320 and b["steps"]==10640 and a["restores"]==b["restores"]==15 and a["negative_count"]==b["negative_count"]==25,"counts")
ck(set(a["cases"])==set(b["cases"]) and len(a["cases"])==10,"cases")
for name,x in a["cases"].items():
    y=b["cases"][name]
    for key in ("signature","terminal","growth","actions","counts","mass"):
        ck(json.dumps(x[key],sort_keys=True)==json.dumps(y[key],sort_keys=True),name+" "+key)
    if name!="impact":
        ck(set(x["ledger"])==set(y["ledger"]),name+" owners")
        for owner,ld in x["ledger"].items():
            ck(set(ld)==set(y["ledger"][owner]),name+" ledger fields")
            for key,z in ld.items():
                ck(math.isclose(z,y["ledger"][owner][key],abs_tol=1e-9,rel_tol=0),name+" ledger")
    else:
        ck(set(x["velocity"])==set(y["velocity"]),"impact velocity groups")
        dv=max(abs(z-y["velocity"][k]) for k,z in x["velocity"].items())
        dl=abs(x["mechanical_deficit"]-y["mechanical_deficit"])
        ck(dv<=.03 and dl<=.03,"impact refinement")
        print("B4_REFINEMENT_IMPACT="+json.dumps(dict(velocity_delta=dv,loss_delta=dl)),flush=True)
print("B4_REFINEMENT_PASS=true",flush=True)
