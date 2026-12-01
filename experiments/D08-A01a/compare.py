import json,sys
from pathlib import Path
def rows(p):return [json.loads(l) for l in Path(p).read_text().splitlines()]
a,b=rows(sys.argv[1]),rows(sys.argv[2])
assert len(a)==len(b)==15
assert a[0]==b[0]
changes=[]
for x,y in zip(a[1:],b[1:]):
    assert x["id"]==y["id"]
    assert {k:v for k,v in x.items() if k!="queries"}=={k:v for k,v in y.items() if k!="queries"}
    assert set(x["queries"])==set(y["queries"])
    for key,z in x["queries"].items():
        w=y["queries"][key]
        if x["id"]=="aging-no-wear":
            assert {k:v for k,v in z.items() if k not in ("renewal","renewal_witness")}=={k:v for k,v in w.items() if k not in ("renewal","renewal_witness")}
            assert not z["renewal"] and w["renewal"]
            changes.append(key)
        else:assert z==w
assert sorted(changes)==["final","initial","round3"]
print("EQUIVALENCE="+json.dumps(dict(pass_all=True,changed_witnesses=changes,all_other_fields_identical=True),sort_keys=True))
