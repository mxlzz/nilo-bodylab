"""Evaluator baseline: direct historical input, no catalog code."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    q=json.load(sys.stdin);p=q["profile"]
    if p not in ("B01","C01"):raise ValueError("profile")
    folder=ROOT/("T01-K01-native" if p=="B01" else "T02-C01")
    sys.path.insert(0,str(folder))
    from checkpoint import Joint
    from scene import canon
    from transactions import Scene
    count=Scene.compile_count
    j=Joint(q["input"],q["dt"],q["operations"])
    assert j.s.step==0 and j.s.d.time==0 and Scene.compile_count>count
    sys.stdout.buffer.write(canon(dict(input=q["input"],dt=q["dt"],operations=q["operations"],initial=dict(record=j.record(),observation=dict(public=j.obs0,private=j.ray0)),allocations=Scene.compile_count-count)))
if __name__=="__main__":main()
