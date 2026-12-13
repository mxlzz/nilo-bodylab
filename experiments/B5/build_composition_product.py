"""Deterministic source bundle v4, extending unchanged v3."""
import build_lifecycle_product as product
from pathlib import Path
import sys
b=product.b
b.FILES=b.FILES+("reference/composition_population.py","reference/session_composition.py","reference/COMPOSITION.md")
if __name__=="__main__":
    if sys.argv[1]=="build":b.build(Path(sys.argv[2]))
    elif sys.argv[1]=="verify":b.verify(Path(sys.argv[2]))
    else:raise ValueError("mode")
