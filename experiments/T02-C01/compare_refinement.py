"""Cross-dt verdict comparison; no native imports."""
import json,sys
from pathlib import Path
def read(p):
    lines=[x.split("PHYSICAL_VERDICT=",1)[1] for x in Path(p).read_text().splitlines() if x.startswith("PHYSICAL_VERDICT=")]
    assert len(lines)==1
    return json.loads(lines[0])
def main(a,b):
    x,y=read(a),read(b)
    assert x["dt"]==.001 and y["dt"]==.0005 and x["C3"] and y["C3"]
    coarse={r["name"]:r for r in x["rows"]};fine={r["name"]:r for r in y["rows"]}
    assert set(coarse)==set(fine) and len(coarse)==8
    out=[]
    for k,c in coarse.items():
        f=fine[k];assert c["C3"] and f["C3"] and f["max_prefix_residual"]<=(.75*c["max_prefix_residual"] if c["max_prefix_residual"] else 1e-8)
        assert c["terminal_round"]==f["terminal_round"] and c["final_B_E"]==f["final_B_E"] and c["reach"]==f["reach"]
        out.append(dict(name=k,coarse=c["max_prefix_residual"],fine=f["max_prefix_residual"],refinement=True,terminal=c["terminal_round"],final_B_E=c["final_B_E"]))
    print("REFINEMENT="+json.dumps(dict(pass_all=True,rows=out),sort_keys=True,separators=(",",":")))
if __name__=="__main__":main(*sys.argv[1:])
