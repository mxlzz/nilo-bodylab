"""Only intervention: replace one occurrence of the frozen C01 norm."""
import hashlib,sys
from pathlib import Path
old=Path(sys.argv[1]);new=Path(sys.argv[2])
p=Path("experiments/T01-C01/runtime.py")
a=(old/p).read_bytes();b=(new/p).read_bytes()
needle=b'float(np.linalg.norm(point(z,i,n)-point(z,di,"donor")))'
replace=b'math.hypot(*(point(z,i,n)-point(z,di,"donor")))'
assert a==b and a.count(needle)==1 and replace not in a
c=a.replace(needle,replace)
(new/p).write_bytes(c)
def inventory(root):
    return {str(x.relative_to(root)):hashlib.sha256(x.read_bytes()).hexdigest() for x in (root/"experiments").rglob("*") if x.is_file()}
x=inventory(old);y=inventory(new)
assert x.keys()==y.keys()
assert [k for k in sorted(x) if x[k]!=y[k]]==[str(p)]
print("PATCH_OK",x[str(p)],y[str(p)])
