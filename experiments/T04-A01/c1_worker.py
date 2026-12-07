"""Isolated C1 preflight: only caller-provided contract, never fixtures."""
import json,sys
from pathlib import Path
from body_contract import Templates,decode,canon,preflight
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"T02-B01"))
import constructor
from transactions import Scene
def main():
    before=Scene.compile_count
    q=None;store=None;fp=None
    try:
        q=decode(sys.stdin.buffer.read());original=canon(q)
        if type(q)!=dict or set(q)!={"templates","instances","scene"}:raise ValueError("request fields")
        store=Templates(q["templates"]);fp=store.fingerprint()
        result=preflight(store,q["instances"],q["scene"])
        assert canon(q)==original and store.fingerprint()==fp
        out=dict(accepted=True,result=result)
        # Alias test: modifying caller data and returned copies cannot alter store
        # or a previously composed result. A fresh projection must be exact.
        first=canon(result);key=q["instances"][0]["template"]
        q["templates"][key]["nodes"][0]["p_m"][0]=123
        temp=store.get(key);temp["nodes"][0]["p_m"][0]=456
        assert store.fingerprint()==fp and canon(result)==first
        again=preflight(store,q["instances"],q["scene"])
        assert canon(again)==first
        out["alias_isolated"]=True
    except ValueError as e:
        if q is not None:assert canon(q)==original
        if store is not None:assert store.fingerprint()==fp
        out=dict(accepted=False,reason=str(e),unchanged=True)
    out["allocations"]=Scene.compile_count-before
    assert out["allocations"]==0
    assert not {"reference","preflight","run_dynamic","evaluate_c1"}.intersection(sys.modules)
    sys.stdout.buffer.write(canon(out))
if __name__=="__main__":main()
