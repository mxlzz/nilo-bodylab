# BodyLab reference — B1.0 development
First fixed planar body, separate initial body/environment configuration, continuous physical stepping, local observation and resource-dependent metabolism. No action policy or scheduled growth/exchange. Not a complete organism, not BodyLab 1.0; accepted within the preregistered co-moving fixed-body domain; see audits/B1.0.md.

From repository root with CPython 3.12 and pinned dependencies on the tested runner platform:

```sh
python -m pip install --require-hashes --only-binary=:all: --no-deps -r experiments/U3-C01/requirements.txt
python reference/run.py --config reference/example.json --steps 1200 --checkpoint body-state.json
python reference/run.py --config reference/example.json --steps 1200 --resume body-state.json --cursor 1200
```

CLI prints only local public observations and cursor. Persistence bound to fixed topology, config and source/environment; no migration from previous profiles. Python API Body.observe(), Body.advance(), Body.checkpoint(), Body.restore(). Private instrumentation is distinct from caller; not a sandbox. Current scope co-moving planar components, no deliberate actuation, wear, growth or arbitrary morphology yet. See frozen B1.0 protocol and reference roadmap.

## B1.1 (accepted restrictedly)
ActiveBody extends the fixed runtime without changing B1.0. `python reference/run_active.py --config reference/example.json` accepts one external operation per line: `step`, `zero`, `push`, `perturb` (environment-side), `observe`, `quit`. No built-in action schedule. The ideal push requires local co-moving collinear contact and one energy quantum, exchanges momentum with the donor, and accounts for heat/work. Active-state checkpoint is explicitly unsupported pending B1.2; neutral checkpoint remains available. No anatomical/peak-force validation. See experiments/B1.1/protocol.md.

## B1.2 (accepted restrictedly)
`python reference/run_persistent.py --config reference/example.json --wear --checkpoint body-state.json` supports the prior commands and explicit `save`; use `--resume body-state.json --cursor N` with the same config/wear. New versioned state, not compatible with old schemas; narrow frozen collinear domain. Active restart verified in both resolutions; see audits/B1.2.md. No structural death or general morphology claim.

## B2 (accepted restrictedly)
`python reference/run_diverse.py --config reference/example_diverse.json --wear --checkpoint state.json`. Explicit template graph, body instance and donor scene data; same step/save/resume command interface. Fixed planar symmetric domain; four configurations and active restoration accepted in audits/B2.md. General morphology and life cycle not validated.

## B3 development (accepted restrictedly)
`python reference/run_developing.py --config reference/example_developing.json --wear --checkpoint state.json`. Local paid material incorporation at reaction boundaries when enabled; raw material is separate until transfer; fixed control and same command API. New versioned checkpoint for actual grown topology. Development and sufficient closed metabolic trap accepted in audits/B3.md under the declared restricted operations; no universal mortality or arbitrary morphology claim.

## B4 community (accepted restrictedly)
`python reference/run_community.py --config scene.json --checkpoint state.json` accepts addressed JSON maps, step/observe/save/quit. Shared finite stock, explicit priority, native contact, separate body state, bounded developmental and impact domains. No external perturbation in multi-owner API (B3 single API retained). Restricted coexistence accepted in audits/B4.md; maximum two bodies, one donor, narrow configuration domain. B5 package, larger shared scale and GT pending.

## B5 population resource profile (accepted restrictedly)
`Population(config, wear=False)` in population.py accepts schema1, dt .001/.0005, 1–128 B2 templates, 1–64 donor identities/positions/finite stocks, explicit priority and co-moving .1m/s initial velocities. Each donor is one native geom and all organisms/donors share one model. Access is computed from current native/geometric contact and point velocity, no designated owner-to-donor routing. advance() advances physics and involuntary physiology; observe(owner) or observe_all() on demand; checkpoint()/restore(config, checkpoint, expected_cursor, wear) bind new schema and source/dependency state. Fixed domain, no growth/positive commands/impact or arbitrary motion; B4 retained separately. Native scale and throughput passed on AMD EPYC9V74; stored verification passed; actual PC pending. Not a sandbox; private instrumentation/host state separate from local interface.

## B5 combined product (pending validation)
`Session(profile, config, wear=False)` in session.py, API bodylab.session/1. Choose explicit community or population; no automatic selection. advance(command_map) returns cursor, observe(owner) and receipt(owner) are local; checkpoint()/restore(profile, config, checkpoint, expected_cursor, wear) host-only. Backend checkpoint formats remain incompatible. Use example_candidate.json for restricted growth/actuation, example_population.json for three-body finite resources. Population rejects positive actions. Trusted host interface, not security sandbox; no actual other-lab integration. See experiments/B5/product-protocol.md.

## B5-D dynamic population (accepted restrictedly)
`DynamicPopulation(config, wear=False)` in dynamic_population.py: one shared native scene, 1–4 axial initial co-moving bodies and 1–2 donors, up to two declared independent raw nodes total (one per owner), explicit addressed advance(command_map), local observe(owner)/receipt(owner), checkpoint()/restore(config, checkpoint, cursor, wear). No wear or impact accepted in this profile; one accepted push per owner, no action selection. Both dt and exact persistence accepted in [audit](../audits/B5-dynamic.md). This is a separate runtime, not yet Session/1 packaged or scalable active population.
