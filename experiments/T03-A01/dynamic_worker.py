"""Isolated catalog native run/restore worker; no historical data imports."""
import json,sys
from pathlib import Path
from trajectory_io import trace
ROOT=Path(__file__).resolve().parents[1]
def main():
    q=json.load(sys.stdin);p=q["profile"]
    if p not in ("B01","C01"):raise ValueError("profile")
    mode=q["mode"]
    fields={"profile","description","mode","cut"}|({"checkpoint"} if mode=="restore" else set())
    if mode not in ("run","restore") or set(q)!=fields:raise ValueError("worker fields")
    adapter=ROOT/("T02-"+p);native=ROOT/("T01-K01-native" if p=="B01" else "T02-C01")
    sys.path.insert(0,str(adapter))
    import constructor,bindings,driver,checkpoint,scene,transactions
    for module,folder in ((constructor,adapter),(bindings,native),(driver,native),(checkpoint,native),(scene,native),(transactions,native)):
        assert Path(module.__file__).resolve().parent==folder.resolve(),"module origin"
    from transactions import Scene
    d=q["description"];before=constructor.canonical(d);inp,dt,ops=constructor.convert(d)
    assert not {"reference","preflight","run_dynamic","evaluate_dynamic"}.intersection(sys.modules)
    count=Scene.compile_count;cut=q["cut"]
    try:
        if mode=="restore":j=checkpoint.Joint.restore(inp,dt,ops,q["checkpoint"],cut)
        else:j=constructor.build(d)
    except ValueError as e:
        print(json.dumps(dict(accepted=False,reason=str(e),allocations=Scene.compile_count-count),sort_keys=True))
        return
    assert constructor.canonical(d)==before and Scene.compile_count>count
    assert j.s.step==(cut if mode=="restore" else 0)
    if mode=="restore":assert checkpoint.exact(j.checkpoint(),q["checkpoint"])
    result=trace(j,Path(sys.argv[1]),constructor.canonical,start=cut if mode=="restore" else 0,cut=cut if mode=="run" else None)
    print(json.dumps(dict(accepted=True,allocations=Scene.compile_count-count,result=result),sort_keys=True))
if __name__=="__main__":main()
