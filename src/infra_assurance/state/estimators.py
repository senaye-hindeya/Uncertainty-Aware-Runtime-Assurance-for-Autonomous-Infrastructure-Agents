"""State-estimation interface and bounded-interval aggregation baseline."""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from typing import Protocol, Sequence

from infra_assurance.models import (
    EstimateStatus, Interval, MetricEstimate, StateEstimate, TelemetryObservation,
)


class StateEstimator(Protocol):
    def estimate(
        self,
        observations: Sequence[TelemetryObservation],
        *,
        as_of: datetime,
        expected_metrics: Sequence[str] = (),
    ) -> StateEstimate:
        """Return a state estimate including uncertainty and provenance."""


class BoundedIntervalEstimator:
    """Aggregate same-time observations using explicitly supplied hard bounds.

    Only readings with the latest timestamp for a metric are combined. Older
    readings are counted as discarded rather than intersected with newer values:
    the underlying infrastructure state may have changed between observations.

    Overlapping same-time intervals are intersected. If they conflict, their
    outer hull is retained but status is CONFLICTING. Bounds must be genuine
    deterministic measurement bounds; this is not a statistical confidence
    interval, a dynamic state estimator or a formal robust-control estimator.
    """

    def __init__(self, max_age_seconds: float = 60.0) -> None:
        if max_age_seconds < 0:
            raise ValueError("max_age_seconds must be non-negative.")
        self.max_age_seconds = max_age_seconds

    def estimate(
        self,
        observations: Sequence[TelemetryObservation],
        *,
        as_of: datetime,
        expected_metrics: Sequence[str] = (),
    ) -> StateEstimate:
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
            eligible = grouped.get(metric, [])
            discarded_count = discarded.get(metric, 0)
            if not eligible:
                status = EstimateStatus.STALE if discarded_count else EstimateStatus.MISSING
                estimates[metric] = MetricEstimate(
                    metric, None, status, 0, discarded_count
                )
                continue

            latest_timestamp = max(item.observed_at for item in eligible)
            current = [
                item for item in eligible if item.observed_at == latest_timestamp
            ]
            # Do not combine observations from different times without a
            # transition model capable of propagating them to a common time.
            discarded_count += len(eligible) - len(current)

            intervals = [item.interval for item in current]
            low = max(item.lower for item in intervals)
            high = min(item.upper for item in intervals)

            if low <= high:
                combined, status = Interval(low, high), EstimateStatus.AVAILABLE
            else:
                combined = Interval(
                    min(item.lower for item in intervals),
                    max(item.upper for item in intervals),
                )
                status = EstimateStatus.CONFLICTING

            estimates[metric] = MetricEstimate(
                metric=metric,
                interval=combined,
                status=status,
                observation_count=len(current),
                discarded_count=discarded_count,
                sources=tuple(sorted({item.source for item in current})),
            )

        return StateEstimate(as_of, estimates)
