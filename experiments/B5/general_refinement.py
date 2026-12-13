"""Frozen cross-resolution transfer check, no native calls."""
import json,sys
from pathlib import Path
def load(p):return json.loads((Path(p)/"verdict.json").read_bytes())
a,b=map(load,sys.argv[1:])
assert a["pass_all"] and b["pass_all"] and a["steps"]==5230 and b["steps"]==10460
for name in a["cases"]:
    x,y=a["cases"][name],b["cases"][name]
    for k in ("paid","states","stocks","reactions","receipts"):
        assert x[k]==y[k],(name,k)
    assert [(v["owner"],v["anchor"],v["raw"],v["step"]*2) for v in x["growth"]]==[(v["owner"],v["anchor"],v["raw"],v["step"]) for v in y["growth"]],name
x,y=a["cases"]["H"],b["cases"]["H"]
dv=max(abs(x["velocity"][k]-y["velocity"][k]) for k in x["velocity"]);de=abs(x["exchange"]-y["exchange"])
assert dv<=.03 and de<=.03,(dv,de)
print("B5_G_REFINEMENT_PASS="+json.dumps(dict(max_velocity_delta=dv,exchange_delta=de),sort_keys=True))
