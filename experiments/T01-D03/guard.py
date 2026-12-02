import importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sp=importlib.util.spec_from_file_location("diagnostic",ROOT/"T01-D02/evaluate.py");d=importlib.util.module_from_spec(sp);sp.loader.exec_module(d)
def main():
    original,ok1=d.archived("T01-C01");_,ok2=d.archived("T01-D01")
    names=["before-original","before-subclass","after-original","after-subclass"]
    diffs={n:d.compare(original,Path(n+".jsonl").read_bytes()) for n in names}
    verdicts={n:json.loads(Path(n+"-verdict.json").read_text()) for n in ("original","subclass")}
    caps=all(float(Path(n+".time").read_text().split()[0])<=30 and int(Path(n+".time").read_text().split()[1])<=262144 for n in names)
    C=dict(archive_integrity=ok1 and ok2,exact_all=all(x["byte_equal"] and x["count"]==0 for x in diffs.values()),frozen_regression=all(v["pass_all"] for v in verdicts.values()),caps=caps)
    print("GUARD="+json.dumps(dict(criteria=C,pass_all=all(C.values()),diffs=diffs,verdicts={n:v["criteria"] for n,v in verdicts.items()}),sort_keys=True))
    return 0 if all(C.values()) else 1
if __name__=="__main__":sys.exit(main())
