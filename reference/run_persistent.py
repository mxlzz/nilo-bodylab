"""Interactive B1.2 step, checkpoint and fresh resume interface."""
import argparse,json,sys
from pathlib import Path
from body import decode,canon
from persistent import PersistentBody,perturb_donor
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--config",type=Path,required=True);p.add_argument("--wear",action="store_true");p.add_argument("--resume",type=Path);p.add_argument("--cursor",type=int);p.add_argument("--checkpoint",type=Path);a=p.parse_args()
    c=decode(a.config.read_bytes())
    if a.resume:
        if a.cursor is None:raise ValueError("resume requires expected cursor")
        b=PersistentBody.restore(c,decode(a.resume.read_bytes()),a.cursor,a.wear)
    else:
        if a.cursor is not None:raise ValueError("cursor requires resume")
        b=PersistentBody(c,a.wear)
    def report():print(json.dumps(dict(cursor=b.cursor,public=b.observe(),action_status=b.action_status),sort_keys=True,allow_nan=False),flush=True)
    report()
    for line in sys.stdin:
        cmd=line.strip()
        if cmd=="step":b.advance()
        elif cmd=="zero":b.advance(0)
        elif cmd=="push":b.advance(1)
        elif cmd=="perturb":perturb_donor(b)
        elif cmd=="observe":pass
        elif cmd=="save":
            if not a.checkpoint:raise ValueError("checkpoint path required")
            a.checkpoint.write_bytes(canon(b.checkpoint())+b"\n")
        elif cmd=="quit":break
        else:raise ValueError("expected step, zero, push, perturb, observe, save or quit")
        report()
if __name__=="__main__":main()
