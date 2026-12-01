import json,platform
from pathlib import Path
def state(R,W,Q):
    return dict(R=list(R),S=[4-x for x in R],W=list(W),Q=Q)
def local(c):
    R=list(c["R"]);W=list(c["W"]);Q=0;initial=state(R,W,Q);trace=[]
    for _ in range(4):
        before=state(R,W,Q);proposals=[]
        for a,b in c["edges"]:
            if R[a]>R[b]:proposals.append((a,b))
            elif R[b]>R[a]:proposals.append((b,a))
        proposals.sort();rr=R[:];ss=[4-x for x in R];ww=W[:];accepted=[];rejected=[]
        for a,b in proposals:
            reason="fuel" if rr[a]<1 else "capacity" if ss[b]<1 else "work" if ww[a]<c["cost"] else None
            if reason:rejected.append([a,b,reason]);continue
            rr[a]-=1;ss[b]-=1;ww[a]-=c["cost"];accepted.append([a,b])
        for a,b in accepted:
            R[a]-=1;R[b]+=1;W[a]-=c["cost"];Q+=c["cost"]
        transported=state(R,W,Q);service=[]
        for i in sorted(c["sinks"]):
            ok=R[i]>0
            if ok:R[i]-=1;Q+=4
            service.append([i,int(ok)])
        trace.append(dict(before=before,proposals=[list(p) for p in proposals],accepted=accepted,rejected=rejected,transported=transported,service=service,after=state(R,W,Q)))
    return dict(id=c["id"],initial=initial,trace=trace)
def pooled(c):
    R=sum(c["R"]);W=sum(c["W"]);Q=0
    def snap():return dict(R=R,S=12-R,W=W,Q=Q)
    initial=snap();trace=[]
    for _ in range(4):
        before=snap();service=int(R>0)
        if service:R-=1;Q+=4
        trace.append(dict(before=before,service=[[2,service]],after=snap()))
    return dict(id=c["id"],initial=initial,trace=trace)
def main():
    print(json.dumps(dict(meta=dict(python=platform.python_version(),arch=platform.machine())),sort_keys=True))
    for c in json.loads(Path(__file__).with_name("config.json").read_text()):
        print(json.dumps(pooled(c) if c.get("pool") else local(c),sort_keys=True))
if __name__=="__main__":main()
