"""Native step-zero worker. Receives only a literal description and profile."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    q=json.load(sys.stdin)
    if set(q)!={"profile","description"} or q["profile"] not in ("B01","C01"):raise ValueError("worker request")
    p=q["profile"];adapter=ROOT/("T02-"+p);native=ROOT/("T01-K01-native" if p=="B01" else "T02-C01")
    sys.path.insert(0,str(adapter))
    import constructor,bindings,driver,checkpoint,scene,transactions
    for module,folder in ((constructor,adapter),(bindings,native),(driver,native),(checkpoint,native),(scene,native),(transactions,native)):
        if Path(module.__file__).resolve().parent!=folder.resolve():raise AssertionError("wrong module origin "+module.__name__)
    from transactions import Scene
    d=q["description"];before=constructor.canonical(d)
    inp,dt,ops=constructor.convert(d)
    count=Scene.compile_count
    j=constructor.build(d)
    if Scene.compile_count<=count or j.s.step!=0 or j.s.d.time!=0 or constructor.canonical(d)!=before:raise AssertionError("initial allocation/clock/mutation")
    forbidden={"reference","evaluate_dynamic","preflight","run_dynamic"}
    if forbidden.intersection(sys.modules):raise AssertionError("historical harness import")
    out=dict(input=inp,dt=dt,operations=ops,initial=dict(record=j.record(),observation=dict(public=j.obs0,private=j.ray0)),allocations=Scene.compile_count-count,modules={m.__name__:str(Path(m.__file__).resolve().relative_to(ROOT)) for m in (constructor,bindings,driver,checkpoint,scene,transactions)})
    sys.stdout.buffer.write(constructor.canonical(out))
if __name__=="__main__":main()
