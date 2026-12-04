"""Exact provenance translation; never rewrite actual outputs."""
import base64,copy,gzip,hashlib,importlib.util,json,sys
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(v):return json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def read(p):return Path(p).read_bytes()
def load(p):return json.loads(read(p))
def rows(b):return [json.loads(l) for l in b.splitlines()]
def cap(p,sec,mem):
    a,b=read(p).decode().split();return float(a)<=sec and int(b)<=mem
def main():
    root,variant,out=map(Path,sys.argv[1:4])
    p="experiments/T01-C01/runtime.py";key="T01-C01/runtime.py"
    orig_source=read(root/p);cand_source=read(variant/p)
    needle=b'float(np.linalg.norm(point(z,i,n)-point(z,di,"donor")))'
    sub=b'math.hypot(*(point(z,i,n)-point(z,di,"donor")))'
    oh,ch=sha(orig_source),sha(cand_source)
    m=load(root/"results/T01-C01/manifest.json")
    paths=m.get("raw_files") or ["results/T01-C01/raw.jsonl.gz.b64"]
    archive=gzip.decompress(base64.b64decode("".join("".join((root/p).read_text().split()) for p in paths),validate=True))
    expected="e50c3263612d3fc6da11f665e3197a27f805bfb16a361c8569b637a14a2e2f17"
    a,b,ar,br=[read(out/p) for p in ("original.jsonl","candidate.jsonl","original-replay.jsonl","candidate-replay.jsonl")]
    av,bv=[load(out/p) for p in ("original-verdict.json","candidate-verdict.json")]
    aa,bb=rows(a),rows(b);cc=[]
    valid=True
    for row in bb:
        r=copy.deepcopy(row);cp=r["checkpoint"];pay=cp["payload"]
        valid &= cp["sha256"]==sha(canon(pay)) and pay["sources"].get(key)==ch
        pay["sources"][key]=oh;cp["sha256"]=sha(canon(pay));cc.append(canon(r))
    translated=b"\n".join(cc)+b"\n"
    valid &= all(r["checkpoint"]["payload"]["sources"].get(key)==oh and r["checkpoint"]["sha256"]==sha(canon(r["checkpoint"]["payload"])) for r in aa)
    spec=importlib.util.spec_from_file_location("d02",root/"experiments/T01-D02/evaluate.py")
    d02=importlib.util.module_from_spec(spec);spec.loader.exec_module(d02)
    C=dict(C1=orig_source.count(needle)==1 and cand_source==orig_source.replace(needle,sub) and oh!=ch and sha(archive)==expected==m["raw_sha256"],C2=av["pass_all"] and a==ar and len(aa)==12,C3=bv["pass_all"] and b==br and len(bb)==12,C4=valid and translated==archive and len(bb)==12)
    C["C6_process"]=all(cap(out/(n+".time"),30,262144) for n in ("original","candidate","original-replay","candidate-replay")) and all(cap(out/(n+"-eval.time"),10,131072) for n in ("original","candidate"))
    result=dict(criteria=C,pass_local=all(C.values()),source_sha=dict(original=oh,candidate=ch),raw_sha=dict(original=sha(a),candidate=sha(b),original_replay=sha(ar),candidate_replay=sha(br),translated=sha(translated),archive=sha(archive)),original_exact=a==archive,translation_verified=valid,original_diff=d02.compare(archive,a),candidate_translated_diff=d02.compare(archive,translated),same_host_translated_diff=d02.compare(a,translated),original_criteria=av["criteria"],candidate_criteria=bv["criteria"],rows=len(bb))
    print("E07_VERDICT="+json.dumps(result,sort_keys=True))
    return 0 if all(C.values()) else 1
if __name__=="__main__":sys.exit(main())
