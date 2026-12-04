import json
from adapter import Adapter,Scene,observe
from fixtures import CASES,config,scene
def case(c,dt):
    s=Scene(scene(c),dt);initial=s.record();a=Adapter(s,c)
    trace=[a.advance() for _ in range(round(.2/dt))]
    a.settle();obs1,ray1=observe(s,c["sensor"])
    return dict(id=c["id"],dt=dt,config=c,initial=initial,final=s.record(),obs0=a.obs0,obs1=obs1,ray0=a.ray0,ray1=ray1,request=a.request,clipped=a.clipped,force=a.force,reason=a.reason,trace=trace,work=a.work,heat=a.heat,escrow=a.escrow)
if __name__=="__main__":
    for case_config in CASES:
        for dt in (.001,.0005):print(json.dumps(case(config(case_config),dt),sort_keys=True,separators=(",",":"),allow_nan=False))
