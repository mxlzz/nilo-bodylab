import json,sys
from pathlib import Path
def unpack(s):
    return {tuple(c['p']):(c['E'],c['owner']) for c in s['cells']}
def edges(s):return {(tuple(a),tuple(b)) for a,b in s['bonds']}
def dist(a,b):return abs(a[0]-b[0])+abs(a[1]-b[1])
def main():
    data=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()][1:]
    refs={'chain':[1,1,1,0,0],'elbow':[1,1,1,0,0],'branch':[3,0,0,0,0],'gap':[1,0,0,0,0],'depleted':[0,0,0,0,0],'dead-end':[1,0,0,0,0],'conflict':[2,1,0,0,0],'fixed':[0,0,0,0,0],'conflict-reverse':[2,1,0,0,0]}
    Z=(0,0); X=(1,0); Y=(0,1); D=(1,1)
    expected={'chain':{(Z,X),(X,(2,0)),((2,0),(3,0))},'elbow':{(Z,X),(X,D),(D,(1,2))},'branch':{(Z,(-1,0)),(Z,X),(Z,Y)},'gap':{(Z,X)},'depleted':set(),'dead-end':{(Z,X)},'conflict':{(Z,Y),(Z,X),(Y,D)},'fixed':set(),'conflict-reverse':{(Z,Y),(Z,X),(Y,D)}}
    assert [r['id'] for r in data]==list(refs)
    C={f'C{i}':True for i in range(1,8)}; metrics=[]
    for r in data:
        id=r['id'];initial=unpack(r['initial']);prev=initial;old_edges=set();q=0
        total=sum(e for e,_ in initial.values())
        counts=[]
        C['C1'] &= len(initial)==4 and r['initial']['Q']==0 and initial[Z][1]=='body'
        for rnd in r['rounds']:
            cur=unpack(rnd['state']);e0={p:v[0] for p,v in prev.items()}
            oldbody={p for p,v in prev.items() if v[1]=='body'}
            newbody=set(oldbody);updated=set(old_edges);n=0
            candidates={(a,b) for a in oldbody for b in prev if prev[b][1]=='env' and dist(a,b)==1 and prev[a][0]>0} if id!='fixed' else set()
            accepted={(tuple(a),tuple(b)) for a,b in rnd['accepted']}
            rejected={(tuple(a),tuple(b)) for a,b,_ in rnd['rejected']}
            C['C2'] &= candidates==accepted|rejected and not accepted&rejected and len(accepted)==len(rnd['accepted'])
            for a,b in rnd['accepted']:
                a,b=tuple(a),tuple(b)
                C['C2'] &= a in oldbody and b not in newbody and b in prev and prev[b][1]=='env' and dist(a,b)==1 and e0[a]>0
                newbody.add(b);e0[a]-=1;updated.add((a,b));n+=1
            q+=n; counts.append(n)
            C['C1'] &= set(cur)==set(initial) and len(cur)==len(rnd['state']['cells']) and sum(v[0] for v in cur.values())+rnd['state']['Q']==total and rnd['state']['Q']==q and all(type(e)==int and e>=0 and e==e0[p] for p,(e,_) in cur.items())
            C['C2'] &= newbody=={p for p,v in cur.items() if v[1]=='body'} and edges(rnd['state'])==updated and len(updated)==len(newbody)-1
            old_edges=updated;prev=cur
        C['C3'] &= counts==refs[id] and old_edges==expected[id]
        if id in ('gap','depleted','dead-end','fixed'):C['C4'] &= counts==refs[id] and old_edges==expected[id]
        metrics.append(dict(id=id,counts=counts,edges=r['rounds'][-1]['state']['bonds'],heat=q,body_mass=len(old_edges)+1))
    a=dict(next(r for r in data if r['id']=='conflict'));b=dict(next(r for r in data if r['id']=='conflict-reverse'));a.pop('id');b.pop('id')
    C['C5']=a==b and a['rounds'][1]['accepted']==[[[0,1],[1,1]]] and a['rounds'][1]['rejected']==[[[1,0],[1,1],'already-attached']]
    C['C6']=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    times=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]]
    C['C7']=len(times)==2 and all(t<=10 and rss<=131072 for t,rss in times)
    print('VERDICT='+json.dumps(dict(criteria=C,pass_all=all(C.values()),metrics=metrics,timing=times),sort_keys=True))
    sys.exit(not all(C.values()))
if __name__=='__main__':main()
