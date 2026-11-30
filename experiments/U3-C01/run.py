import argparse, hashlib, importlib.metadata, json, math, platform, resource, time
from pathlib import Path
import numpy as np
import mujoco as mj
from controller import choose
ROOT=Path(__file__).resolve().parent
cfg=json.loads((ROOT/"config.json").read_text())
r,cap,q,eta,basal,period=(cfg[k] for k in ("radius","capacity","q","eta","basal","period"))
sig=mj.mjtState.mjSTATE_INTEGRATION
axes=[np.array(v,dtype=float) for v in ((1,0,0),(0,1,0),(-1,0,0),(0,-1,0))]
keys={"rays","touch","touch_impulse_Ns","fuel_kg","velocity_body"}
pm,gg,rc=(cfg[k] for k in ("patch_mass","patch_gamma","repair_cost"))
def fract(L):return L["fract_debris"]+sum(L["ef"])+sum(L["new_ef"])
def port_fract(L):return L["port_fragE"]+sum(L["port_ef"])
def gamma(L,c):return [gg*c["grip"]*sum(L["active"])+cfg["growth_gain_Ns_per_m_per_kg"]*a for a in L["new_mass"]]
def snapshot(L,c):return dict(R=L["R"],P=L["P"],active=list(L["active"]),ef=list(L["ef"]),fract=fract(L),debris=L["debris"],gamma=gamma(L,c),X=L["X"],S=L["S"],Z=L["Z"],repair_energy=L["repair_energy"],new_mass=list(L["new_mass"]),new_ef=list(L["new_ef"]),H=list(L["H"]),growth_energy=L["growth_energy"],growth_mass=L["growth_mass"],Q=L["Q"],port_active=list(L["port_active"]),port_ef=list(L["port_ef"]),port_fragE=L["port_fragE"],port_debris=L["port_debris"],port_fract=port_fract(L),port_repE=L["port_repE"],port_repM=L["port_repM"],drive=L["drive"],Dflow=L["Dflow"],accepted=L["accepted"])
def build(c,dt):
    wall=""
    if c["wall"]:
        w=c["wall"]; wall=f'<geom name="{w["name"]}" type="box" pos="{w["face"]+.1} 0 0" size=".1 .6 .5"/>'
    xml=f'<mujoco><option timestep="{dt}" gravity="0 0 0" integrator="Euler" solver="Newton" iterations="100" tolerance="1e-12"/><default><geom condim="1" margin="0" gap="0" solref="{cfg["solref"]}" solimp="{cfg["solimp"]}"/></default><worldbody>{wall}<body name="body"><joint type="slide" axis="1 0 0" damping="0" armature="0" frictionloss="0"/><joint type="slide" axis="0 1 0" damping="0" armature="0" frictionloss="0"/><geom name="body" type="sphere" size="{r}" mass="{c["m"]}"/></body></worldbody></mujoco>'
    m=mj.MjModel.from_xml_string(xml); d=mj.MjData(m); mj.mj_forward(m,d)
    assert m.nq==m.nv==2 and abs(m.body_mass[1]-c["m"])<=1e-12
    ids={name:mj.mj_name2id(m,mj.mjtObj.mjOBJ_GEOM,name) for name in ("body","dock")}
    return m,d,ids
def init(c):
    return dict(port_active=[True]*len(c["port_mass"]),port_ef=[0.]*len(c["port_mass"]),port_fragE=0.,port_debris=0.,port_repE=0.,port_repM=0.,drive=c["drive_energy"],Dflow=0.,flow_err=0.,port_threshold_err=0.,new_mass=[0.,0.],new_ef=[0.,0.],H=[0.,0.],growth_energy=0.,growth_mass=0.,cap_steps=0,component_err=0.,active_g_min=0.,active=[True,True],ef=[0.,0.],fract_debris=0.,debris=0.,P=c["P"],repair_energy=0.,events=[],history_err=0.,R=c["R"],S=cap-c["R"],X=c["X"],Z=0.,Q=0.,D=0.,A=0.,Wplus=0.,Wsigned=0.,Wbody=0.,C=0.,B=0.,Mmiss=0.,Jsub=[0.,0.],Jwall=[0.,0.],Jenv_sub=[0.,0.],Jenv_wall=[0.,0.],pending=0.,prev_Jwall=0.,impulse_err=0.,accepted=0.,transfers=0,swap_err=0.,mass_err=0.,energy_err=0.,mechanical_err=0.,identity_err=0.,momentum_err=0.,reaction_err=0.,force_err=0.,minstock=0.,minpositive=0.,max_u=0.,max_pen=0.,max_speed=0.,max_force=0.,max_active_force=0.,onset=None,touch_steps=0,stall_steps=0,stall_work=0.,stall_D=0.,wall_no_contact_impulse=0.,initial_touch=False,empty_onset=None,empty_speed=None,empty_active_steps=0,traces=[],current=None,cmd={"u":[0.,0.],"exchange":False})
def state(m,d):
    a=np.empty(mj.mj_stateSize(m,sig)); mj.mj_getState(m,d,a,sig); return a
def touch_contacts(d,ids):
    return [k for k in d.contact[:d.ncon] if k.dist<=0 and ids["body"] in (k.geom1,k.geom2)]
def observe(m,d,ids,L,hit):
    x,y=d.qpos; p=np.array([x,y,0.]); rays=[]
    for a in axes:
        z=float(mj.mj_ray(m,d,p,a,None,True,1,None,None))
        dist=max(0.,z-r)
        rays.append(None if z<0 or dist>cfg["range"] else dist)
    obs={"rays":rays,"touch":bool(hit),"touch_impulse_Ns":float(L["pending"]),"fuel_kg":float(L["R"]),"velocity_body":d.qvel.tolist()}
    assert set(obs)==keys
    return json.loads(json.dumps(obs,allow_nan=False))
def port_geometry(d,ids,hit):
    points=[[float(k.pos[0]-d.qpos[0]),float(k.pos[1]-d.qpos[1])] for k in hit if ids["dock"]>=0 and ids["dock"] in (k.geom1,k.geom2)]
    eligible=math.hypot(*d.qvel)<=cfg["dock_speed"] and any(x>=.24 and abs(y)<=.025 for x,y in points)
    return points,eligible
def exchange(d,L,c,tick,request,eligible):
    n=len(c["port_mass"]);w=cfg["work_per_kg"];wear=c["port_wear"]
    if not request or not eligible:return [0.]*n
    before=np.r_[d.qpos.copy(),d.qvel.copy()]
    demands=[]
    for i,rate in enumerate(c["port_rate"]):
        if not L["port_active"][i]:demands.append(rate if c["decoupled"] else 0.)
        elif wear>0:demands.append(min(rate,max(0.,c["port_threshold"][i]-L["port_ef"][i])/(wear*w)))
        else:demands.append(rate)
    total=sum(demands);a=max(0.,min(total,L["X"],L["S"],L["drive"]/w))
    f=[a*j/total for j in demands] if total else [0.]*n
    u=sum(f);L["R"]+=u;L["S"]-=u;L["X"]-=u;L["Z"]+=u;L["drive"]-=w*u;L["accepted"]+=u
    if u>0:L["transfers"]+=1
    for i,fi in enumerate(f):
        e=wear*w*fi if L["port_active"][i] else 0.
        L["Dflow"]+=w*fi-e
        if L["port_active"][i]:
            L["port_ef"][i]+=e
            L["port_threshold_err"]=max(L["port_threshold_err"],L["port_ef"][i]-c["port_threshold"][i])
            if L["port_ef"][i]>=c["port_threshold"][i]-1e-12:
                L["port_fragE"]+=L["port_ef"][i];L["port_ef"][i]=0.;L["port_active"][i]=False;L["port_debris"]+=c["port_mass"][i]
                L["events"].append(dict(kind="port-fracture",slot=i,tick=tick,mass=c["port_mass"][i]))
    L["swap_err"]=max(L["swap_err"],float(np.max(np.abs(np.r_[d.qpos,d.qvel]-before))))
    return f
def command_program(c):
    return {k:c[k] for k in ("segments","exchange_at","controller")}
def subtract_fuel(L,e):
    dm=e/q
    L["R"]-=dm; L["S"]+=dm
def repair(d,L,c,cmd,tick):
    if not c["repair"] or (c["regulation"]=="scheduled" and tick not in c["repair_at"]) or all(L["active"]):return None
    old=snapshot(L,c); pos=np.r_[d.qpos.copy(),d.qvel.copy()]
    limits=[]
    if math.hypot(*cmd["u"])>0 or math.hypot(*d.qvel)>cfg["dock_speed"]:limits.append("motion")
    if L["P"]<pm-1e-12:limits.append("material")
    if q*L["R"]<rc-1e-12:limits.append("energy")
    why=limits[0] if limits else None
    if why:
        assert snapshot(L,c)==old
        e=dict(kind="reject",reason=why,limits=limits,tick=tick)
    else:
        k=L["active"].index(False);L["active"][k]=True;L["P"]-=pm
        assert L["ef"][k]==0
        subtract_fuel(L,rc);L["Q"]+=rc;L["repair_energy"]+=rc
        assert fract(L)==old["fract"] and L["debris"]==old["debris"]
        e=dict(kind="repair",slot=k,tick=tick,mass=pm,energy=rc)
    L["swap_err"]=max(L["swap_err"],float(np.max(np.abs(np.r_[d.qpos,d.qvel]-pos))))
    L["events"].append(e);return e
def repair_port(d,L,c,cmd,tick,slot=None):
    if slot is None:slot=next((p["slot"] for p in c["port_repair"] if p["tick"]==tick),None)
    if slot is None:return None
    if L["port_active"][slot]:return dict(kind="active",slot=slot,tick=tick)
    old=snapshot(L,c);pos=np.r_[d.qpos.copy(),d.qvel.copy()]
    mass=c["port_mass"][slot];cost=cfg["port_repair_J_per_kg"]*mass
    limits=[]
    if math.hypot(*cmd["u"])>0 or math.hypot(*d.qvel)>cfg["dock_speed"]:limits.append("motion")
    if L["P"]<mass-1e-12:limits.append("material")
    if q*L["R"]<cost-1e-12:limits.append("energy")
    if limits:
        assert snapshot(L,c)==old
        e=dict(kind="port-reject",reason=limits[0],limits=limits,slot=slot,tick=tick)
    else:
        L["P"]-=mass;L["port_active"][slot]=True;assert L["port_ef"][slot]==0
        subtract_fuel(L,cost);L["Q"]+=cost;L["port_repE"]+=cost;L["port_repM"]+=mass
        assert port_fract(L)==old["port_fract"] and L["port_debris"]==old["port_debris"]
        e=dict(kind="port-repair",slot=slot,tick=tick,mass=mass,energy=cost)
    L["swap_err"]=max(L["swap_err"],float(np.max(np.abs(np.r_[d.qpos,d.qvel]-pos))))
    L["events"].append(e);return e
def grow(d,L,c,cmd,tick):
    # Local constitutive rule: receives history/stock, mode, physical rest and event window only.
    if c["regulation"]=="scheduled" and tick not in c["build_at"]:return None
    old=snapshot(L,c); pos=np.r_[d.qpos.copy(),d.qvel.copy()]
    H=L["H"]; h=sum(H); mode=c["mode"]; dmd=0.; w=[0.,0.]
    if mode=="plastic" and h>=cfg["signal_threshold_J"]:
        dmd=min(cfg["growth_max_kg"],cfg["signal_gain_kg_per_J"]*h); w=[a/h for a in H]
    elif mode in ("balanced","specialist-x","specialist-y"):
        dmd=cfg["growth_max_kg"];w={"balanced":[.5,.5],"specialist-x":[1.,0.],"specialist-y":[0.,1.]}[mode]
    k=cfg["growth_cost_J_per_kg"];limits=[]
    if math.hypot(*cmd["u"])>0 or math.hypot(*d.qvel)>cfg["dock_speed"]:limits.append("motion")
    if L["P"]<dmd-1e-12:limits.append("material")
    if q*L["R"]/k<dmd-1e-12:limits.append("energy")
    a=0. if "motion" in limits else max(0.,min(dmd,L["P"],q*L["R"]/k))
    if a>0:
        assert L["new_mass"]==[0.,0.]
        L["new_mass"]=[a*x for x in w];L["P"]-=a;subtract_fuel(L,a*k);L["Q"]+=a*k;L["growth_energy"]+=a*k;L["growth_mass"]+=a
    else:assert snapshot(L,c)==old
    L["swap_err"]=max(L["swap_err"],float(np.max(np.abs(np.r_[d.qpos,d.qvel]-pos))))
    e=dict(kind="growth",tick=tick,demand=dmd,mass=a,energy=a*k,weights=w,limits=limits,reason=limits[0] if limits else ("no-demand" if dmd==0 else "full"))
    L["events"].append(e);return e
def local_operations(L,c,cmd,v):
    """State-triggered reaction opportunities; no clock or external resource access."""
    if math.hypot(*cmd["u"])>0 or math.hypot(*v)>cfg["dock_speed"]:return ""
    eligible={"p":not L["port_active"][0],"s":not L["port_active"][1],
              "m":c["repair"] and not all(L["active"]),
              "g":c["mode"]=="plastic" and L["growth_mass"]==0 and sum(L["H"])>=cfg["signal_threshold_J"]}
    return "".join(op for op in c["local_order"] if eligible[op])
def one(m,d,ids,L,c,dt,i,program):
    mj.mj_step1(m,d); assert d.nefc==d.ncon
    hit=touch_contacts(d,ids)
    if hit:
        L["touch_steps"]+=1
        if L["onset"] is None: L["onset"]=float(d.time)
        L["max_pen"]=max(L["max_pen"],max(-float(k.dist) for k in hit))
    n=round(period/dt); tick=i//n
    if i%n==0:
        if i==0: L["initial_touch"]=bool(hit)
        obs=observe(m,d,ids,L,hit)
        L["impulse_err"]=max(L["impulse_err"],abs(L["pending"]-abs(L["Jwall"][0]-L["prev_Jwall"])))
        L["pending"]=0.; L["prev_Jwall"]=L["Jwall"][0]
        cmd=choose(obs,tick,program,period); L["cmd"]=cmd
        pre=snapshot(L,c); order=[]; event=None; growth=None; port_event=None
        ops=local_operations(L,c,cmd,d.qvel) if c["regulation"]=="local" else c["event_order"].get(str(tick),"")
        for op in ops:
            before=snapshot(L,c)
            if op=="m": e=repair(d,L,c,cmd,tick);event=e
            elif op in ("p","s"): e=repair_port(d,L,c,cmd,tick, (0 if op=="p" else 1) if c["regulation"]=="local" else None);port_event=e
            elif op=="g": e=grow(d,L,c,cmd,tick);growth=e
            else: raise ValueError(op)
            if e is not None:order.append(dict(op=op,before=before,event=e,after=snapshot(L,c)))
        mid=snapshot(L,c)
        points,eligible=port_geometry(d,ids,hit)
        flow=exchange(d,L,c,tick,cmd["exchange"],eligible);u=sum(flow)
        if u>0:L["events"].append(dict(kind="refill",tick=tick,mass=u))
        L["current"]={"tick":tick,"obs":obs,"cmd":cmd,"accepted":u,"flow":flow,"port_points":points,"eligible":eligible,"repair":event,"port_repair":port_event,"growth":growth,"operations":order,"pre":pre,"post_repair":mid,"post":snapshot(L,c),"contact_steps0":L["touch_steps"]-int(bool(hit)),"cap0":L["cap_steps"],"empty0":L["empty_onset"],"start_pos":d.qpos.tolist(),"start_v":d.qvel.tolist(),"R_after_exchange":L["R"],"W0":L["Wplus"],"D0":L["D"],"B0":L["B"]}
    v=d.qvel.copy(); vx,vy=map(float,v); sp=math.hypot(vx,vy); gx,gy=gamma(L,c); mass=c["m"]
    eb=min(max(0.,q*L["R"]),basal*dt); subtract_fuel(L,eb); L["B"]+=eb; L["Q"]+=eb; L["Mmiss"]+=basal*dt-eb
    ux,uy=L["cmd"]["u"]; U=eta*q*L["R"]
    if U<=1e-12:
        ux=uy=0.
        if L["empty_onset"] is None: L["empty_onset"]=float(d.time); L["empty_speed"]=sp
    norm2=gx*ux*ux+gy*uy*uy; dot=gx*ux*vx+gy*uy*vy
    if norm2>0 and (norm2-dot)*dt>U:
        L["cap_steps"]+=1
        C=U/dt; root=math.sqrt(dot*dot+4*norm2*C)
        alpha=(dot+root)/(2*norm2) if dot>=0 else 2*C/(root-dot)
        assert 0<=alpha<=1+1e-12
        ux*=alpha; uy*=alpha
    fx=gx*(ux-vx); fy=gy*(uy-vy); ws=(fx*ux+fy*uy)*dt; wb=(fx*vx+fy*vy)*dt; dis=(gx*(ux-vx)**2+gy*(uy-vy)**2)*dt
    if not c["signal_off"] and (L["growth_mass"]==0 if c["regulation"]=="local" else i<min(c["build_at"],default=0)*n):
        L["H"][0]+=gx*(ux-vx)**2*dt;L["H"][1]+=gy*(uy-vy)**2*dt
    L["active_g_min"]=min(L["active_g_min"],gx,gy)
    wp=max(0.,ws); absorb=max(0.,-ws)
    subtract_fuel(L,wp/eta); L["Q"]+=wp*(1/eta-1)+absorb; L["A"]+=absorb
    ef0=fract(L);debris0=L["debris"]; stored=0.;component_dis=0.
    for k,a in enumerate(L["active"]):
        if not a:continue
        li=gg*c["grip"]*((ux-vx)**2+(uy-vy)**2)*dt;component_dis+=li
        e=min(c["wear"]*li,max(0.,c["E"][k]-L["ef"][k]));L["ef"][k]+=e;stored+=e
        if L["ef"][k]>=c["E"][k]-1e-12:
            L["fract_debris"]+=L["ef"][k];L["ef"][k]=0.;L["active"][k]=False;L["debris"]+=pm
            L["events"].append(dict(kind="fracture",slot=k,time=(i+1)*dt,contact=bool(hit)))
    for k,a in enumerate(L["new_mass"]):
        if a<=0:continue
        li=cfg["growth_gain_Ns_per_m_per_kg"]*a*([ux-vx,uy-vy][k])**2*dt;component_dis+=li
        threshold=c["new_specific_fracture"]*a
        e=min(c["wear"]*li,max(0.,threshold-L["new_ef"][k]));L["new_ef"][k]+=e;stored+=e
        if L["new_ef"][k]>=threshold-1e-12:
            L["fract_debris"]+=L["new_ef"][k];L["new_ef"][k]=0.;L["new_mass"][k]=0.;L["debris"]+=a
            L["events"].append(dict(kind="new-fracture",axis=k,time=(i+1)*dt,mass=a,energy=threshold,contact=bool(hit)))
    L["component_err"]=max(L["component_err"],abs(component_dis-dis))
    L["D"]+=dis-stored
    L["history_err"]=max(L["history_err"],ef0-fract(L),debris0-L["debris"])
    L["Wplus"]+=wp; L["Wsigned"]+=ws; L["Wbody"]+=wb
    L["minstock"]=min(L["minstock"],L["R"],L["S"],L["X"],L["Z"],L["P"],L["debris"],L["fract_debris"],*L["ef"],*L["new_mass"],*L["new_ef"],*L["H"],L["drive"],L["Dflow"],L["port_fragE"],L["port_debris"],*L["port_ef"])
    L["minpositive"]=min(L["minpositive"],wp,dis-stored,absorb,eb,stored)
    L["max_u"]=max(L["max_u"],math.hypot(ux,uy)); L["max_force"]=max(L["max_force"],math.hypot(fx,fy))
    if ux or uy: L["max_active_force"]=max(L["max_active_force"],math.hypot(fx,fy))
    if U<=1e-12 and (ux or uy): L["empty_active_steps"]+=1
    if hit and sp<=cfg["dock_speed"] and wp>0 and dis>0:
        L["stall_steps"]+=1; L["stall_work"]+=wp; L["stall_D"]+=dis
    d.qfrc_applied[:]=[fx,fy]; mj.mj_step2(m,d)
    wx,wy=map(float,d.qfrc_constraint)
    L["force_err"]=max(L["force_err"],abs(float(d.qfrc_applied[0])-gx*(ux-vx)),abs(float(d.qfrc_applied[1])-gy*(uy-vy)))
    L["Jsub"][0]+=fx*dt; L["Jsub"][1]+=fy*dt; L["Jenv_sub"][0]-=fx*dt; L["Jenv_sub"][1]-=fy*dt
    L["Jwall"][0]+=wx*dt; L["Jwall"][1]+=wy*dt; L["Jenv_wall"][0]-=wx*dt; L["Jenv_wall"][1]-=wy*dt
    L["pending"]+=abs(wx)*dt
    if not hit: L["wall_no_contact_impulse"]+=math.hypot(wx,wy)*dt
    L["C"]+=(wx*vx+wy*vy)*dt
    nx,ny=map(float,d.qvel); K=.5*mass*(nx*nx+ny*ny)
    L["max_speed"]=max(L["max_speed"],math.hypot(nx,ny))
    L["reaction_err"]=max(L["reaction_err"],*(abs(a+b) for a,b in zip(L["Jsub"],L["Jenv_sub"])),*(abs(a+b) for a,b in zip(L["Jwall"],L["Jenv_wall"])))
    L["momentum_err"]=max(L["momentum_err"],abs(mass*nx-L["Jsub"][0]-L["Jwall"][0]),abs(mass*ny-L["Jsub"][1]-L["Jwall"][1]))
    L["identity_err"]=max(L["identity_err"],abs(L["Wsigned"]-L["Wbody"]-L["D"]-fract(L)))
    portmass=sum(a*b for a,b in zip(c["port_mass"],L["port_active"]))
    mat=pm*sum(L["active"])+portmass+sum(L["new_mass"])+L["P"]+L["debris"]+L["port_debris"]
    expected=2*pm+sum(c["port_mass"])+c["P"]
    L["mass_err"]=max(L["mass_err"],abs(L["R"]+L["S"]-cap),abs(L["X"]+L["Z"]-c["X"]),abs(mat-expected),abs(mat+L["R"]+L["S"]+(mass-cap-expected)-mass))
    L["flow_err"]=max(L["flow_err"],abs(L["Dflow"]+port_fract(L)-cfg["work_per_kg"]*L["accepted"]),abs(c["drive_energy"]-L["drive"]-cfg["work_per_kg"]*L["accepted"]))
    L["energy_err"]=max(L["energy_err"],abs(q*(L["R"]+L["X"])+K+L["Q"]+L["D"]+fract(L)+L["drive"]+L["Dflow"]+port_fract(L)-L["C"]-q*(c["R"]+c["X"])-c["drive_energy"]))
    L["mechanical_err"]=max(L["mechanical_err"],abs(K-L["Wbody"]-L["C"]))
    if not all(math.isfinite(a) for a in (nx,ny,*d.qpos,L["R"],L["Q"],L["energy_err"],L["momentum_err"],L["identity_err"])): raise ValueError("nonfinite")
    if (i+1)%n==0:
        L["current"].update(end_pos=d.qpos.tolist(),end_v=d.qvel.tolist(),end=snapshot(L,c),contact_steps=L["touch_steps"]-L["current"]["contact_steps0"],cap_steps=L["cap_steps"]-L["current"]["cap0"],empty_end=L["empty_onset"],R=L["R"],Wplus=L["Wplus"]-L["current"]["W0"],D=L["D"]-L["current"]["D0"],B=L["B"]-L["current"]["B0"])
        L["traces"].append(L["current"]); L["current"]=None
    return bool(hit)
def exact_segment(x,v,u,G,T,mass):
    ve=[];xe=[]
    for xi,vi,ui,gi in zip(x,v,u,G):
        k=gi/mass
        if k==0:ve.append(vi);xe.append(xi+vi*T)
        else:
            ve.append(ui+(vi-ui)*math.exp(-k*T))
            xe.append(xi+ui*T+(vi-ui)*(-math.expm1(-k*T))/k)
    W=mass*sum(ui*(b-a) for ui,a,b in zip(u,v,ve))
    return xe,ve,W
def free_reference(c):
    x=[0.,0.];v=[0.,0.];G=[4.,4.];H=[0.,0.];A=[0.,0.];R=c["R"];W=0.
    def seg(u,T,history):
        nonlocal x,v,W,R,H
        x1,v1,w=exact_segment(x,v,u,G,T,c["m"])
        if history:
            H=[hi+c["m"]*ui*(v1i-vi)-.5*c["m"]*(v1i*v1i-vi*vi) for hi,ui,v1i,vi in zip(H,u,v1,v)]
        x,v=x1,v1;W+=w;R-=(w/eta+basal*T)/q
    def snap():return dict(x=x[:],v=v[:],H=H[:],R=R,W=W,A=A[:],G=G[:])
    seg(c["u"],c["drive_until"],True);seg([0.,0.],2.75-c["drive_until"],True)
    pre=snap();hs=sum(H)
    a=min(.04,.2*hs,c["P"],q*R/10) if hs>=.04 and math.hypot(*v)<=.01 else 0.
    A=[a*hi/hs for hi in H] if hs>0 else [0.,0.];G=[4.+100*ai for ai in A];R-=a*10/q
    post=snap();seg([0.,0.],.25,False);start=snap();seg(c["probe"],1.5,False)
    return dict(pre=pre,post=post,start=start,final=snap())
def err(a,b):
    return max(abs(x-y) for x,y in zip(a,b)) if isinstance(a,list) else abs(a-b)
def run(c,dt,replay):
    m,d,ids=build(c,dt);L=init(c);p=command_program(c);N=round(c["duration"]/dt);snap=None
    for i in range(N):
        if replay and i==round(2.5/dt)-1:snap=(i,state(m,d).tolist(),json.loads(json.dumps(L)))
        one(m,d,ids,L,c,dt,i,p)
    L["impulse_err"]=max(L["impulse_err"],abs(L["pending"]-abs(L["Jwall"][0]-L["prev_Jwall"])))
    final=dict(x=d.qpos.tolist(),v=d.qvel.tolist(),K=.5*c["m"]*float(np.dot(d.qvel,d.qvel)),**L)
    referr=None
    t=L["traces"]
    if c["id"]=="free-reference":
        ref=free_reference(c); w11=sum(j["Wplus"] for j in t[:11]);w12=w11+t[11]["Wplus"]
        def obs(s,x,v,w):return dict(x=x,v=v,H=s["H"],R=s["R"],W=w,A=s["new_mass"],G=s["gamma"])
        actual=dict(pre=obs(t[11]["pre"],t[11]["start_pos"],t[11]["start_v"],w11),post=obs(t[11]["post"],t[11]["start_pos"],t[11]["start_v"],w11),start=obs(t[12]["pre"],t[12]["start_pos"],t[12]["start_v"],w12),final=obs(snapshot(L,c),final["x"],final["v"],L["Wplus"]))
        referr={k:max(err(actual[a][k],ref[a][k]) for a in ref) for k in ref["pre"]}
    replay_err=None;replay_trace=None
    if replay:
        assert snap is not None
        idx,z,L2=snap;e=mj.MjData(m);mj.mj_setState(m,e,np.asarray(z),sig)
        for i in range(idx,N):one(m,e,ids,L2,c,dt,i,p)
        L2["impulse_err"]=max(L2["impulse_err"],abs(L2["pending"]-abs(L2["Jwall"][0]-L2["prev_Jwall"])))
        replay_err=float(np.max(np.abs(state(m,d)-state(m,e))));replay_trace=(L==L2)
    return dict(type="dynamic",id=c["id"],block=c["block"],dt=dt,steps=N,final=final,reference_error=referr,replay_error=replay_err,replay_exact_ledger=replay_trace)
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--block",type=int,choices=cfg["blocks"],required=True);args=ap.parse_args()
    assert importlib.metadata.version("mujoco-core")=="4.0.1" and mj.mj_versionString()=="4.0.1" and np.__version__=="2.3.5"
    t0=time.perf_counter();rs=[run(c,dt,dt==cfg["dt"][-1]) for c in cfg["cases"] if c["block"]==args.block for dt in cfg["dt"]]
    elapsed=time.perf_counter()-t0;rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
    sm=dict(type="block-summary",block=args.block,runs=len(rs),steps=sum(r["steps"] for r in rs),elapsed_s=elapsed,rss_mib=rss,python=platform.python_version(),platform=platform.platform(),mujoco=mj.mj_versionString(),numpy=np.__version__,sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ("run.py","controller.py","evaluate.py","config.json","requirements.txt","protocol.md")})
    lines=[json.dumps(x,separators=(",",":"),sort_keys=True,allow_nan=False) for x in [sm]+rs];raw="\n".join(lines)+"\n"
    (ROOT/f"results-block-{args.block}.jsonl").write_text(raw);print("RESULT_SHA256="+hashlib.sha256(raw.encode()).hexdigest(),flush=True)
    for line in lines:print("RESULT_LINE="+line,flush=True)
    if elapsed>=90 or rss>=512:raise SystemExit(1)
if __name__=="__main__":main()
