import json, math, importlib.metadata as md, platform
import numpy as np
import mujoco as mj

def center(p): return np.mean(p,axis=0)
def inertia(p): return .4*len(p)+float(np.sum((np.array(p)-center(p))**2))
def cross(a,b): return float(a[0]*b[1]-a[1]*b[0])
def build(groups,velocities):
    bodies=[]
    for i,p in enumerate(groups):
        c=center(p)
        geoms=''.join(f'<geom name="g{i}_{j}" type="sphere" size="1" mass="1" pos="{x-c[0]} {y-c[1]} 0"/>' for j,(x,y) in enumerate(p))
        bodies.append(f'<body name="b{i}" pos="{c[0]} {c[1]} 0"><joint type="slide" axis="1 0 0"/><joint type="slide" axis="0 1 0"/><joint type="hinge" axis="0 0 1"/>{geoms}</body>')
    xml='<mujoco><compiler inertiafromgeom="true"/><option gravity="0 0 0" timestep=".001" integrator="Euler"/><worldbody>'+''.join(bodies)+'</worldbody></mujoco>'
    m=mj.MjModel.from_xml_string(xml);d=mj.MjData(m)
    assert m.nv==m.nq==3*len(groups)
    d.qvel[:]=np.array(velocities).ravel()
    mj.mj_forward(m,d)
    return m,d
def snapshot(m,d):
    bodies=[]
    for b in range(1,m.nbody):
        k=(b-1)*3
        C=d.xipos[b,:2].copy(); v=d.qvel[k:k+2].copy(); w=float(d.qvel[k+2])
        mass=float(m.body_mass[b]); I=float(np.sum(d.ximat[b].reshape(3,3)[2]**2*m.body_inertia[b]))
        P=mass*v
        bodies.append(dict(m=mass,c=C.tolist(),I=I,v=v.tolist(),w=w,angle=float(d.qpos[k+2]),P=P.tolist(),L=I*w+cross(C,P),K=.5*mass*float(v@v)+.5*I*w*w))
    return dict(bodies=bodies,geoms=d.geom_xpos[:,:2].tolist(),contacts=int(d.ncon),time=float(d.time),P=np.sum([b['P'] for b in bodies],axis=0).tolist(),L=sum(b['L'] for b in bodies),K=sum(b['K'] for b in bodies))
def case(name,A,B,R=1.,available=True,rest=False):
    p=np.array(A+[B],float); vB=np.array([0.,0. if rest else 3.])
    m,d=build([A,[B]],[(0,0,0),(*vB,0)]); pre=snapshot(m,d)
    ds=[math.dist(a,B) for a in A]
    ok=available and R>=.25 and min(ds)>=2-1e-12 and any(abs(x-2)<=1e-12 for x in ds)
    out=dict(id=name,pre=pre,R0=R,accepted=ok,available=available)
    if not ok:
        return dict(out,post=snapshot(m,d),R1=R,Q=0.)
    c=center(p); I=inertia(p); P=vB; V=P/len(p); w=cross(np.array(B)-c,vB)/I
    nm,nd=build([p],[(*V,w)]); post=snapshot(nm,nd)
    Q=pre['K']-post['K']+.25
    xm,xd=build([p],[(0,0,0)]); naive=snapshot(xm,xd)
    for _ in range(100): mj.mj_step(nm,nd)
    mj.mj_forward(nm,nd)
    return dict(out,post=post,R1=R-.25,Q=Q,naive=naive,evolved=snapshot(nm,nd))
def main():
    print(json.dumps(dict(meta=dict(core=md.version('mujoco-core'),numpy=np.__version__,python=platform.python_version(),MjSpec=hasattr(mj,'MjSpec'),recompile=hasattr(getattr(mj,'MjSpec',None),'recompile'))),sort_keys=True))
    cases=[('pair',[(0,0)],(2,0)),('line',[(0,0),(-2,0)],(2,0)),('elbow',[(0,0),(0,2)],(2,0)),('rest',[(0,0)],(2,0),1,True,True),('remote',[(0,0)],(3,0)),('no-energy',[(0,0)],(2,0),0),('unavailable',[(0,0)],(2,0),1,False)]
    for args in cases: print(json.dumps(case(*args),sort_keys=True,allow_nan=False))
if __name__=='__main__': main()
