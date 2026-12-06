"""Frozen parent regression witness; no J03 treatment trajectory is run here."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
def main():
    mode=sys.argv[1]
    if mode=="--archive":
        expected=json.loads((ROOT.parent/"results/T01-J02/R03-verdict.json").read_text())
        got=json.loads(Path(sys.argv[2]).read_text().strip().removeprefix("VERDICT="))
        assert got==expected
        print("J02_ARCHIVE_VERDICT_EXACT=true")
    elif mode=="--no-option":
        from composed import make_joint,canon
        sys.path.insert(0,str(ROOT/"T01-J02"))
        from checkpoint import Joint as Frozen
        from fixture import cases
        count=0
        for c,dt in cases():
            a,b=make_joint(c,dt),Frozen(c,dt)
            assert type(a) is Frozen and canon(a.record())==canon(b.record())
            for i in range(round(.24/dt)):
                assert canon(a.advance_transaction())==canon(b.advance_transaction())
                count+=1
            assert canon(a.record())==canon(b.record())
        assert count==6480
        print("J03_NO_OPTION_EXACT=true steps="+str(count))
    elif mode=="--final":
        got=json.loads(Path(sys.argv[2]).read_text())
        expected=json.loads((ROOT.parent/"results/T01-J02/original-regression.json").read_text())
        assert got==expected
        out=dict(frozen_regressions=True,no_option=True,archive_exact=True)
        Path("j03-regression.json").write_text(json.dumps(out,sort_keys=True)+"\n")
        print("J03_REGRESSION="+json.dumps(out,sort_keys=True))
    else:raise ValueError("unknown mode")
if __name__=="__main__":main()
