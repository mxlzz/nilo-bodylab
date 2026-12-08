"""T04 restricted neutral initialization; reuse frozen K01 physics, not its constructor.

The legacy command in the compatibility input is validated but never dispatched.
This is an experimental adapter, not a security boundary or a general live API.
"""
import copy,sys
from pathlib import Path
from body_contract import Templates,preflight,require
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"T02-B01"))
import constructor
from driver import Joint,validate_operations,new_history
from transactions import Scene

def admission(request,owner,step,connected,connector_owned,reserve,actuator):
    """Pure decision; no changes to native state or inputs."""
    require(type(request)==dict and set(request)=={"owner","command"},"command fields")
    require(type(request["owner"])==str and request["owner"]==owner,"command owner")
    cmd=request["command"]
    require(type(cmd)==int and cmd in (0,1),"command domain")
    if cmd==0:return False
    require(step==0,"initial command window")
    require(actuator==dict(reason=None,command=0,debit=0,phase="settled",escrow=0.,heat=0.,work=0.),"actuator not neutral")
    require(connected and connector_owned,"connector unavailable")
    require(type(reserve)==int and reserve>=4,"pulse reserve")
    return True

class SeparatedJoint(Joint):
    def __init__(self,request):
        require(type(request)==dict and set(request)=={"templates","instances","scene"},"contract fields")
        store=Templates(request["templates"])
        result=preflight(store,request["instances"],request["scene"])
        inp,dt,ops=result["input"],result["dt"],result["operations"]
        self.ops=validate_operations(inp,dt,ops)
        self.input=copy.deepcopy(inp);self.dt=dt
        self.s=Scene(inp,dt);self.r=new_history();self.exchange=None
        self.obs0,self.ray0=self.s.observe(self.input["fixture"]["sensor"])
        self.a=dict(reason=None,command=0,debit=0,phase="settled",escrow=0.,heat=0.,work=0.)
        s=self.s
        self.initial_energy=.025*s.units()+s.snap()["K"]+s.mechanics()["U"]
        self.initial_momentum=dict(P=s.snap()["P"],L=s.snap()["L"])

    def observe_public(self):
        public,_=self.s.observe(self.input["fixture"]["sensor"])
        return copy.deepcopy(public)

    def submit_command(self,request):
        s=self.s;a=s.b["core_owner"]
        paid=admission(request,a,s.step,s.f["connected"],
                       s.owners[s.b["connector_member"]]==a,s.states[a]["E"],self.a)
        if not paid:return False
        s.states[a]["E"]-=4
        self.a=dict(reason=None,command=float(request["command"]),debit=4,phase="active",escrow=.1,heat=0.,work=0.)
        return True
