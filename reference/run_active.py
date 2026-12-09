"""B1.1 interactive step interface; caller supplies each operation."""
import argparse,json,sys
from pathlib import Path
from body import decode
from active import ActiveBody,perturb_donor
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--config",type=Path,required=True);a=p.parse_args()
    b=ActiveBody(decode(a.config.read_bytes()))
    def report():
        print(json.dumps(dict(cursor=b.cursor,public=b.observe(),action_status=b.action_status),sort_keys=True,allow_nan=False),flush=True)
    report()
    for line in sys.stdin:
        cmd=line.strip()
        if cmd=="step":b.advance()
        elif cmd=="zero":b.advance(0)
        elif cmd=="push":b.advance(1)
        elif cmd=="perturb":perturb_donor(b)
        elif cmd=="observe":pass
        elif cmd=="quit":break
        else:raise ValueError("expected step, zero, push, perturb, observe or quit")
        report()
if __name__=="__main__":main()
