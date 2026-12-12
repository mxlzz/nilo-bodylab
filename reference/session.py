"""Versioned trusted host facade over explicit BodyLab profiles, no controller policy."""
from body import need
from community import Community
from population import Population
API_VERSION="bodylab.session/1"
PROFILES={"community":Community,"population":Population}
class Session:
    def __init__(self,profile,config,wear=False):
        need(type(profile)==str and profile in PROFILES,"unknown profile")
        self.profile=profile;self._runtime=PROFILES[profile](config,wear)
        self._owners=frozenset(b["owner"] for b in config["instances"])
    @property
    def cursor(self):return self._runtime.cursor
    def observe(self,owner):
        need(type(owner)==str and owner in self._owners,"observation owner")
        return self._runtime.observe(owner)
    def receipt(self,owner):
        need(type(owner)==str and owner in self._owners,"receipt owner")
        return self._runtime.action_status[owner] if self.profile=="community" else None
    def advance(self,commands=None):
        self._runtime.advance(commands)
        return self.cursor
    def checkpoint(self):return self._runtime.checkpoint()
    @classmethod
    def restore(cls,profile,config,checkpoint,expected_cursor,wear=False):
        need(type(profile)==str and profile in PROFILES,"unknown profile")
        s=cls.__new__(cls);s.profile=profile;s._owners=frozenset(b["owner"] for b in config["instances"])
        s._runtime=PROFILES[profile].restore(config,checkpoint,expected_cursor,wear)
        return s
