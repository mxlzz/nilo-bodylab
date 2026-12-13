# Lifecycle reference profile (B5-F candidate)
Explicit trusted host API bodylab.session/2. Previous Session/1 profiles remain in session.py. No action policy or cross-lab integration. This is the B5-E-O bounded axial nonimpact runtime: 1–64 owners, 1–64 donors, up to 32 raw spheres, up to two ordered attachments per owner, finite local uptake/maintenance and restricted paid actuation. Wear must be explicit. One positive external command per step; one paid impulse per owner, subject to local eligibility. Not general anatomy, locomotion, arbitrary impacts, or complete physiology.
Use the extracted source root, Linux x86_64 / CPython 3.12, install pinned dependencies from experiments/U3-C01/requirements.txt (hashes required, binary only, no dependencies), then:
```python
import json, sys
sys.path.insert(0, "reference")
from session_lifecycle import LifecycleSession
config = json.load(open("reference/example_lifecycle.json"))
body = LifecycleSession("lifecycle", config, wear=True)
for _ in range(400):
    body.advance({})
    observation = body.observe("A")
checkpoint = body.checkpoint()
restored = LifecycleSession.restore("lifecycle", config, checkpoint, body.cursor, wear=True)
assert restored.checkpoint() == checkpoint
```
Host checkpoint is privileged, not controller observation. Same-source/config/wear and platform restart only as validated. Actual PC verification and GT remain open. No distribution license asserted.
