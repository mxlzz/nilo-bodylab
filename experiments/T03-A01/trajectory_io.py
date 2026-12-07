"""Lossless native trajectory instrumentation, not a controller."""
import hashlib,json
from pathlib import Path
def sha_file(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def write(path,obj,canon):
    path.write_bytes(canon(obj)+b"\n")
def trace(j,out,canon,start=0,cut=None):
    out.mkdir(parents=True,exist_ok=False)
    end=round(j.ops["end_s"]/j.dt)
    assert j.s.step==start and start<end
    if start==0:write(out/"initial.json",dict(record=j.record(),observation=dict(public=j.obs0,private=j.ray0)),canon)
    else:write(out/"restored.json",j.checkpoint(),canon)
    with (out/"trace.jsonl").open("wb") as f:
        for step in range(start+1,end+1):
            row=j.advance_transaction()
            assert j.s.step==step and row["record"]["native"]["step"]==step
            f.write(canon(row)+b"\n")
            if step==cut:write(out/"checkpoint.json",j.checkpoint(),canon)
    assert j.s.step==end
    write(out/"final.json",j.record(),canon)
    info=dict(start=start,end=end,steps=end-start,trace_sha256=sha_file(out/"trace.jsonl"),final_sha256=sha_file(out/"final.json"))
    write(out/"run.json",info,canon)
    return info
