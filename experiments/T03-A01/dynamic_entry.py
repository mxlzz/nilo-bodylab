"""C3 experimental entrypoint built on the C2 exact allowlist."""
import subprocess,sys
from pathlib import Path
from catalog import Catalog,canon,decode,require,sha
HERE=Path(__file__).resolve().parent
class DynamicCatalog(Catalog):
    def _execute(self,request,mode,cut,out,checkpoint=None):
        payload=self.admit(request)
        require(type(cut)==int and cut>0,"cursor type")
        payload.update(mode=mode,cut=cut)
        if mode=="restore":payload["checkpoint"]=checkpoint
        self.dispatches+=1
        p=subprocess.run([sys.executable,str(HERE/"dynamic_worker.py"),str(out)],input=canon(payload),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60 if mode=="restore" else 300)
        if p.returncode:raise RuntimeError(p.stderr.decode(errors="replace"))
        return decode(p.stdout)
    def run(self,request,cut,out):
        return self._execute(request,"run",cut,out)
    def restore(self,request,wrapped,cut,out):
        self.admit(request)
        require(type(wrapped)==dict and set(wrapped)=={"profile","identity","checkpoint","sha256"},"checkpoint envelope")
        require(wrapped["profile"]==request["profile"],"checkpoint profile")
        require(wrapped["identity"]==request["identity"],"checkpoint identity")
        body={k:wrapped[k] for k in ("profile","identity","checkpoint")}
        require(sha(canon(body))==wrapped["sha256"],"checkpoint envelope digest")
        return self._execute(request,"restore",cut,out,wrapped["checkpoint"])
def wrap(request,checkpoint):
    body=dict(profile=request["profile"],identity=request["identity"],checkpoint=checkpoint)
    return dict(**body,sha256=sha(canon(body)))
