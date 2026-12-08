"""Bounded experimental live stepping, no policy or automatic command.

Only the instrumentation callback receives native transaction data. This is
an API discipline within an isolated Python process, not a security sandbox.
"""
from body_contract import require

PUBLIC={"range_m","velocity_body_m_s","reserve_J"}

def public_only(value):
    require(type(value)==dict and set(value)==PUBLIC,"public observation fields")
    return value

def bounded_callbacks(joint,horizon_s,instrument):
    require(type(horizon_s) in (float,int) and horizon_s in (.06,joint.ops["end_s"]),"horizon")
    end=round(horizon_s/joint.dt)
    require(joint.s.step==0 and end>0,"initial cursor")
    def observe():
        return public_only(joint.observe_public())
    def submit(request):
        return joint.submit_command(request)
    def step():
        require(joint.s.step<end,"admitted horizon")
        old=joint.s.step
        row=joint.advance_transaction()
        require(joint.s.step==old+1 and row["record"]["native"]["step"]==old+1,"single step")
        instrument(row)
        return observe()
    return observe,submit,step
