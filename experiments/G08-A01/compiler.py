import math,re
import numpy as np
import mujoco as mj
class Invalid(ValueError):pass
compile_count=0
def require(ok,why):
    if not ok:raise Invalid(why)
def positive(x):return type(x) in (int,float) and math.isfinite(x) and x>0
def validate(graph):
    nodes={}
    for n in graph['nodes']:
        id=n['id']
        require(isinstance(id,str) and re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*',id) is not None,'id')
        require(id not in nodes,'duplicate-id')
        require(positive(n['m']) and positive(n['r']) and len(n['p'])==2 and all(type(x) in (int,float) and math.isfinite(x) for x in n['p']),'node-value')
        nodes[id]=n
    require(bool(nodes),'empty')
    ids=sorted(nodes)
    for i,a in enumerate(ids):
        for b in ids[i+1:]:
            require(math.dist(nodes[a]['p'],nodes[b]['p'])>=nodes[a]['r']+nodes[b]['r']-1e-12,'overlap')
    es={}; adj={a:set() for a in ids}
    parent={a:a for a in ids}
    def root(a):
        while parent[a]!=a:a=parent[a]
        return a
    for e in graph['edges']:
        a,b=e['a'],e['b']; require(a in nodes and b in nodes and a!=b,'endpoint')
        a,b=sorted((a,b)); require((a,b) not in es,'duplicate-edge')
        kind=e['kind'];require(kind in ('rigid','spring'),'kind')
        require(kind!='spring' or positive(e.get('k')),'spring-k')
        require(abs(math.dist(nodes[a]['p'],nodes[b]['p'])-nodes[a]['r']-nodes[b]['r'])<=1e-12,'not-tangent')
        es[a,b]=e;adj[a].add(b);adj[b].add(a)
        if kind=='rigid':
            x,y=sorted((root(a),root(b)));parent[y]=x
    seen=set();todo=[ids[0]]
    while todo:
        a=todo.pop()
        if a not in seen:seen.add(a);todo.extend(adj[a]-seen)
    require(seen==set(ids),'disconnected')
    groups={}
    for a in ids:groups.setdefault(root(a),[]).append(a)
    groups=sorted(groups.values())
    for (a,b),e in es.items():require(e['kind']!='spring' or root(a)!=root(b),'spring-in-rigid')
    return nodes,es,groups
def compile_graph(graph,face):
    global compile_count
    nodes,es,groups=validate(graph)
    bodies=[];mapping={}
    for i,g in enumerate(groups):
        C=sum(nodes[a]['m']*np.array(nodes[a]['p']) for a in g)/sum(nodes[a]['m'] for a in g)
        parts=[]
        for a in g:
            mapping[a]=i;n=nodes[a];x,y=np.array(n['p'])-C
            parts.append(f'<geom name="geom_{a}" type="sphere" pos="{x} {y} 0" size="{n["r"]}" mass="{n["m"]}"/><site name="site_{a}" pos="{x} {y} 0" size=".01"/>')
        bodies.append(f'<body name="group_{i}" pos="{C[0]} {C[1]} 0"><joint type="slide" axis="1 0 0"/><joint type="slide" axis="0 1 0"/><joint type="hinge" axis="0 0 1"/>'+''.join(parts)+'</body>')
    tendons=[]
    for (a,b),e in sorted(es.items()):
        if e['kind']=='spring':
            L=math.dist(nodes[a]['p'],nodes[b]['p'])
            tendons.append(f'<spatial name="spring_{len(tendons)}" stiffness="{e["k"]}" springlength="{L}" damping="0"><site site="site_{a}"/><site site="site_{b}"/></spatial>')
    dock=f'<geom name="dock" type="box" pos="{face+.1} 0 0" size=".1 1 .5"/>'
    xml='<mujoco><compiler inertiafromgeom="true"/><option gravity="0 0 0" timestep=".001" integrator="Euler"/><worldbody>'+dock+''.join(bodies)+'</worldbody><tendon>'+''.join(tendons)+'</tendon></mujoco>'
    compile_count+=1
    m=mj.MjModel.from_xml_string(xml);d=mj.MjData(m);mj.mj_forward(m,d)
    return m,d,nodes,groups,mapping,es
