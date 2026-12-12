"""Offline final B5-D refinement check; no runtime import or native advances."""
import json,sys,math
from pathlib import Path
from dynamic_evaluate import ck,load,canon
a,b=(load(Path(p)/"verdict.json") for p in sys.argv[1:])
ck(a["dt"]==.001 and b["dt"]==.0005 and a["steps"]==3000 and b["steps"]==6000,"resolution and steps")
ck(all(x["pass_all"] is True and x["restores"]==8 and x["negatives"]==15 and len(x["cases"])==7 for x in (a,b)),"both complete verdicts")
ck(set(a["cases"])==set(b["cases"]),"case identities")
keys=("terminal","topology","growth","actions","counts","ledger","mass","signature")
for name,x in a["cases"].items():
    y=b["cases"][name]
    for k in keys:ck(canon(x[k])==canon(y[k]),"cross-resolution "+name+" "+k)
    ck(y["steps"]==2*x["steps"] and y["restores"]==x["restores"],"case refinement count")
    for z in (x,y):
        for k,tol in (("max_position_error",1e-8),("max_momentum_error",1e-9),("max_energy_error",1e-9),("max_penetration",1e-8)):
            ck(math.isfinite(z[k]) and 0<=z[k]<=tol,"physical tolerance "+name+" "+k)
print("B5_DYNAMIC_REFINEMENT_PASS="+json.dumps(dict(cases=7,steps=9000,restores=16,negatives=30,exact_signature_fields=list(keys),native_steps_in_readback=0),sort_keys=True),flush=True)
