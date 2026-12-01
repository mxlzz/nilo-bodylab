import json,math,sys
from pathlib import Path
def near(a,b,t=1e-9):
    if isinstance(a,(tuple,list)):return len(a)==len(b) and all(near(x,y,t) for x,y in zip(a,b))
    return abs(a-b)<=t
def mass(s):return sum(s[a] for a in ("structural","fuel","waste","raw"))
def energy(s,K):return 10*s["fuel"]+K+s["heat"]
def main():
    rows=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()]
    C={f"C{i}":True for i in range(1,8)}
    C["C1"]=rows[0]["meta"]["core"]=="4.0.1" and rows[0]["meta"]["numpy"]=="2.3.5"
    refs={"normal":([0,0],[.5,0],[.25,0],[-1,0],0,.5,0),"spin":([0,0],[.5,0],[.25,0],[-1,0],.1,.7,4/7),"translating":([.1,.04],[.6,.04],[.35,.04],[0,.4],.14,.29,0)}
    ids=list(refs)+["remote","no-energy","unavailable","no-request","fixed-label"];assert [r["id"] for r in rows[1:]]==ids
    summary=[]
    for r in rows[1:]:
        id=r["id"];pre=r["pre"];post=r["post"];s0=r["inventory0"];s1=r["inventory1"];gap=.1 if id=="remote" else 0.
        C["C1"] &= near(pre["t"],.2) and r["max_pre_error"]<=1e-9 and r["contacts_before"]==0 and near(r["gap"],gap) and (r["geom_distance"] is None or near(r["geom_distance"],gap)) and all(abs(x["dist"])<=1e-8 and set(x["names"])=={"A","B"} for x in pre["contacts"])
        if id not in refs:
            if id=="fixed-label":
                C["C2"] &= r["accepted"] and r["diagnostic"] and len(post["bodies"])==2 and near(post["bodies"][0]["M"],1) and not near(post["bodies"][0]["M"],2) and s1["owner"]["B"]=="A"
            else:
                C["C4"] &= not r["accepted"] and r["reason"]==id and pre==post and s0==s1
                C["C3"] &= near(mass(s0),2) and near(mass(s1),2) and near(energy(s0,pre["K"]),energy(s1,post["K"]))
            continue
        a,b,c,P,L,K0,w=refs[id];V=[p/2 for p in P];K1=sum(v*v for v in V)+.5*.175*w*w;B=post["bodies"][0]
        C["C2"] &= r["accepted"] and len(post["bodies"])==1 and near(pre["pos"]["A"],a) and near(pre["pos"]["B"],b) and all(near(post["pos"][x],pre["pos"][x]) for x in ("A","B")) and near([B["M"],B["I"],B["w"],post["t"],pre["L"],post["L"],pre["K"],post["K"]],[2,.175,w,.2,L,L,K0,K1]) and near(B["C"],c) and near(B["V"],V) and near(pre["P"],P) and near(post["P"],P) and near(pre["bodies"][0]["M"],1) and near(pre["bodies"][0]["I"],.025)
        C["C3"] &= near(mass(s0),2) and near(mass(s1),2) and s0["owner"]=={"A":"A","B":"env"} and s1["owner"]=={"A":"A","B":"A"} and near([s1[x] for x in ("structural","fuel","waste","raw","heat")],[1.9,.05,.05,0,.5+K0-K1]) and K0-K1>=0 and near(energy(s0,pre["K"]),energy(s1,post["K"]))
        end=r["end"];ce=[c[i]+.1*V[i] for i in (0,1)];theta=.1*w;ge={key:[ce[0]+math.cos(theta)*(p[0]-c[0])-math.sin(theta)*(p[1]-c[1]),ce[1]+math.sin(theta)*(p[0]-c[0])+math.cos(theta)*(p[1]-c[1])] for key,p in (("A",a),("B",b))}
        C["C5"] &= near(end["t"],.3,1e-7) and near(end["bodies"][0]["C"],ce,1e-7) and near(end["bodies"][0]["angle"],theta,1e-7) and all(near(end["pos"][x],p,1e-7) for x,p in ge.items()) and near(end["P"],P,1e-7) and near([end["L"],end["K"]],[L,K1],1e-7) and not end["contacts"]
        summary.append(dict(id=id,mass=B["M"],inertia=B["I"],heat=s1["heat"],P=post["P"],L=post["L"],t=end["t"]))
    C["C6"]=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    cost=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]]
    C["C7"]=len(cost)==2 and all(t<=10 and m<=131072 for t,m in cost)
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=summary,timing=cost),sort_keys=True));sys.exit(not all(C.values()))
if __name__=="__main__":main()
