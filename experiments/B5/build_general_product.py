"""Deterministic additive source bundle v5; prior builders unchanged."""
import build_composition_product as product
from pathlib import Path
import sys
b=product.b
b.FILES=b.FILES+("reference/interaction_population.py",
                 "reference/general_population.py",
                 "reference/session_general.py","reference/GENERAL.md")
if __name__=="__main__":
    if sys.argv[1]=="build":b.build(Path(sys.argv[2]))
    elif sys.argv[1]=="verify":b.verify(Path(sys.argv[2]))
    else:raise ValueError("mode")
