import json,hashlib,platform
from collections import deque
from pathlib import Path
OPS=("intake","convert","basal","repair-p","repair-c")
KEYS=("r","e","p","c","m","w","x","z","d","q")
def transition(s,op,contact,wear,bypass):
    r,e,p,c,m,w,x,z,d,q=s
    if op=="intake" and contact and x>0 and d>0 and r<2 and (p>0 or bypass):
        r+=1;x-=1;z+=1;d-=1;q+=1
        if wear and p>0:p-=1;w+=1
    elif op=="convert" and r>0 and c>0:
        r-=1;e+=3;q+=1
        if wear:c-=1;w+=1
    elif op=="basal" and e>0:e-=1;q+=1
    elif op=="repair-p" and p<2 and m>0 and e>0:p+=1;m-=1;e-=1;q+=1
    elif op=="repair-c" and c<2 and m>0 and e>0:c+=1;m-=1;e-=1;q+=1
    else:return None
    return (r,e,p,c,m,w,x,z,d,q)
def balance(s):
    r,e,p,c,m,w,x,z,d,q=s
    return (2+p+c+m+w+x+z,4*(r+x)+e+d+q)
def trap(s,bypass):return s[1]==0 and (s[3]==0 or (s[0]==0 and s[2]==0 and not bypass))
def renewal(s,flags):
    if min(s[2:4])==0:return None
    seq=OPS if flags[1] else ("intake","convert","basal","basal","basal")
    q=s
    for op in seq:
        q=transition(q,op,*flags)
        if q is None:return None
    return list(seq) if q[:4]==s[:4] else None
def search(start,flags):
    todo=deque([start]);parents={start:None};edges=0;traps=0;violations=0;bad=0;bw=rw=None
    def path(s):
        ops=[]
        while parents[s] is not None:
            s,op=parents[s];ops.append(op)
        return list(reversed(ops))
    while todo:
        s=todo.popleft();t=trap(s,flags[2]);traps+=int(t)
        bad+=int(min(s)<0 or s[0]>2 or max(s[2:4])>2 or balance(s)!=balance(start))
        if bw is None and s[1]>0:bw=path(s)
        cycle=renewal(s,flags)
        if rw is None and cycle is not None:rw={"path":path(s),"cycle":cycle}
        if t and (s[1]>0 or cycle is not None):violations+=1
        for op in OPS:
            n=transition(s,op,*flags)
            if n is None:continue
            edges+=1
            if t and not trap(n,flags[2]):violations+=1
            if n not in parents:
                parents[n]=(s,op);todo.append(n)
                if len(parents)>200000:raise RuntimeError("state cap exceeded")
    digest=hashlib.sha256(json.dumps(sorted(parents),separators=(",",":")).encode()).hexdigest()
    return dict(start=start,flags=flags,states=len(parents),edges=edges,sha256=digest,traps=traps,violations=violations,bad=bad,initial_trap=trap(start,flags[2]),basal=bw is not None,renewal=rw is not None,basal_path=bw,renewal_witness=rw)
def case(c):
    defaults=dict(r=0,e=0,p=1,c=1,m=2,w=0,x=3,z=0,d=3,q=0,contact=True,wear=True,bypass=False)
    p=defaults|c;s=tuple(p[k] for k in KEYS);flags=(p["contact"],p["wear"],p["bypass"]);queries={"initial":search(s,flags)};trace=[];rounds=[];z=s
    def attempt(op):
        nonlocal z
        n=transition(z,op,*flags);trace.append(dict(op=op,before=z,accepted=n is not None,after=z if n is None else n))
        if n is not None:z=n
    if c["id"]=="remote":queries["max-access"]=search(s,(True,flags[1],flags[2]))
    if c["id"]=="no-supply":
        a=list(s);a[6]=a[8]=3;queries["resupply"]=search(tuple(a),flags)
    if c["id"]=="material-exhausted":
        attempt("basal");attempt("basal");queries["after-basal"]=search(z,flags)
    if "aging" in c:
        for i in range(7):
            a=len(trace)
            if c["aging"]!="idle":
                for op in (OPS if i<5 else ("basal",)):attempt(op)
            rounds.append(dict(round=i+1,events=trace[a:],state=z,trap=trap(z,flags[2])))
            if i==2:queries["round3"]=search(z,flags)
        queries["final"]=search(z,flags)
    return dict(id=c["id"],initial=s,flags=flags,trace=trace,rounds=rounds,final=z,queries=queries)
if __name__=="__main__":
    print(json.dumps(dict(meta=dict(python=platform.python_version(),arch=platform.machine())),sort_keys=True))
    for c in json.loads(Path(__file__).with_name("config.json").read_text()):print(json.dumps(case(c),sort_keys=True,allow_nan=False))
