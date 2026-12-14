"""Explicit trusted host facade over six unchanged bounded profiles."""
from types import MappingProxyType
from body import need
from session_lifecycle import LifecycleSession
from composition_population import CompositionPopulation
from interaction_population import InteractionPopulation
from general_population import GeneralPopulation

from acquisition_population import AcquisitionPopulation
from viability_population import ViabilityPopulation

from combined_maintenance_population import CombinedMaintenancePopulation

API_VERSION="bodylab.session/7"
PROFILES=MappingProxyType(dict(composition=CompositionPopulation,
                               interaction=InteractionPopulation,
                               general=GeneralPopulation,
                               acquisition=AcquisitionPopulation,
                               viability=ViabilityPopulation, **{"combined-maintenance":CombinedMaintenancePopulation}))

def runtime(profile):
    need(type(profile)==str and profile in PROFILES,"unknown profile")
    return PROFILES[profile]

class CombinedMaintenanceSession(LifecycleSession):
    def __init__(self,profile,config,wear=False):
        self.profile=profile
        self._runtime=runtime(profile)(config,wear)
        self._owners=frozenset(b["owner"] for b in (config["base"] if profile in ("viability","combined-maintenance") else config)["instances"])

    def advance(self,commands=None,*,environment=None):
        self._runtime.advance(commands,environment)
        return self.cursor

    @classmethod
    def restore(cls,profile,config,checkpoint,expected_cursor,wear=False):
        s=cls.__new__(cls)
        s.profile=profile
        s._runtime=runtime(profile).restore(config,checkpoint,expected_cursor,wear)
        s._owners=frozenset(b["owner"] for b in (config["base"] if profile in ("viability","combined-maintenance") else config)["instances"])
        return s
