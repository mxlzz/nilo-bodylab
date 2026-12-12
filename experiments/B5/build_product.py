"""Product bundle v2; reuse untouched baseline packer and its manifest verifier."""
import build_bundle as b
from pathlib import Path
import sys
b.FILES=b.FILES+("reference/population.py","reference/session.py","reference/example_candidate.json","reference/example_population.json")
if __name__=="__main__":
    if sys.argv[1]=="build":b.build(Path(sys.argv[2]))
    elif sys.argv[1]=="verify":b.verify(Path(sys.argv[2]))
    else:raise ValueError("mode")
