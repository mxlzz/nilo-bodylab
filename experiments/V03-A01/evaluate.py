import json,math,sys
from pathlib import Path
def near(x,y,t=1e-8):return abs(x-y)<=t
def main():
    rows=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()]
    cfg=json.loads(Path(__file__).with_name("config.json").read_text());C={f"C{i}":True for i in range(1,8)}
    C["C1"]=rows[0]["meta"]["core"]=="4.0.1" and rows[0]["meta"]["numpy"]=="2.3.5"
    assert [(r["id"],r["dt"]) for r in rows[1:]]==[(c["id"],dt) for c in cfg for dt in (.001,.0005)]
    res={};raw={}
    for r in rows[1:]:
        id=r["id"];dt=r["dt"];c=next(x for x in cfg if x["id"]==id);os=sorted(c["organisms"],key=lambda x:x["id"]);m=[len(o["offsets"]) for o in os]
        init=r["initial"];end=r["final"];own={f'{o["id"]}_{i}':o["id"] for o in os for i in range(len(o["offsets"]))}
        P=.5*(m[0]-m[1]);K0=.125*sum(m);Kcm=P*P/(2*sum(m))
        C["C1"] &= r["owners"]==own and set(init["pos"])==set(end["pos"])==set(own) and near(init["t"],0) and near(end["t"],.6) and all(r[k]<=1e-8 for k in ("maxP","maxL","maxRigid","maxAxis")) and near(init["K"],K0)
        for z in [init,end]+[x["physical"] for x in r["rounds"]]:
            C["C1"] &= len(z["bodies"])==2 and near(z["P"][0],P) and near(z["P"][1],0)
            for i,b in enumerate(z["bodies"]):
                C["C1"] &= near(b["M"],m[i]) and near(b["I"],.025*m[i]+.25*m[i]*(m[i]**2-1)/12)
        impact=not c.get("remote") and not c.get("masked")
        C["C2"] &= r["maxFree"]<=1e-8 and r["maxImpulse"]<=1e-8 and r["maxReaction"]<=1e-8
        vel=[b["V"][0] for b in end["bodies"]]
        if impact:C["C2"] &= r["onset"] is not None and .199<=r["onset"]<=.203 and r["peak"]>1 and abs(r["impulse"][0][0])>0 and vel[1]-vel[0]>=-.001 and r["end_force"]<=.05 and r["maxpen"]<=.03
        else:C["C2"] &= r["onset"] is None and r["peak"]==0 and r["impulse"]==[[0.,0.],[0.,0.]] and near(vel[0],.5) and near(vel[1],-.5)
        C["C2"] &= all(near(r["impulse"][i][0],m[i]*(vel[i]-(.5 if i==0 else -.5))) and near(r["impulse"][i][1],0) for i in range(2))
        C["C3"] &= Kcm-1e-7<=end["K"]<=K0+1e-7 and near(r["loss"],K0-end["K"]) and r["loss"]>=-1e-7 and (not impact or r["loss"]>.01 and vel[0]<.5 and vel[1]>-.5)
        ss=r["initial_states"];served={a:0 for a in ("A","B")};missed=served.copy()
        C["C4"] &= len(r["rounds"])==6
        for o in os:
            a=o["id"];s=ss[a];C["C4"] &= s["E"]==o["E"] and s["Q"]==0 and s["x"]==s["z"]==s["d"]==0 and all(all(v==0 for v in n.values()) for n in s["nodes"].values())
        for i,rr in enumerate(r["rounds"],1):
            C["C4"] &= near(rr["t"],.1*i)
            for a in ("A","B"):
                x=rr["events"][a];ev=x["event"];before=ss[a];ok=before["E"]>0;after={**before,"E":before["E"]-int(ok),"Q":before["Q"]+int(ok)}
                C["C4"] &= ev==dict(before=before,intake=[],proposals=[],accepted=[],converts=[],basal=ok,repairs=[],after=after)
                C["C5"] &= set(x["obs"])=={"touch","reserve_J"} and x["obs"]["touch"]==bool(rr["physical"]["contacts"]) and near(x["obs"]["reserve_J"],.025*before["E"])
                ss[a]=after;served[a]+=ok;missed[a]+=not ok
        C["C4"] &= ss==r["states"] and served=={"A":min(6,os[0]["E"]),"B":6}
        C["C3"] &= near(end["K"]+r["loss"]+.025*sum(s["E"]+s["Q"] for s in ss.values()),K0+.025*sum(o["E"] for o in os))
        res[id,dt]=dict(id=id,dt=dt,mass=m,velocity=vel,loss=r["loss"],peak=r["peak"],onset=r["onset"],penetration=r["maxpen"],impulse=r["impulse"],served=served,missed=missed,maxImpulse=r["maxImpulse"],maxP=r["maxP"],end_force=r["end_force"])
        raw[id,dt]={k:v for k,v in r.items() if k!="id"}
    for dt in (.001,.0005):
        a=res["unequal",dt];b=res["reverse-mass",dt];C["C3"] &= all(near(x,-y) for x,y in zip(a["velocity"],b["velocity"][::-1]))
        C["C3"] &= res["equal",dt]["velocity"]==res["equal-depleted",dt]["velocity"] and res["equal",dt]["loss"]==res["equal-depleted",dt]["loss"]
        C["C5"] &= raw["unequal",dt]==raw["reordered",dt]
    for c in cfg:
        a=res[c["id"],.001];b=res[c["id"],.0005];C["C3"] &= all(near(x,y,.03) for x,y in zip(a["velocity"],b["velocity"])) and near(a["loss"],b["loss"],.03)
    C["C6"]=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    times=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]];C["C7"]=all(t<=10 and rss<=131072 for t,rss in times)
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=list(res.values()),timing=times),sort_keys=True));sys.exit(not all(C.values()))
if __name__=="__main__":main()
