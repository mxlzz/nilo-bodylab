"""B5-E-O: scope reduced private witness to uninstrumented growth only."""
from pathlib import Path
from body import sha
from lifecycle_population import LifecyclePopulation
class OptimizedLifecyclePopulation(LifecyclePopulation):
    def _metadata(self):
        m=super()._metadata()
        m["sources"]["lifecycle_optimized.py"]=sha(Path(__file__).read_bytes())
        return m
    def record(self):
        if getattr(self,"_minimal_growth_record",False):
            return {"physical":self.snap()}
        return super().record()
    def _grow(self,r):
        if self._instrument is not None:
            return super()._grow(r)
        self._minimal_growth_record=True
        try:
            return super()._grow(r)
        finally:
            self._minimal_growth_record=False
