import json,math,platform,importlib.metadata as md
import numpy as np
import mujoco as mj
def build(kind,k,dt):
    def body(i,x,geoms):
        return f'<body name="b{i}" pos="{x} 0 0"><joint type="slide" axis="1 0 0"/>'+geoms+'</body>'
    def geom(i,x):
        return f'<geom name="g{i}" type="sphere" size="1" mass="1" pos="{x} 0 0"/>'
    if kind=='rigid':
        bodies=body(0,1,geom(0,-1)+geom(1,1)); tendon=''
    else:
        bodies=''.join(body(i,x,geom(i,0)+f'<site name="s{i}" pos="0 0 0" size=".01"/>') for i,x in enumerate((0,2)))
        tendon=f'<tendon><spatial name="link" stiffness="{k}" springlength="2" damping="0"><site site="s0"/><site site="s1"/></spatial></tendon>' if k else ''
    xml=f'<mujoco><compiler inertiafromgeom="true"/><option gravity="0 0 0" timestep="{dt}" integrator="Euler"/><worldbody>{bodies}</worldbody>{tendon}</mujoco>'
    m=mj.MjModel.from_xml_string(xml);d=mj.MjData(m)
    if kind not in ('rigid','rest'):d.qvel[:]=[-1,1]
    mj.mj_forward(m,d)
    return m,d
def measure(m,d,k,kind):
    x=d.geom_xpos[:,0].copy(); masses=m.body_mass[1:].copy()
    v=np.repeat(d.qvel[0],2) if kind=='rigid' else d.qvel.copy()
    f=np.zeros(2) if kind=='rigid' else d.qfrc_passive.copy()
    K=float(.5*np.sum(masses*d.qvel**2)); e=float(x[1]-x[0]-2)
    P=float(np.sum(masses*d.qvel)); C=float(np.sum(masses*d.xipos[1:,0])/sum(masses))
    return dict(t=float(d.time),x=x.tolist(),v=v.tolist(),f=f.tolist(),e=e,u=float(v[1]-v[0]),K=K,U=.5*k*e*e,P=P,C=C,m=float(sum(masses)),length=float(d.ten_length[0]) if m.ntendon else None,ncon=int(d.ncon))
def reference(t,k,kind):
    if kind in ('rigid','rest'):return 0.,0.
    if k==0:return 2*t,2.
    om=math.sqrt(2*k)
    return 2*math.sin(om*t)/om,2*math.cos(om*t)
def run(kind,k,dt):
    m,d=build(kind,k,dt)
    R=1. if kind=='nolink' else .75
    Q=1.25 if kind=='rigid' else 0. if kind=='nolink' else .25
    K0=0. if kind=='rest' else 1.
    n=round(.25/dt); cp={0,n//2,n}
    # coarse half-time is not on .125? n=250 ->125; fine n=500 ->250.
    maxima={key:0. for key in ('mass','com','P','e','u','force','length','energy')}
    checkpoints=[]; contacts_after=0
    for i in range(n+1):
        z=measure(m,d,k,kind); e,u=reference(i*dt,k,kind)
        vals=dict(mass=abs(z['m']-2),com=abs(z['C']-1),P=abs(z['P']),e=abs(z['e']-e),u=abs(z['u']-u),force=max(abs(z['f'][0]-k*e),abs(z['f'][1]+k*e)),length=abs(z['length']-2-z['e']) if z['length'] is not None else 0.,energy=abs(z['K']+z['U']+R+Q-1-K0))
        for key,val in vals.items():maxima[key]=max(maxima[key],val)
        if i in cp:checkpoints.append(z)
        if i>0:contacts_after+=z['ncon']
        if i<n:
            mj.mj_step(m,d);mj.mj_forward(m,d)
    return dict(id=kind,k=k,dt=dt,steps=n,R=R,Q=Q,K0=K0,checkpoints=checkpoints,maxima=maxima,contacts_after=contacts_after)
def main():
    print(json.dumps(dict(meta=dict(core=md.version('mujoco-core'),numpy=np.__version__,python=platform.python_version())),sort_keys=True))
    for kind,k in [('elastic2',2),('elastic8',8),('rigid',0),('nolink',0),('rest',8)]:
        for dt in (.001,.0005):print(json.dumps(run(kind,k,dt),sort_keys=True,allow_nan=False))
if __name__=='__main__':main()
