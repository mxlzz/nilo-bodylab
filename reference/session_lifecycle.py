"""Explicit trusted lifecycle facade; Session/1 remains unchanged."""
from body import need
from session import Session
from lifecycle_optimized import OptimizedLifecyclePopulation
API_VERSION="bodylab.session/2"

class LifecycleSession(Session):
    def __init__(self,profile,config,wear=False):
        need(type(profile)==str and profile=="lifecycle","unknown profile")
        self.profile=profile
        self._runtime=OptimizedLifecyclePopulation(config,wear)
        self._owners=frozenset(b["owner"] for b in config["instances"])
    def receipt(self,owner):
        need(type(owner)==str and owner in self._owners,"receipt owner")
        return self._runtime.receipt(owner)
    @classmethod
    def restore(cls,profile,config,checkpoint,expected_cursor,wear=False):
        need(type(profile)==str and profile=="lifecycle","unknown profile")
        s=cls.__new__(cls)
        s.profile=profile
        s._runtime=OptimizedLifecyclePopulation.restore(config,checkpoint,expected_cursor,wear)
        s._owners=frozenset(b["owner"] for b in config["instances"])
        return s
