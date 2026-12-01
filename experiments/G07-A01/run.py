import json,math,platform,importlib.metadata as md
from pathlib import Path
import numpy as np
import mujoco as mj
import compiler as c
def cross(a,b):return float(a[0]*b[1]-a[1]*b[0])
def inertia(m,d,b):return float(np.sum(d.ximat[b].reshape(3,3)[2]**2*m.body_inertia[b]))
def snap(m,d,nodes,groups,es):
    g=[]
    for i,ids in enumerate(groups):
        b=i+1;v=d.qvel[3*i:3*i+2].copy();w=float(d.qvel[3*i+2]);C=d.xipos[b,:2].copy();M=float(m.body_mass[b]);I=inertia(m,d,b);P=M*v
        g.append(dict(ids=ids,M=M,C=C.tolist(),I=I,v=v.tolist(),w=w,P=P.tolist(),L=cross(C,P)+I*w,K=.5*M*float(v@v)+.5*I*w*w))
    pos={a:d.geom_xpos[mj.mj_name2id(m,mj.mjtObj.mjOBJ_GEOM,'geom_'+a),:2].tolist() for a in sorted(nodes)}
    U=sum(.5*e['k']*(math.dist(pos[a],pos[b])-math.dist(nodes[a]['p'],nodes[b]['p']))**2 for (a,b),e in es.items() if e['kind']=='spring')
    return dict(groups=g,pos=pos,P=np.sum([x['P'] for x in g],axis=0).tolist(),L=sum(x['L'] for x in g),K=sum(x['K'] for x in g),U=U,time=float(d.time),contacts=int(d.ncon))
def valid(id,graph):
    before=json.dumps(graph,sort_keys=True)
    m,d,nodes,groups,mapping,es=c.compile_graph(graph)
    initial=snap(m,d,nodes,groups,es)
    a,b=graph['pulse'];axis=np.array(nodes[b]['p'],dtype=float)-nodes[a]['p'];axis/=np.linalg.norm(axis)
    J=np.zeros((len(groups),3))
    for n,force in ((a,-axis),(b,axis)):
        i=mapping[n];J[i,:2]+=force;J[i,2]+=cross(np.array(nodes[n]['p'])-d.xipos[i+1,:2],force)
    for i in range(len(groups)):
        d.qvel[3*i:3*i+2]=J[i,:2]/m.body_mass[i+1];d.qvel[3*i+2]=J[i,2]/inertia(m,d,i+1)
    mj.mj_forward(m,d);post=snap(m,d,nodes,groups,es);K0=post['K']
    maxE=maxP=maxL=0.;contacts=0
    for _ in range(100):
        mj.mj_step(m,d);mj.mj_forward(m,d);z=snap(m,d,nodes,groups,es)
        maxE=max(maxE,abs(z['K']+z['U']-K0));maxP=max(maxP,math.hypot(*z['P']));maxL=max(maxL,abs(z['L']));contacts+=z['contacts']
    return dict(id=id,valid=True,unchanged=before==json.dumps(graph,sort_keys=True),nq=int(m.nq),nv=int(m.nv),ntendon=int(m.ntendon),initial=initial,post=post,end=z,maximum=dict(E=maxE,P=maxP,L=maxL),contacts_after=contacts,pulse=[a,b])
def invalid(id,graph):
    before=json.dumps(graph,sort_keys=True);count=c.compile_count
    try:c.compile_graph(graph);reason='accepted'
    except c.Invalid as e:reason=str(e)
    return dict(id=id,valid=False,reason=reason,compiles=c.compile_count-count,unchanged=before==json.dumps(graph,sort_keys=True))
def main():
    print(json.dumps(dict(meta=dict(core=md.version('mujoco-core'),numpy=np.__version__,python=platform.python_version())),sort_keys=True))
    cfg=json.loads(Path(__file__).with_name('config.json').read_text())
    for x in cfg['valid']:print(json.dumps(valid(x['id'],x['graph']),sort_keys=True,allow_nan=False))
    for x in cfg['invalid']:print(json.dumps(invalid(x['id'],x['graph']),sort_keys=True))
if __name__=='__main__':main()
