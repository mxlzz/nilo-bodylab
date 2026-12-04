import json,copy,sys
import mujoco as mj
import adapter as a
from fixtures import VALID,permute,invalid
def canon(d):return json.dumps(d,sort_keys=True,separators=(",",":"),allow_nan=True)
def native(m,d,prefix):
    z=a.v.ref.snap(m,d);b=z["bodies"][0]
    return dict(M=b["M"],C=b["C"],I=b["I"],V=b["V"],angle=b["angle"],w=b["w"],pos={n.removeprefix(prefix):p for n,p in z["pos"].items() if n!="donor"},dofs=int(m.body_dofnum[1]),tendons=int(m.ntendon),clock=z["t"])
def valid(id,variant,d):
    old=canon(d);c,m,data,s=a.construct(d)
    r=s.record()
    return dict(id=id,variant=variant,unchanged=canon(d)==old,canonical=c,roundtrip=a.normalize(json.loads(canon(c)))[0]==c,g07=native(m,data,"geom_"),scene=native(s.m,s.d,""),topology=r["topology"],stores=r["states"],stock=r["stock"],donor=r["physical"]["pos"]["donor"],step=r["step"])
def reject(id,d):
    old=canon(d);count=a.g07.compile_count
    original=a.Scene
    called=[]
    def forbidden(*args,**kwargs):called.append(True);raise AssertionError("invalid scene construction")
    a.Scene=forbidden
    try:
        try:a.construct(d);why=None
        except ValueError as e:why=str(e)
    finally:a.Scene=original
    return dict(id=id,variant="invalid",reason=why,unchanged=canon(d)==old,g07_compile_delta=a.g07.compile_count-count,scene_calls=len(called))
for k,d in VALID.items():
    for v,x in (("original",d),("permuted",permute(d))):print(canon(valid(k,v,x)))
for k,d in invalid():print(canon(reject(k,d)))
