"""Prospective coverage check of reserved J05 cases, no native imports."""
import base64,gzip,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def main():
    b=gzip.decompress(base64.b64decode((ROOT/"results/T01-J05-R01/raw.json.gz.b64").read_text().strip(),validate=True))
    assert len(b)==158241 and hashlib.sha256(b).hexdigest()=="a29b30018562ae73ed15674adc27787f2caf839b38e73877ac5e6bf88a222d77"
    j=json.loads(b);assert j["C1"] and j["C2"] and j["C3"] and len(j["rows"])==682
    selected=[r for r in j["rows"] if r["key"][0] in ("grown-plus","ungrown-plus")]
    assert len(selected)==124
    def counts(rows):return {k:sum(r["kind"]==k for r in rows) for k in ("in-range","overrange","absent","ambiguous")}
    def strata(rows):
        p=counts(rows);return p["in-range"]>0 and p["overrange"]+p["absent"]>0
    before=[r for r in selected if r["step"]*r["key"][1]<.145]
    after=[r for r in selected if r["step"]*r["key"][1]>=.145]
    latch=[r for r in selected if r["step"]*r["key"][1]>.54]
    result=dict(archive_sha=hashlib.sha256(b).hexdigest(),selected=len(selected),before=counts(before),after=counts(after),after_latch=counts(latch),per_case={f"{name}/{dt}":counts([r for r in selected if r["key"]==[name,dt]]) for name in ("grown-plus","ungrown-plus") for dt in (.001,.0005)},coverage=strata(before) and strata(after) and any(r["kind"] in ("absent","overrange") for r in latch))
    print(json.dumps(result,sort_keys=True,separators=(",",":")))
if __name__=="__main__":main()
