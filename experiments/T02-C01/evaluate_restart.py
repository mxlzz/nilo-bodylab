"""C01 persistence verification extends exact K01 checker with three B mutations."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
from evaluate_persistence import check_row,check
# Use B01 frozen manifest loader from independent evaluator, not native preflight.
from evaluate_dynamic import manifest
def main(raw,replay,dt,indices=None):
    rows=[r for r in manifest() if r["dt"]==dt and (indices is None or r["index"] in indices)]
    check(len(rows)==(8 if indices is None else len(indices)),"coverage")
    want={f"row-{r['index']:02d}" for r in rows}
    check({p.name for p in raw.iterdir()}==want=={p.name for p in replay.iterdir()},"batch coverage")
    result=[check_row(r,r["index"],raw/f"row-{r['index']:02d}",replay/f"row-{r['index']:02d}") for r in rows]
    print("PERSISTENCE_VERDICT="+json.dumps(dict(dt=dt,rows=result,cuts=sum(r["cuts"] for r in result),negative_count=sum(r["negative_count"] for r in result),C4=True,replay_exact=True),sort_keys=True,separators=(",",":")),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]),Path(sys.argv[2]),float(sys.argv[3]),[int(i) for i in sys.argv[4:]] or None)
