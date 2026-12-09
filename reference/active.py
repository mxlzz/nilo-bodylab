"""B1.1: bounded ideal contact impulse, no policy or schedule."""
import copy,math
from body import Body,legacy,need,canon
J=.1
J_ENV=.05
QUANTUM=.025
class ActiveBody(Body):
    def __init__(self,config,instrument=None):
        super().__init__(config,instrument);self._init_active()
    def _init_active(self):
        self._actuator_heat=0.;self._external_work=0.;self._external_impulse=0.;self._active_transition=False;self.action_status=None
    def checkpoint(self):
        need(not self._active_transition,"B1.1 active-state checkpoint unsupported; B1.2 required")
        return super().checkpoint()
    @classmethod
    def restore(cls,config,obj,expected_cursor,instrument=None):
        base=Body.restore(config,obj,expected_cursor,instrument)
        self=cls.__new__(cls);self.__dict__.update(base.__dict__);self._init_active();return self
    def _ledger(self):
        return dict(actuator_heat_J=self._actuator_heat,external_work_J=self._external_work,external_impulse_Ns=self._external_impulse)
    def advance(self,command=None):
        need(command is None or (type(command)==int and command in (0,1)),"invalid command")
        return self._step(command,False)
    def _step(self,command,external):
        s=self._scene;a=self._config["body"]["owner"];p=a+"P";i=s.idx[a];j=s.idx["donor"]
        need(not any(s.d.qfrc_applied) and not any(s.d.xfrc_applied.flat),"unexpected force")
        event=None;force=[0.] * len(s.d.qfrc_applied);reason=None;pre=None
        if command==1 or external:
            pre=s.snap();reserve=s.states[a]["E"]
            if external:
                reason="accepted";force[3*j]=J_ENV/s.dt
            elif reserve<1:reason="reserve"
            elif not self.observe()["touch"][p] or math.dist([pre["pos"]["donor"][0]-pre["pos"][p][0],pre["pos"]["donor"][1]-pre["pos"][p][1]],[.5,0.])>1e-8 or abs(pre["bodies"][i]["angle"])>1e-8:
                reason="contact"
            else:
                reason="accepted";force[3*i]=-J/s.dt;force[3*j]=J/s.dt
                s.states[a]["E"]-=1
            if reason=="accepted":
                self._active_transition=True
                s.d.qfrc_applied[:]=force
                try:s.advance()
                finally:
                    s.d.qfrc_applied[:]=0.;legacy.mj.mj_forward(s.m,s.d)
                post=s.snap()
                work=sum(force[3*k]*s.dt*(pre["bodies"][k]["V"][0]+post["bodies"][k]["V"][0])/2 for k in (i,j))
                need(math.isfinite(work) and abs(post["K"]-pre["K"]-work)<=1e-9,"impulse work balance")
                if external:
                    self._external_work+=work;self._external_impulse+=J_ENV
                else:
                    need(0<=work<=QUANTUM,"actuator energy")
                    self._actuator_heat+=QUANTUM-work
            else:
                s.advance();post=s.snap();work=0.
            event=dict(kind="perturb" if external else "push",reason=reason,pre=pre,post=post,reserve_pre=reserve,reserve_post=s.states[a]["E"],force_N=force,work_J=work)
        else:s.advance()
        self.action_status=reason if command==1 else None
        round_event=None
        if s.step%round(.02/s.dt)==0:
            before=dict(states=copy.deepcopy(s.states),stock=copy.deepcopy(s.stock));events=s.react()
            round_event=dict(pre=before,events=events,post=dict(states=copy.deepcopy(s.states),stock=copy.deepcopy(s.stock)))
        public=self.observe()
        if self._instrument is not None:
            self._instrument(dict(record=s.record(),public=copy.deepcopy(public),physiology=round_event,action=event,ledger=self._ledger(),boundary_force_N=s.d.qfrc_applied.tolist(),boundary_cartesian_N=s.d.xfrc_applied.tolist()))
        return public
def perturb_donor(body):
    """Environment-side experimental interface, not a body action or observation."""
    need(type(body)==ActiveBody,"active body required")
    return body._step(None,True)
