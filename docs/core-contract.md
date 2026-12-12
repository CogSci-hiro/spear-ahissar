# Shared backend contract

Both backends can exchange `ahissar.core` records. The types validate structure
and units and carry no simulation logic.

- `SensoryEvents` contains ordered sensory event times in seconds relative to
  the start of a finite observation. The window is `[0, duration_s)`. An empty
  stream is valid, and events sharing a timestamp retain their multiplicity.
- `RunConfig` stores the positive initial oscillator period in seconds and
  the nonnegative integer seed. `Provenance` records the backend, its
  implementation version, and the configuration used.
- `RunResult.cycles[i]` refers to the completed cycle at zero-based index
  `i` in chronological order. Each cycle covers `[start_s, stop_s)`. A boundary
  instant belongs to the cycle beginning there. Gaps are allowed and partial
  cycles are omitted. An empty tuple represents no completed cycles.
- Oscillator period is the cycle duration in seconds. Oscillator frequency in
  hertz is its reciprocal. Phase difference is sensory phase minus oscillator
  phase, expressed in radians on `[-π, π)`.
- Detector count is the number of detector events in the cycle. Detector rate
  in hertz divides that count by the cycle duration. Use `None` for unavailable
  phase or counts. An unavailable count yields an unavailable rate. A measured
  count of zero yields a rate of zero.

Configuration and provenance serialize with the standard library. The
implementation version identifies the backend code that produced the result.

```python
import json
from dataclasses import asdict

from ahissar.core import Provenance, RunConfig

original = Provenance("mathematical", "0.1.0", RunConfig(0.25, seed=7))
payload = json.loads(json.dumps(asdict(original), allow_nan=False))
config = RunConfig(**payload.pop("config"))
restored = Provenance(config=config, **payload)
assert restored == original
```

Run `.venv/bin/python examples/core_contract.py` for deterministic records
showing measured and unavailable quantities.
