"""Experimental exact catalog admission. No native imports."""
import copy,hashlib,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
CATALOG_SHA="82e2f8e0a278bdafa17458505c612ac75f6393990049e4302321bdae7d88da3e"
PROFILES=("B01","C01")
def require(ok,msg):
    if not ok:raise ValueError(msg)
def unique(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,"duplicate key "+k);d[k]=v
    return d
def nonfinite(x):raise ValueError("nonfinite "+x)
def decode(raw):
    try:return json.loads(raw,object_pairs_hook=unique,parse_constant=nonfinite)
    except (TypeError,UnicodeError,ValueError) as e:raise ValueError("JSON: "+str(e)) from e
def canon(x):
    try:return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
    except (TypeError,ValueError) as e:raise ValueError("canonical JSON: "+str(e)) from e
def sha(raw):return hashlib.sha256(raw).hexdigest()
class Catalog:
    def __init__(self,raw):
        require(type(raw)==bytes and sha(raw)==CATALOG_SHA,"catalog digest")
        obj=decode(raw)
        require(canon(obj)==raw and set(obj)=={"schema","entries"} and obj["schema"]==1,"catalog schema")
        self._raw=raw
        self._entries={}
        self.dispatches=0
        for e in obj["entries"]:
            require(set(e)=={"profile","identity","description"},"entry fields")
            k=(e["profile"],e["identity"])
            require(k[0] in PROFILES and k not in self._entries,"entry identity")
            require(sha(canon(dict(profile=k[0],description=e["description"])))==k[1],"entry digest")
            self._entries[k]=canon(e["description"])
        require(len(self._entries)==28,"entry count")
    def list(self):
        return [dict(profile=p,identity=i) for p,i in sorted(self._entries)]
    def inspect(self,profile,identity):
        require(type(profile)==str and profile in PROFILES,"unsupported profile")
        require(type(identity)==str and (profile,identity) in self._entries,"unknown identity for profile")
        return decode(self._entries[profile,identity])
    def admit(self,request):
        require(type(request)==dict and set(request) in ({"profile","identity"},{"profile","identity","description"}),"request fields")
        p,i=request["profile"],request["identity"]
        d=self.inspect(p,i)
        if "description" in request:
            require(canon(request["description"])==canon(d),"description outside validated envelope")
        return dict(profile=p,description=d)
    def initialize(self,request):
        payload=self.admit(request)
        self.dispatches+=1
        result=subprocess.run([sys.executable,str(HERE/"initial_worker.py")],input=canon(payload),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,timeout=30)
        return decode(result.stdout)
def main():
    c=Catalog(Path(sys.argv[1]).read_bytes())
    mode=sys.argv[2]
    if mode=="list":out=c.list()
    elif mode=="inspect":out=c.inspect(sys.argv[3],sys.argv[4])
    elif mode=="initialize":out=c.initialize(decode(sys.stdin.buffer.read()))
    else:raise ValueError("unknown mode")
    sys.stdout.buffer.write(canon(out))
if __name__=="__main__":main()
