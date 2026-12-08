from datetime import datetime, timezone

from infra_assurance.models import (
    EstimateStatus, Interval, MetricEstimate, ProposedAction, StateEstimate,
)
from infra_assurance.prediction.remote_node import RemoteNodeActionPredictor


def test_predictor_returns_unknown_when_required_metric_is_conflicting():
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    estimate = StateEstimate(now, {
        "active_upstream_paths": MetricEstimate(
            "active_upstream_paths", Interval(1, 2), EstimateStatus.CONFLICTING, 2
        ),
        "service_availability_pct": MetricEstimate(
            "service_availability_pct", Interval(99, 99), EstimateStatus.AVAILABLE, 1
        ),
    })

    outcome = RemoteNodeActionPredictor().predict(
        ProposedAction("reroute-conflict", "bounded_traffic_reroute"), estimate
    )

    assert outcome.metrics == {}
