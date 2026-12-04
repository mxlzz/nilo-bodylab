CASES=[
dict(id="horizontal"),dict(id="vertical",vertical=True),
dict(id="occluded-a",target=1.65,obstacle=1.05),dict(id="occluded-b",target=1.95,obstacle=1.05),
dict(id="far",target=2.25),dict(id="absent",target=None),dict(id="sensor-off",sensor=False),
dict(id="low-reserve",E=1),dict(id="disabled",motor=False),dict(id="zero-command",command=0),
dict(id="uncoupled",reaction=-3.),dict(id="saturated",command=2),dict(id="reverse",command=-1)]
def config(c):
    return dict(vertical=False,target=1.25,obstacle=None,sensor=True,motor=True,E=4,reaction=-2.,command=1)|c
def scene(c):
    def group(id,points,E):
        nodes=[dict(id=n,p=list(p),role="inert") for n,p in points]
        return dict(id=id,nodes=nodes,edges=[[a["id"],b["id"]] for a,b in zip(nodes,nodes[1:])],links=[],E=E,velocity=[0.,0.,0.])
    ap=[("A0",(0,-.25)),("A1",(0,.25))] if c["vertical"] else [("A0",(-.25,0)),("A1",(.25,0))]
    b=[("B"+str(i),(c["reaction"],y)) for i,y in enumerate((-.5,0,.5))]
    raw=[dict(id=n,p=[x,.25 if c["vertical"] else 0.],velocity=[0.,0.,0.]) for n,x in (("target",c["target"]),("occluder",c["obstacle"])) if x is not None]
    return dict(organisms=[group("A",ap,c["E"]),group("B",b,0)],raw=raw,donor=dict(p=[0.,4.],velocity=[0.,0.,0.],x=0),requests=[])
