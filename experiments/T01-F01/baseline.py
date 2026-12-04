"""No-option subclass uses the exact original C01 methods and original child driver."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"T01-C01"))
import run as original
class NoOption(original.Scene):
    pass
original.Scene=NoOption
original.main()
