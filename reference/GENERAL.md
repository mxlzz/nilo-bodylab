# BodyLab Session/4 — bounded consolidated reference candidate
Source bundle v5, API bodylab.session/4. Use the existing hash-locked dependencies in experiments/U3-C01/requirements.txt with CPython 3.12. Extract the entire ZIP; add its reference directory to Python's import path. No evaluator or archives are shipped. No distribution or integration authorization is implied.

```python
from session_general import GeneralSession, API_VERSION
s = GeneralSession("general", config, wear=True)
before = s.observe(owner)
s.advance({owner: 1})
receipt = s.receipt(owner)
checkpoint = s.checkpoint()
s2 = GeneralSession.restore("general", config, checkpoint, s.cursor, wear=True)
```

The caller supplies a valid profile-specific configuration, owner and command. There is no default profile or policy. "general" routes to GeneralPopulation (graph-driven direct/relay/symmetric axial bodies, one or two owners, max five initial spheres per owner, optional inert rear growth, dt .001/.0005, .40s bounded horizon). "interaction" routes to InteractionPopulation (bounded two-body rear impact, .34s); "composition" routes to CompositionPopulation (bounded predecessor lifecycle, .34s, separate host-only environmental pulses). Only composition accepts nonempty environment pulses. Observe/receipt are owner-local, cursor is the native step count; checkpoint is a trusted host operation bound to the underlying runtime, config, wear, cursor, source and platform. No cross-profile migration; Session/1–3 remain intact. This is not a security sandbox; instrumentation and hidden state are not controller inputs. Valid inputs that fail after native execution are not guaranteed rollback.

See frozen B5-G, B5-I and B5-C protocols and audits in the research repository for exact configuration domains and scientific limits. No general torque, arbitrary morphology, sustained independent resource acquisition, whole-organism death or actual-PC performance claim. Product acceptance requires the grouped B5-GP validation and permanent readback; this file documents the intended interface, not an acceptance certificate.
