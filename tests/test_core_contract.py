import json
from dataclasses import asdict
from math import inf, nan, pi

import pytest

from ahissar.core import CycleResult, Provenance, RunConfig, RunResult, SensoryEvents


@pytest.mark.parametrize("backend", ["mathematical", "biophysical"])
def test_provenance_json_round_trip(backend):
    original = Provenance(backend, "0.1.0", RunConfig(0.25, 42))
    payload = json.loads(json.dumps(asdict(original), allow_nan=False))
    config = RunConfig(**payload.pop("config"))
    assert Provenance(config=config, **payload) == original


def test_events_allow_empty_and_coincident_streams_and_snapshot_input():
    source = [0.0, 0.0, 0.75]
    events = SensoryEvents(1.0, source)
    source.clear()
    assert events.times_s == (0.0, 0.0, 0.75)
    assert SensoryEvents(1.0, ()).times_s == ()


@pytest.mark.parametrize(
    ("duration", "times"),
    [(0, ()), (inf, ()), (1, (1,)), (1, (-0.1,)), (1, (nan,)), (1, (0.5, 0.25))],
)
def test_invalid_events(duration, times):
    with pytest.raises(ValueError):
        SensoryEvents(duration, times)


@pytest.mark.parametrize(("period", "seed"), [(0, 0), (inf, 0), (0.25, -1), (0.25, True)])
def test_invalid_config(period, seed):
    with pytest.raises(ValueError):
        RunConfig(period, seed)


def test_cycle_quantities_and_missing_measurements():
    result = RunResult(
        SensoryEvents(1.0, (0.0, 0.25)),
        Provenance("mathematical", "0.1.0", RunConfig(0.25, 0)),
        (CycleResult(0, 0.25, -pi, 3), CycleResult(0.25, 0.5, 0, 0), CycleResult(0.75, 1)),
    )
    measured, zero, unavailable = result.cycles
    assert result.cycles[0] is measured
    assert measured.oscillator_period_s == 0.25
    assert measured.oscillator_frequency_hz == 4
    assert measured.detector_rate_hz == 12
    assert measured.phase_difference_rad == -pi
    assert zero.detector_rate_hz == zero.phase_difference_rad == 0
    assert unavailable.detector_count is None
    assert unavailable.detector_rate_hz is None
    assert unavailable.phase_difference_rad is None
    assert RunResult(result.events, result.provenance).cycles == ()


@pytest.mark.parametrize(
    "values",
    [(0, 0), (-1, 1), (0, inf), (0, 1, pi), (0, 1, nan), (0, 1, None, -1), (0, 1, None, 1.5)],
)
def test_invalid_cycle(values):
    with pytest.raises(ValueError):
        CycleResult(*values)


@pytest.mark.parametrize(
    "cycles",
    [
        (CycleResult(0, 0.5), CycleResult(0.25, 1)),
        (CycleResult(0.5, 1), CycleResult(0, 0.25)),
        (CycleResult(0.75, 1.25),),
    ],
)
def test_result_rejects_misaligned_cycles(cycles):
    with pytest.raises(ValueError):
        RunResult(
            SensoryEvents(1.0, ()),
            Provenance("biophysical", "0.1.0", RunConfig(0.25, 0)),
            cycles,
        )
