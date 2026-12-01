import json,platform
def row_state(E,body,bonds,Q):
    return dict(cells=[dict(p=list(p),E=E[p],owner='body' if p in body else 'env') for p in sorted(E)],bonds=[[list(a),list(b)] for a,b in sorted(bonds)],Q=Q)
def assembly(id,env,seed=3,fixed=False):
    E={(0,0):seed}
    E.update({tuple(p):e for p,e in env})
    body={(0,0)};bonds=[];Q=0;trace=[]
    initial=row_state(E,body,bonds,Q)
    for _ in range(5):
        proposals=[]
        if not fixed:
            for a in E:
                if a not in body or E[a]<1:continue
                for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    b=(a[0]+dx,a[1]+dy)
                    if b in E and b not in body:proposals.append((b,a))
        accepted=[];rejected=[]
        for b,a in sorted(proposals):
            if b in body:rejected.append([list(a),list(b),'already-attached'])
            elif E[a]<1:rejected.append([list(a),list(b),'energy'])
            else:
                body.add(b);E[a]-=1;Q+=1;bonds.append((a,b));accepted.append([list(a),list(b)])
        trace.append(dict(accepted=accepted,rejected=rejected,state=row_state(E,body,bonds,Q)))
    return dict(id=id,initial=initial,rounds=trace)
def main():
    print(json.dumps(dict(meta=dict(python=platform.python_version(),platform=platform.machine())),sort_keys=True))
    chain=[((1,0),1),((2,0),1),((3,0),1)]
    branch=[((-1,0),1),((1,0),1),((0,1),1)]
    conflict=[((0,1),1),((1,0),1),((1,1),1)]
    cases=[('chain',chain),('elbow',[((1,0),1),((1,1),1),((1,2),1)]),('branch',branch),('gap',[((1,0),1),((3,0),1),((4,0),1)]),('depleted',chain,0),('dead-end',[((1,0),0),((2,0),1),((3,0),1)]),('conflict',conflict),('fixed',branch,3,True),('conflict-reverse',list(reversed(conflict)))]
    for c in cases:print(json.dumps(assembly(*c),sort_keys=True))
if __name__=='__main__':main()
