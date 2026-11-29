"""State-estimation interface and bounded-interval baseline."""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from typing import Protocol, Sequence

from infra_assurance.models import EstimateStatus, Interval, MetricEstimate, StateEstimate, TelemetryObservation


class StateEstimator(Protocol):
    def estimate(self, observations: Sequence[TelemetryObservation], *, as_of: datetime,
                 expected_metrics: Sequence[str] = ()) -> StateEstimate:
        """Return a state estimate including uncertainty and provenance."""


class BoundedIntervalEstimator:
    """Combine observations using explicitly supplied hard measurement bounds.

    Intersect overlapping bounds. If bounds conflict, retain their outer hull but
    mark the estimate CONFLICTING so the monitor cannot mistake it for consensus.
    Bounds must be genuine deterministic bounds for this interpretation.
    """

    def __init__(self, max_age_seconds: float = 60.0) -> None:
        if max_age_seconds < 0:
            raise ValueError("max_age_seconds must be non-negative.")
        self.max_age_seconds = max_age_seconds

    def estimate(self, observations: Sequence[TelemetryObservation], *, as_of: datetime,
                 expected_metrics: Sequence[str] = ()) -> StateEstimate:
        grouped: dict[str, list[TelemetryObservation]] = defaultdict(list)
        discarded: dict[str, int] = defaultdict(int)

        for observation in observations:
            age = (as_of - observation.observed_at).total_seconds()
            if age < 0 or age > self.max_age_seconds:
                discarded[observation.metric] += 1
            else:
                grouped[observation.metric].append(observation)

        metrics = set(expected_metrics) | set(grouped) | set(discarded)
        estimates: dict[str, MetricEstimate] = {}
        for metric in sorted(metrics):
            current = grouped.get(metric, [])
            discarded_count = discarded.get(metric, 0)
            if not current:
                status = EstimateStatus.STALE if discarded_count else EstimateStatus.MISSING
                estimates[metric] = MetricEstimate(metric, None, status, 0, discarded_count)
                continue

            intervals = [item.interval for item in current]
            low = max(item.lower for item in intervals)
            high = min(item.upper for item in intervals)
            if low <= high:
                combined, status = Interval(low, high), EstimateStatus.AVAILABLE
            else:
                combined = Interval(min(x.lower for x in intervals), max(x.upper for x in intervals))
                status = EstimateStatus.CONFLICTING

            estimates[metric] = MetricEstimate(
                metric, combined, status, len(current), discarded_count,
                tuple(sorted({item.source for item in current})),
            )
        return StateEstimate(as_of, estimates)
