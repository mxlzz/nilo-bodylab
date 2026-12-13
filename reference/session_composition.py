"""Trusted host facade, explicit composition profile; no controller policy."""
from body import need
from session_lifecycle import LifecycleSession
from composition_population import CompositionPopulation
API_VERSION="bodylab.session/3"

class CompositionSession(LifecycleSession):
    def __init__(self,profile,config,wear=False):
        need(type(profile)==str and profile=="composition","unknown profile")
        self.profile=profile
        self._runtime=CompositionPopulation(config,wear)
        self._owners=frozenset(b["owner"] for b in config["instances"])
    def advance(self,commands=None,*,environment=None):
        self._runtime.advance(commands,environment)
        return self.cursor
    @classmethod
    def restore(cls,profile,config,checkpoint,expected_cursor,wear=False):
        need(type(profile)==str and profile=="composition","unknown profile")
        s=cls.__new__(cls)
        s.profile=profile
        s._runtime=CompositionPopulation.restore(config,checkpoint,expected_cursor,wear)
        s._owners=frozenset(b["owner"] for b in config["instances"])
        return s
