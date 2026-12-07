"""C3 evaluator baseline; original Joint from frozen direct mapping."""
import json,sys
from pathlib import Path
from trajectory_io import trace
ROOT=Path(__file__).resolve().parents[1]
def main():
    q=json.load(sys.stdin);p=q["profile"]
    assert p in ("B01","C01")
    folder=ROOT/("T01-K01-native" if p=="B01" else "T02-C01")
    sys.path.insert(0,str(folder))
    from checkpoint import Joint
    from scene import canon
    from transactions import Scene
    count=Scene.compile_count
    j=Joint(q["input"],q["dt"],q["operations"])
    assert j.s.step==0 and Scene.compile_count>count
    info=trace(j,Path(sys.argv[1]),canon,cut=q["cut"])
    print(json.dumps(dict(accepted=True,allocations=Scene.compile_count-count,result=info),sort_keys=True))
if __name__=="__main__":main()
