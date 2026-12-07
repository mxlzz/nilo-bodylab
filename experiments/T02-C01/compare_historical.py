"""Archived B01 direct comparison, streaming offline, no simulator imports."""
import sys,importlib.util,json
from pathlib import Path
from evaluate_dynamic import manifest,compare_pair,check
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("b01_archive",ROOT/"T02-B01/verify_full_stored.py")
archive=importlib.util.module_from_spec(spec);spec.loader.exec_module(archive)
def main(raw,dt,target,indices=None):
    archive.main(ROOT.parent/"results/T02-B01/full"/("coarse" if dt==.001 else "fine"),target)
    selected=[r for r in manifest() if r["dt"]==dt and r["name"].startswith("direct-") and (indices is None or r["index"] in indices)]
    check(len(selected)==(4 if indices is None else 1),"historical direct coverage")
    for r in selected:compare_pair(raw/f"row-{r['index']:02d}",target/"raw"/f"row-{r['baseline_index']:02d}",False)
    print("HISTORICAL_DIRECT="+json.dumps(dict(dt=dt,rows=[r["index"] for r in selected],pass_all=True),sort_keys=True),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]),float(sys.argv[2]),Path(sys.argv[3]),[int(i) for i in sys.argv[4:]] or None)
