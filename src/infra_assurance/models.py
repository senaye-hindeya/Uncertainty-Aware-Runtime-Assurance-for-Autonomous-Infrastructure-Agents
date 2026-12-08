"""Typed data models shared by reference assurance components."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Literal, Mapping


@dataclass(frozen=True)
class Interval:
    lower: float
    upper: float

    def __post_init__(self) -> None:
        if self.lower > self.upper:
            raise ValueError("Interval lower bound must not exceed upper bound.")


class EstimateStatus(str, Enum):
    AVAILABLE = "available"
    MISSING = "missing"
    STALE = "stale"
    CONFLICTING = "conflicting"


@dataclass(frozen=True)
class TelemetryObservation:
    metric: str
    value: float
    observed_at: datetime
    source: str
    lower_bound: float | None = None
    upper_bound: float | None = None

    def __post_init__(self) -> None:
        low = self.value if self.lower_bound is None else self.lower_bound
        high = self.value if self.upper_bound is None else self.upper_bound
        if low > self.value or high < self.value or low > high:
            raise ValueError("Observation bounds must contain the observed value.")

    @property
    def interval(self) -> Interval:
        return Interval(
            self.value if self.lower_bound is None else self.lower_bound,
            self.value if self.upper_bound is None else self.upper_bound,
        )


@dataclass(frozen=True)
class MetricEstimate:
    metric: str
    interval: Interval | None
    status: EstimateStatus
    observation_count: int
    discarded_count: int = 0
    sources: tuple[str, ...] = ()


@dataclass(frozen=True)
class StateEstimate:
    as_of: datetime
    metrics: Mapping[str, MetricEstimate] = field(default_factory=dict)


@dataclass(frozen=True)
class ProposedAction:
    action_id: str
    name: str
    parameters: Mapping[str, Any] = field(default_factory=dict)
    sequence_index: int = 0


@dataclass(frozen=True)
class OutcomeEnvelope:
    metrics: Mapping[str, Interval]
    horizon_seconds: float | None = None
    predictor_id: str = "unspecified"


class SafetyStatus(str, Enum):
    SATISFIED = "satisfied"
    VIOLATED = "violated"
    UNCERTAIN = "uncertain"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class SafetyConstraint:
    constraint_id: str
    metric: str
    operator: Literal["minimum", "maximum"]
    threshold: float
    description: str = ""


@dataclass(frozen=True)
class ConstraintResult:
    constraint_id: str
    metric: str
    status: SafetyStatus
    observed_interval: Interval | None
    explanation: str


@dataclass(frozen=True)
class SafetyAssessment:
    status: SafetyStatus
    results: tuple[ConstraintResult, ...]


class DecisionKind(str, Enum):
    PERMIT = "permit"
    ACQUIRE_INFORMATION = "acquire_information"
    MODIFY = "modify"
    FALLBACK = "fallback"
    ESCALATE = "escalate"


@dataclass(frozen=True)
class DiagnosticOption:
    """Read-only information request with latency expressed in simulation seconds."""

    diagnostic_id: str
    covers_metrics: frozenset[str]
    expected_latency_seconds: float
    available: bool = True

    def __post_init__(self) -> None:
        if self.expected_latency_seconds < 0:
            raise ValueError("Diagnostic latency must be non-negative.")
        if not self.diagnostic_id:
            raise ValueError("Diagnostic ID must be non-empty.")


@dataclass(frozen=True)
class AssuranceDecision:
    kind: DecisionKind
    reason: str
    selected_id: str | None = None
    remaining_time_seconds: float | None = None
    issued_at_seconds: float | None = None
    valid_until_seconds: float | None = None
    issued_at_revision: int | None = None
