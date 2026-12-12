"""Construct deterministic synthetic records without running an NPLL backend."""

import json
from dataclasses import asdict

from ahissar.core import CycleResult, Provenance, RunConfig, RunResult, SensoryEvents


def main() -> None:
    result = RunResult(
        events=SensoryEvents(0.5, (0.0, 0.125, 0.25)),
        provenance=Provenance("mathematical", "synthetic-example", RunConfig(0.25, seed=7)),
        cycles=(CycleResult(0.0, 0.25, 0.0, 2), CycleResult(0.25, 0.5)),
    )
    cycles = [
        {
            **asdict(cycle),
            "index": index,
            "oscillator_period_s": cycle.oscillator_period_s,
            "oscillator_frequency_hz": cycle.oscillator_frequency_hz,
            "detector_rate_hz": cycle.detector_rate_hz,
        }
        for index, cycle in enumerate(result.cycles)
    ]
    print(json.dumps({"provenance": asdict(result.provenance), "cycles": cycles}, indent=2))


if __name__ == "__main__":
    main()
