"""Offline B5-E full cross-resolution verdict; no native advances."""
import sys,math
from pathlib import Path
from lifecycle_evaluate import ck,load,canon
a,b=(load(Path(p)/"verdict.json") for p in sys.argv[1:])
ck(a["dt"]==.001 and b["dt"]==.0005 and a["steps"]==6170 and b["steps"]==12340,"resolution and steps")
ck(all(x["pass_all"] is True and x["restores"]==13 and x["negatives"]==27 and len(x["cases"])==11 for x in (a,b)),"complete verdicts")
ck(set(a["cases"])==set(b["cases"]),"case identities")
keys=("terminal","topology","growth","actions","counts","ledger","mass","signature","trap_rounds","reachability")
for name,x in a["cases"].items():
    y=b["cases"][name]
    for k in keys:ck(canon(x[k])==canon(y[k]),"cross-resolution "+name+" "+k)
    ck(y["steps"]==2*x["steps"] and y["restores"]==x["restores"],"case refinement count")
    for z in (x,y):
        for k,tol in (("max_position_error",1e-8),("max_momentum_error",1e-9),("max_energy_error",1e-9),("max_penetration",1e-8)):
            ck(math.isfinite(z[k]) and 0<=z[k]<=tol,"physical tolerance "+name+" "+k)
print("B5_E_FULL_REFINEMENT_PASS=true",flush=True)
