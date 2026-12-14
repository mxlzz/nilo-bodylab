"""Deterministic additive source bundle with viability; prior builders unchanged."""
import build_acquisition_product as product
from pathlib import Path
import sys
b=product.b
b.FILES=b.FILES+("reference/viability_population.py",
                 "reference/session_viability.py","reference/VIABILITY.md")
if __name__=="__main__":
    if sys.argv[1]=="build":b.build(Path(sys.argv[2]))
    elif sys.argv[1]=="verify":b.verify(Path(sys.argv[2]))
    else:raise ValueError("mode")
