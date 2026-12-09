# BodyLab reference — B1.0 development
First fixed planar body, separate initial body/environment configuration, continuous physical stepping, local observation and resource-dependent metabolism. No action policy or scheduled growth/exchange. Not a complete organism, not BodyLab 1.0; accepted within the preregistered co-moving fixed-body domain; see audits/B1.0.md.

From repository root with CPython 3.12 and pinned dependencies on the tested runner platform:

```sh
python -m pip install --require-hashes --only-binary=:all: --no-deps -r experiments/U3-C01/requirements.txt
python reference/run.py --config reference/example.json --steps 1200 --checkpoint body-state.json
python reference/run.py --config reference/example.json --steps 1200 --resume body-state.json --cursor 1200
```

CLI prints only local public observations and cursor. Persistence bound to fixed topology, config and source/environment; no migration from previous profiles. Python API Body.observe(), Body.advance(), Body.checkpoint(), Body.restore(). Private instrumentation is distinct from caller; not a sandbox. Current scope co-moving planar components, no deliberate actuation, wear, growth or arbitrary morphology yet. See frozen B1.0 protocol and reference roadmap.
