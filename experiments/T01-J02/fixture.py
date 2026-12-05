"""Read immutable, accepted scalar initial conditions; no native imports."""
import base64, copy, gzip, hashlib, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
ARCHIVE=ROOT.parent/"results/T01-J02/local-reference.json.gz.b64"
SHA="6f3823f52db63430c02b1f002c98861e95a3e9ab25077e4dc3b5004adf56b209"

def cases():
    raw=gzip.decompress(base64.b64decode("".join(ARCHIVE.read_text().split()),validate=True))
    if hashlib.sha256(raw).hexdigest()!=SHA:raise ValueError("reference archive")
    data=json.loads(raw)
    if data["pass_all"] is not True or len(data["rows"])!=18:raise ValueError("reference verdict")
    base=next(x for x in json.loads((ROOT/"T01-J01/config.json").read_text()) if x["id"]=="nominal-pulse")
    out=[];seen=set()
    for row in data["rows"]:
        key=(row["id"],row["dt"])
        if key in seen:raise ValueError("duplicate reference")
        seen.add(key)
        c=copy.deepcopy(base);c["id"]=row["id"];c["sensor"]=False
        det=c["id"].startswith("detached-")
        c["body"]["fracture"]["precursor"]=0 if det else 2
        c["body"]["rounds"]=12
        if c["id"]=="scarce":next(o for o in c["body"]["organisms"] if o["id"]=="A")["E"]=12
        c["body"]["raw"]=[dict(id="R",p=[0.,row["raw_y"]],velocity=[0.,row["raw_v"],0.])]
        c["growth"]=dict(time=.04 if c["id"]=="active" else .2 if det else .145,
            owner="A",anchor="S" if c["id"]=="wrong-group" else "AP",raw="R",
            enabled=not c["id"].endswith("-fixed"))
        out.append((c,row["dt"]))
    return out
