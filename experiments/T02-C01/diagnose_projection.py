"""Diagnose the first physiological round only; unchanged native runtime."""
import copy,json,sys
from evaluate_dynamic import material_projection,check
from run_dynamic import row_at,construct
def old_projection(x):
    # Extract each physical snapshot with actual ordered native recipe, forces,
    # and transaction ledgers. Do not equate or discard physiology for C3:
    # the independent per-row evaluator checks that separately.
    if isinstance(x,dict):
        if "physical" in x and "recipe" in x:
            return {k:x[k] for k in ("step","physical","recipe","recipe_t","connector","vector","history","loss","fracture")}
        return {k:v for k,a in x.items() if (v:=old_projection(a)) is not None}
    if isinstance(x,list):
        vals=[old_projection(a) for a in x];return vals if any(v is not None for v in vals) else None
    return None

def paths(a,b,p=""):
    if type(a)!=type(b):return [p]
    if isinstance(a,dict):
        out=[]
        for k in sorted(a.keys()|b.keys()):
            out.extend(paths(a[k],b[k],p+"/"+k) if k in a and k in b else [p+"/"+k])
        return out
    if isinstance(a,list):
        if len(a)!=len(b):return [p+"/length"]
        return [q for i,(x,y) in enumerate(zip(a,b)) for q in paths(x,y,p+"/"+str(i))]
    return [] if a==b else [p]
def main(dt):
    ids=(0,1) if dt==.001 else (8,9)
    a,b=(construct(row_at(i)) for i in ids)
    first=round(.02/dt);failure=None
    for i in range(1,first+1):
        x,y=a.advance_transaction(),b.advance_transaction()
        ox,oy=old_projection(x),old_projection(y)
        dx=paths(ox,oy)
        if dx:
            check(failure is None and i==first,"old mismatch onset")
            failure=dx
            check(all(q.startswith("/physiology/") for q in dx),"old mismatch outside physiology")
            check(x["physiology"]!=y["physiology"],"actual physiological contrast")
        px,py=material_projection(x),material_projection(y)
        check(px is not None and px==py,"actual physical snapshot mismatch")
        check("physiology" not in px and "physiology" not in py,"spurious empty subtree")
    check(failure is not None,"original mismatch not reproduced")
    # Sensitivity: a true change to a retained physical value or a removed snapshot must fail equality.
    z=copy.deepcopy(x);z["pre"]["physical"]["K"]+=.01
    check(material_projection(z)!=px,"physical mutation detection")
    z=copy.deepcopy(x);del z["pre"]
    check(material_projection(z)!=px,"missing snapshot detection")
    print("PROJECTION_DIAGNOSIS="+json.dumps(dict(dt=dt,step=first,old_difference_paths=failure,physical_exact=True,mutation_detected=True,missing_snapshot_detected=True),sort_keys=True),flush=True)
if __name__=="__main__":main(float(sys.argv[1]))
