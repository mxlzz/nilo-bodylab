# Run the frozen baseline on a real PC
Linux x86_64, CPython 3.12, Git and GNU time; Windows with an existing Ubuntu 24.04 WSL2 environment is an option (not native Windows). No changes to your system are performed by the benchmark script. If WSL is not installed, decide separately whether to install it.
From a terminal in Linux:
```sh
git clone https://github.com/mxlzz/nilo-bodylab.git
cd nilo-bodylab
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes --only-binary=:all: --no-deps -r experiments/U3-C01/requirements.txt
bash experiments/B5/run_pc_baseline.sh "$HOME/bodylab-pc-baseline"
```
Use a new output path each time. The script verifies the original product bundle SHA; if later versions change the package, use the commit that introduced this benchmark (see REFERENCE_ROADMAP.md history). Do not replace hashes or force incompatible wheels. Return bodylab-pc-baseline.tar.gz and bodylab-pc-baseline.time (or report errors and retain partial directory). Review environment metadata before sharing; it records CPU, kernel and Git HEAD, not credentials. The result is a baseline, not final active-population acceptance. See pc-protocol.md.
