"""Compare stored coarse/fine independent verdicts under B5-R frozen refinement contract."""
import json,sys
from pathlib import Path
def load(p):return json.loads((Path(p)/"verdict.json").read_text())
a,b=map(load,sys.argv[1:3])
assert a["pass_all"] and b["pass_all"] and a["steps"]==879 and b["steps"]==1758
assert a["negative_count"]==b["negative_count"]==20
assert set(a["cases"])==set(b["cases"])
max_pos=max_vel=max_work=max_gap=0.
for name,c in a["cases"].items():
    d=b["cases"][name]
    for k in ("paid","stock","E","Q","reasons","reactions"):assert c[k]==d[k],(name,k)
    assert len(c["renewals"])==len(d["renewals"])
    for x,y in zip(c["renewals"],d["renewals"]):
        max_gap=max(max_gap,abs(x-y));assert abs(x-y)<=1e-12
    for x,y in zip(c["velocity"],d["velocity"]):
        max_vel=max(max_vel,abs(x-y));assert abs(x-y)<=1e-9
    for x,y in zip(c["position"],d["position"]):
        max_pos=max(max_pos,abs(x-y));assert abs(x-y)<=.00061
    for k in ("heat","external","impulse"):
        max_work=max(max_work,abs(c[k]-d[k]));assert abs(c[k]-d[k])<=1e-9
r=dict(pass_all=True,steps=a["steps"]+b["steps"],max_position_delta_m=max_pos,max_velocity_delta_m_s=max_vel,max_ledger_delta_SI=max_work,max_renewal_gap_delta_m=max_gap)
print("B5_R_REFINEMENT="+json.dumps(r,sort_keys=True,separators=(",",":")),flush=True)
if len(sys.argv)>3:Path(sys.argv[3]).write_text(json.dumps(r,sort_keys=True,separators=(",",":")))
