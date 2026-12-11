"""Shared scene CLI: one JSON command map per line, or save/observe/quit."""
import argparse,sys,json
from pathlib import Path
from body import decode,canon
from community import Community
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--config",type=Path,required=True);p.add_argument("--wear",action="store_true");p.add_argument("--resume",type=Path);p.add_argument("--cursor",type=int);p.add_argument("--checkpoint",type=Path);a=p.parse_args()
    c=decode(a.config.read_bytes())
    if a.resume:
        if a.cursor is None:raise ValueError("expected cursor required")
        b=Community.restore(c,decode(a.resume.read_bytes()),a.cursor,a.wear)
    else:
        if a.cursor is not None:raise ValueError("cursor requires resume")
        b=Community(c,a.wear)
    def report():print(json.dumps(dict(cursor=b.cursor,public=b._public(),receipts=b.action_status),sort_keys=True,allow_nan=False),flush=True)
    report()
    for line in sys.stdin:
        cmd=line.strip()
        if cmd=="quit":break
        if cmd=="save":
            if not a.checkpoint:raise ValueError("checkpoint path required")
            a.checkpoint.write_bytes(canon(b.checkpoint())+b"\n")
        elif cmd!="observe":b.advance({} if cmd=="step" else decode(cmd.encode()))
        report()
if __name__=="__main__":main()
