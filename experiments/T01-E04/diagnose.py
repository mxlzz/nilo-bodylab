import base64,gzip,hashlib,importlib.util,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(b):return hashlib.sha256(b).hexdigest()
def decode(paths):
    return gzip.decompress(base64.b64decode("".join("".join((ROOT/p).read_text().split()) for p in paths),validate=True))
m=json.loads((ROOT/"results/T01-E03/manifest.json").read_text())
old=json.loads((ROOT/"results/T01-E01/manifest.json").read_text())["contrast"]
files=old["raw_files"]
try:
    corrupt_rejected=sha(decode(files))!=old["raw_sha256"]
except (ValueError,OSError,EOFError,Exception) as exc:
    corrupt_rejected=True
    print("ORIGINAL_ARCHIVE_ERROR="+type(exc).__name__+": "+str(exc))
repaired=list(files);repaired[21]=m["archive_recovery"]["replacement"]
partial=decode(repaired)
r=m["regression"];c=decode(r["c01_raw_files"])
spec=importlib.util.spec_from_file_location("frozen_comparator",ROOT/"experiments/T01-D02/evaluate.py")
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
historic,historic_ok=mod.archived("T01-C01")
rows=[];partial_rows=[]
for i,line in enumerate(partial.splitlines()):
    try:
        row=json.loads(line);rows.append([row["id"],row["dt"]])
    except (ValueError,KeyError):partial_rows.append(i)
diff=mod.compare(historic,c);reverse=mod.compare(c,historic);identity=mod.compare(c,c)
C=dict(C1=corrupt_rejected,C2=sha(partial)==old["raw_sha256"],C3=sha(c)==r["c01_sha256"] and historic_ok,C4=identity["byte_equal"] and identity["count"]==0 and diff["count"]==reverse["count"] and not diff["byte_equal"])
out=dict(criteria=C,pass_all=all(C.values()),partial_sha256=sha(partial),complete_rows=rows,incomplete_row_indices=partial_rows,current_c01_sha256=sha(c),historical_c01_sha256=sha(historic),diff=diff,reverse_count=reverse["count"])
print("E04_VERDICT="+json.dumps(out,sort_keys=True))
sys.exit(0 if out["pass_all"] else 1)
