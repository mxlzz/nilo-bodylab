"""T01-E03 audit helpers. No change to original physical model or evaluator."""
import base64,gzip,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def archive():
    manifest=json.loads((ROOT/"results/T01-E01/manifest.json").read_text())["contrast"]
    encoded="".join("".join((ROOT/p).read_text().split()) for p in manifest["raw_files"])
    raw=gzip.decompress(base64.b64decode(encoded,validate=True))
    actual=hashlib.sha256(raw).hexdigest()
    assert actual==manifest["raw_sha256"], (actual,manifest["raw_sha256"])
    complete=[]; incomplete=0
    for line in raw.splitlines():
        try:
            row=json.loads(line);complete.append([row["id"],row["dt"]])
        except (ValueError,KeyError):incomplete+=1
    print("ORIGINAL_ARCHIVE="+json.dumps(dict(sha256=actual,bytes=len(raw),complete_rows=complete,incomplete_rows=incomplete),sort_keys=True))
def review():
    verdict_path,raw_time,replay_time,eval_time,exit_code=sys.argv[2:]
    v=json.loads(Path(verdict_path).read_text())
    c=v["criteria"]
    timings=[list(map(float,Path(p).read_text().split())) for p in (raw_time,replay_time,eval_time)]
    science=all(c.get("C"+str(i)) is True for i in range(1,7))
    replay=len(v["summary"])==28 and v["raw_sha256"]==v["replay_sha256"]
    extended=all(t<=180 and rss<=262144 for t,rss in timings[:2])
    evaluator=timings[2][0]<=10 and timings[2][1]<=131072 and int(exit_code) in (0,1)
    # Original evaluator exit code 1 is legitimate if an original criterion fails.
    consistent=int(exit_code)==(0 if v["pass_all"] else 1)
    result=dict(scientific_criteria={k:c[k] for k in ("C1","C2","C3","C4","C5","C6")},scientific_all=science,complete_replay=replay,extended_resource_budget=extended,evaluator_budget=evaluator,original_C7=c["C7"],original_all=v["pass_all"],timings_s_KiB=timings,raw_sha256=v["raw_sha256"],replay_sha256=v["replay_sha256"],restricted_acceptance=bool(science and replay and extended and evaluator and consistent))
    print("E03_VERDICT="+json.dumps(result,sort_keys=True))
    return 0 if result["restricted_acceptance"] else 1
if __name__=="__main__":
    if sys.argv[1]=="archive":archive()
    elif sys.argv[1]=="review":sys.exit(review())
    else:raise SystemExit("unknown command")
