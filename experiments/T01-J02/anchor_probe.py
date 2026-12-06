"""Pinned native static diagnostic, not a growth trajectory."""
import json
from growth import mj,near
def create(offset):
    xml=f'<mujoco><compiler inertiafromgeom="true"/><option gravity="0 0 0"/><worldbody><body name="core"><joint type="slide" axis="0 1 0"/><geom type="sphere" size=".25" mass="1" pos="0 -.5 0"/><geom type="sphere" size=".25" mass="1"/><geom type="sphere" size=".25" mass="1" pos="0 .5 0"/><site name="core_site" pos="0 {offset} 0" size=".01"/></body><body name="sat" pos="0 -1.17 0"><joint type="slide" axis="0 1 0"/><geom type="sphere" size=".25" mass="1"/><site name="sat_site" size=".01"/></body></worldbody><tendon><spatial name="link" stiffness="4" springlength=".85" damping="0"><site site="core_site"/><site site="sat_site"/></spatial></tendon></mujoco>'
    m=mj.MjModel.from_xml_string(xml);d=mj.MjData(m);mj.mj_forward(m,d);return m,d
def read(m,d):
    return dict(site=d.site_xpos[0].tolist(),offset=m.site_pos[0].tolist(),sameframe=int(m.site_sameframe[0]) if hasattr(m,"site_sameframe") else None,length=float(d.ten_length[0]),rest=m.tendon_lengthspring[0].tolist(),passive=d.qfrc_passive.tolist())
m,d=create(0.);initial=read(m,d);m.site_pos[0]=[0.,-.25,0.];mj.mj_forward(m,d);legacy=read(m,d)
m,d=create(-.25);compiled=read(m,d)
print("ANCHOR_DIAGNOSTIC="+json.dumps(dict(initial=initial,legacy=legacy,compiled=compiled,legacy_mismatch=not near(legacy["site"],[0,-.25,0])),sort_keys=True),flush=True)
assert near(compiled["site"],[0,-.25,0]) and near(compiled["length"],.92) and near(compiled["rest"],[.85,.85]) and near(compiled["passive"],[-.28,.28],1e-8)
