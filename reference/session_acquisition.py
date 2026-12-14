"""Explicit trusted host facade over four unchanged bounded profiles."""
from types import MappingProxyType
from body import need
from session_lifecycle import LifecycleSession
from composition_population import CompositionPopulation
from interaction_population import InteractionPopulation
from general_population import GeneralPopulation

from acquisition_population import AcquisitionPopulation

API_VERSION="bodylab.session/5"
PROFILES=MappingProxyType(dict(composition=CompositionPopulation,
                               interaction=InteractionPopulation,
                               general=GeneralPopulation,
                               acquisition=AcquisitionPopulation))

def runtime(profile):
    need(type(profile)==str and profile in PROFILES,"unknown profile")
    return PROFILES[profile]

class AcquisitionSession(LifecycleSession):
    def __init__(self,profile,config,wear=False):
        self.profile=profile
        self._runtime=runtime(profile)(config,wear)
        self._owners=frozenset(b["owner"] for b in config["instances"])

    def advance(self,commands=None,*,environment=None):
        self._runtime.advance(commands,environment)
        return self.cursor

    @classmethod
    def restore(cls,profile,config,checkpoint,expected_cursor,wear=False):
        s=cls.__new__(cls)
        s.profile=profile
        s._runtime=runtime(profile).restore(config,checkpoint,expected_cursor,wear)
        s._owners=frozenset(b["owner"] for b in config["instances"])
        return s
