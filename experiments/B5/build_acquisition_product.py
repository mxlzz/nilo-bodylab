"""Deterministic additive source bundle with acquisition; prior builders unchanged."""
import build_general_product as product
from pathlib import Path
import sys
b=product.b
b.FILES=b.FILES+("reference/acquisition_population.py",
                 "reference/session_acquisition.py","reference/ACQUISITION.md")
if __name__=="__main__":
    if sys.argv[1]=="build":b.build(Path(sys.argv[2]))
    elif sys.argv[1]=="verify":b.verify(Path(sys.argv[2]))
    else:raise ValueError("mode")
