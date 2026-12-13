# Actual-PC optimized lifecycle benchmark
This measures the frozen B5-F package, not a final GT or integration test. Linux x86_64, CPython 3.12, git, GNU time, bash, timeout, lscpu; existing Ubuntu WSL2 is supported as a declared environment, not native Windows. No forced system installation. The test uses a new output directory and a single logical CPU.
```sh
git clone https://github.com/mxlzz/nilo-bodylab.git
cd nilo-bodylab
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes --only-binary=:all: --no-deps -r experiments/U3-C01/requirements.txt
bash experiments/B5/run_pc_lifecycle.sh "$HOME/bodylab-pc-lifecycle"
```
Run only after hosted smoke is accepted; use the frozen driver commit referenced in its review if later versions change the package. Return bodylab-pc-lifecycle.tar.gz and bodylab-pc-lifecycle.time, or the error and partial output if it fails. Review environment metadata before sharing (CPU, kernel, dependency versions, Git HEAD). No secrets requested. Existing venv may be reused only with the exact pinned dependencies. Do not override the source hash or thresholds. 7700 steps, N64 mixed active median <=1s and exact product/restore, peak <=256MiB, per [protocol](pc-lifecycle-protocol.md).
