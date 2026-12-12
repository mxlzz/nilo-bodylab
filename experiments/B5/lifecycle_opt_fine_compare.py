"""Frozen fine semantic regression against accepted original B5-E."""
import json,sys
from pathlib import Path
a,b=(json.loads((Path(p)/"verdict.json").read_bytes()) for p in sys.argv[1:])
assert a["pass_all"] is b["pass_all"] is True and a["dt"]==b["dt"]==.0005
assert a["steps"]==b["steps"]==12340 and a["restores"]==b["restores"]==13 and a["negatives"]==b["negatives"]==27
assert set(a["cases"])==set(b["cases"]) and len(b["cases"])==11
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)
for k in a["cases"]:
    for field in ("terminal","topology","growth","actions","counts","ledger","mass","signature","trap_rounds","reachability"):
        assert canon(a["cases"][k][field])==canon(b["cases"][k][field]),k+" "+field
print("B5_E_OPT_FINE_EQUIVALENCE_PASS=true",flush=True)
