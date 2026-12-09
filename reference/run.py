"""Run a reference body; no experiment fixture or imposed future operation schedule."""
import argparse,json
from pathlib import Path
from body import Body,decode,canon
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config",type=Path,required=True);p.add_argument("--steps",type=int,required=True)
    p.add_argument("--resume",type=Path);p.add_argument("--cursor",type=int);p.add_argument("--checkpoint",type=Path)
    args=p.parse_args()
    if args.steps<0 or (args.resume is None)!=(args.cursor is None):p.error("nonnegative steps, resume and cursor together")
    config=decode(args.config.read_bytes())
    b=Body(config) if args.resume is None else Body.restore(config,decode(args.resume.read_bytes()),args.cursor)
    before=b.observe()
    for _ in range(args.steps):b.advance()
    if args.checkpoint is not None:
        with args.checkpoint.open("xb") as f:f.write(canon(b.checkpoint())+b"\n")
    print(json.dumps(dict(cursor=b.cursor,initial=before,public=b.observe()),sort_keys=True,allow_nan=False))
if __name__=="__main__":main()
