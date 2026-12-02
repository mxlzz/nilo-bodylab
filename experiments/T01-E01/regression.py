"""No-option subclass regression using the frozen drivers and explicit subclass readback."""
import importlib.util,json,sys
from pathlib import Path
from fracture import Scene,canon
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
def main():
    name=sys.argv[1]
    if name not in ("T01-C01","T01-D01"):raise ValueError("driver")
    folder=ROOT/name
    spec=importlib.util.spec_from_file_location("frozen_driver",folder/"run.py")
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.Scene=Scene
    for i,c in enumerate(json.loads((folder/"config.json").read_text())):
        for dt in (.001,.0005):
            r=m.case(c,i,dt)
            s=Scene.restore(c,dt,r["checkpoint"],round((.04 if name=="T01-C01" else .5)/dt))
            if s.record()!=r["checkpoint"]["payload"]["record"]:raise ValueError("subclass readback differs")
            print(canon(r).decode(),flush=True)
if __name__=="__main__":main()
