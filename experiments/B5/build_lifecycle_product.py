"""Deterministic source package v3; retain old product files unchanged."""
import build_product as product
from pathlib import Path
import sys
b=product.b
b.FILES=b.FILES+("reference/dynamic_population.py","reference/lifecycle_population.py","reference/lifecycle_optimized.py","reference/session_lifecycle.py","reference/example_lifecycle.json","reference/LIFECYCLE.md")
if __name__=="__main__":
    if sys.argv[1]=="build":b.build(Path(sys.argv[2]))
    elif sys.argv[1]=="verify":b.verify(Path(sys.argv[2]))
    else:raise ValueError("mode")
