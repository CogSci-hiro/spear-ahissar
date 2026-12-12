"""Shared input, configuration, and results for both NPLL backends."""

from dataclasses import dataclass
from itertools import pairwise
from math import isfinite, pi
from typing import Literal

type Backend = Literal["mathematical", "biophysical"]


@dataclass(frozen=True, slots=True)
class SensoryEvents:
    """An observation window [0, duration_s) and ordered event times in seconds.

    Empty streams and coincident events are valid. Coincident events retain
    their multiplicity and original order.
    """

    duration_s: float
    times_s: tuple[float, ...]

    def __post_init__(self) -> None:
        if not isfinite(self.duration_s) or self.duration_s <= 0:
            raise ValueError("duration_s must be finite and positive")
        times = tuple(self.times_s)
        if any(not isfinite(time) or not 0 <= time < self.duration_s for time in times):
            raise ValueError("event times must be finite and within [0, duration_s)")
        if any(current < previous for previous, current in pairwise(times)):
            raise ValueError("event times must be in nondecreasing order")
        object.__setattr__(self, "times_s", times)


@dataclass(frozen=True, slots=True)
class RunConfig:
    """Shared initial oscillator period in seconds and explicit random seed."""

    initial_oscillator_period_s: float
    seed: int

    def __post_init__(self) -> None:
        if not isfinite(self.initial_oscillator_period_s) or self.initial_oscillator_period_s <= 0:
            raise ValueError("initial_oscillator_period_s must be finite and positive")
        if type(self.seed) is not int or self.seed < 0:
            raise ValueError("seed must be a nonnegative integer")


@dataclass(frozen=True, slots=True)
class Provenance:
    """Backend identity, implementation version, and shared run configuration."""

    backend: Backend
    implementation_version: str
    config: RunConfig

    def __post_init__(self) -> None:
        if self.backend not in ("mathematical", "biophysical"):
            raise ValueError("unknown backend")
        if not self.implementation_version.strip():
            raise ValueError("implementation_version must be nonempty")


@dataclass(frozen=True, slots=True)
class CycleResult:
    """A completed oscillator cycle [start_s, stop_s).

    Phase is sensory minus oscillator phase in radians, wrapped to [-pi, pi).
    None denotes an unavailable phase or detector count. A count of zero
    denotes a measured cycle with no detector events.
    """

    start_s: float
    stop_s: float
    phase_difference_rad: float | None = None
    detector_count: int | None = None

    def __post_init__(self) -> None:
        if not (isfinite(self.start_s) and isfinite(self.stop_s) and 0 <= self.start_s < self.stop_s):
            raise ValueError("cycle bounds must be finite and satisfy 0 <= start_s < stop_s")
        if self.phase_difference_rad is not None and not -pi <= self.phase_difference_rad < pi:
            raise ValueError("phase_difference_rad must be in [-pi, pi) or None")
        if self.detector_count is not None and (
            type(self.detector_count) is not int or self.detector_count < 0
        ):
            raise ValueError("detector_count must be a nonnegative integer or None")

    @property
    def oscillator_period_s(self) -> float:
        return self.stop_s - self.start_s

    @property
    def oscillator_frequency_hz(self) -> float:
        return 1 / self.oscillator_period_s

    @property
    def detector_rate_hz(self) -> float | None:
        if self.detector_count is None:
            return None
        return self.detector_count / self.oscillator_period_s


@dataclass(frozen=True, slots=True)
class RunResult:
    """Completed cycle records in time order, indexed from zero by tuple position."""

    events: SensoryEvents
    provenance: Provenance
    cycles: tuple[CycleResult, ...] = ()

    def __post_init__(self) -> None:
        cycles = tuple(self.cycles)
        previous_stop = 0.0
        for cycle in cycles:
            if cycle.start_s < previous_stop or cycle.stop_s > self.events.duration_s:
                raise ValueError("cycles must be ordered, nonoverlapping, and within the observation")
            previous_stop = cycle.stop_s
        object.__setattr__(self, "cycles", cycles)
