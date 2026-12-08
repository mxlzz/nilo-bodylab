"""Isolated C2 process: runtime reads caller input, never evidence."""
import copy,sys
from pathlib import Path
from body_contract import canon,decode
from separated_joint import SeparatedJoint,admission
from driver import Joint
from transactions import Scene

def capture(j):
    return dict(record=j.record(),input=copy.deepcopy(j.input),dt=j.dt,
                operations=copy.deepcopy(j.ops),initial_energy=j.initial_energy,
                initial_momentum=copy.deepcopy(j.initial_momentum),balance=j.balance(),
                obs0=copy.deepcopy(j.obs0),ray0=copy.deepcopy(j.ray0))

def observe(j):
    before=capture(j);public=j.observe_public();original=copy.deepcopy(public)
    public["reserve_J"]=-999;public["velocity_body_m_s"][0]=999
    public["extra"]="mutated"
    return dict(before=before,after=capture(j),public=original,reread=j.observe_public())

def command(j,request):
    before=capture(j);accepted=None;reason=None
    try:accepted=j.submit_command(request)
    except ValueError as e:reason=str(e)
    return dict(request=copy.deepcopy(request),before=before,after=capture(j),
                accepted=accepted,reason=reason)

def main(q):
    if q["mode"]=="baseline":
        inp,dt,ops=q["input"],q["dt"],q["operations"]
        native=Scene(inp,dt);pre=native.record();obs,ray=native.observe(inp["fixture"]["sensor"])
        j=Joint(inp,dt,ops)
        return dict(pre=pre,obs=obs,ray=ray,paid=capture(j),native_steps=0)
    if q["mode"]=="pure":
        out=[]
        for z in q["cases"]:
            original=canon(z);reason=None;accepted=None
            try:accepted=admission(**z)
            except ValueError as e:reason=str(e)
            out.append(dict(request=z,accepted=accepted,reason=reason,unchanged=canon(z)==original))
        return dict(pure=out,native_steps=0)
    assert q["mode"]=="successor"
    j=SeparatedJoint(q["contract"]);owner=j.s.b["core_owner"];passive=j.s.b["competitor"]
    neutral=capture(j);observation=observe(j)
    bad=[("bool",dict(owner=owner,command=True)),("fractional",dict(owner=owner,command=.5)),
         ("negative",dict(owner=owner,command=-1)),("above",dict(owner=owner,command=2)),
         ("unknown",dict(owner="UnknownOwner",command=1)),("passive",dict(owner=passive,command=1)),
         ("extra",dict(owner=owner,command=1,extra=0)),("missing",dict(owner=owner))]
    rejects={k:command(j,v) for k,v in bad}
    zero=command(j,dict(owner=owner,command=0))
    paid=command(j,dict(owner=owner,command=1));paid_obs=observe(j)
    rejects["duplicate"]=command(j,dict(owner=owner,command=1))
    late=None
    if q["late"]:
        k=SeparatedJoint(q["contract"]);row=k.advance_transaction()
        late=dict(row=row,rejection=command(k,dict(owner=owner,command=1)))
    return dict(neutral=neutral,observation=observation,rejects=rejects,zero=zero,
                paid=paid,paid_obs=paid_obs,late=late,native_steps=int(q["late"]))

if __name__=="__main__":
    q=decode(sys.stdin.buffer.read());out=main(q)
    assert not {"evaluate_c1","evaluate_c2"}.intersection(sys.modules)
    sys.stdout.buffer.write(canon(out))
