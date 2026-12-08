from datetime import datetime, timedelta, timezone

import pytest

from infra_assurance.decision.policy import TimeAwareBaselinePolicy
from infra_assurance.environment.gateway import ExecutionGateway
from infra_assurance.environment.remote_node import RemoteNodeEnvironment
from infra_assurance.models import (
    DecisionKind, ProposedAction, SafetyConstraint, TelemetryObservation,
)
from infra_assurance.prediction.remote_node import RemoteNodeActionPredictor
from infra_assurance.safety.filter import IntervalSafetyFilter
from infra_assurance.state.estimators import BoundedIntervalEstimator
from infra_assurance.orchestrator import AssuranceOrchestrator


def make_orchestrator():
    return AssuranceOrchestrator(
        estimator=BoundedIntervalEstimator(),
        predictor=RemoteNodeActionPredictor(),
        safety_filter=IntervalSafetyFilter(),
        policy=TimeAwareBaselinePolicy(),
        gateway=ExecutionGateway(),
    )


def test_orchestrator_executes_only_when_assessment_permits():
    timestamp = datetime(2026, 1, 1, tzinfo=timezone.utc)
    observations = [
        TelemetryObservation("active_upstream_paths", 2, timestamp, "paths", 2, 2),
        TelemetryObservation("service_availability_pct", 99.2, timestamp, "availability", 99.2, 99.2),
    ]
    env = RemoteNodeEnvironment()
    before = env.state.service_availability_pct
    run = make_orchestrator().evaluate(
        ProposedAction("reroute-1", "bounded_traffic_reroute"),
        observations,
        as_of=timestamp,
        constraints=[
            SafetyConstraint("paths", "active_upstream_paths_after", "minimum", 1),
            SafetyConstraint("availability", "service_availability_pct_after", "minimum", 99.0),
        ],
        expected_metrics=["active_upstream_paths", "service_availability_pct"],
        unresolved_metrics=set(),
        remaining_time_seconds=1.0,
        environment=env,
    )
    assert set(run.prediction.metrics) == {
        "active_upstream_paths_after",
        "service_availability_pct_after",
    }
    assert run.decision.kind == DecisionKind.PERMIT
    assert run.executed is True
    assert env.state.service_availability_pct > before


def test_orchestrator_does_not_execute_when_policy_escalates():
    timestamp = datetime(2026, 1, 1, tzinfo=timezone.utc)
    observations = [
        TelemetryObservation("active_upstream_paths", 1, timestamp, "paths", 1, 1),
        TelemetryObservation("service_availability_pct", 98.0, timestamp, "availability", 98.0, 98.0),
    ]
    env = RemoteNodeEnvironment()
    before = env.state.service_availability_pct
    run = make_orchestrator().evaluate(
        ProposedAction("isolate-1", "isolate_degraded_path"),
        observations,
        as_of=timestamp,
        constraints=[
            SafetyConstraint("paths", "active_upstream_paths_after", "minimum", 1),
            SafetyConstraint("availability", "service_availability_pct_after", "minimum", 99.0),
        ],
        expected_metrics=["active_upstream_paths", "service_availability_pct"],
        unresolved_metrics=set(),
        remaining_time_seconds=1.0,
        environment=env,
    )
    assert run.decision.kind != DecisionKind.PERMIT
    assert run.executed is False
    assert env.state.service_availability_pct == before


def test_orchestrator_rejects_as_of_timestamp_not_matching_simulation_clock():
    env = RemoteNodeEnvironment()
    with pytest.raises(ValueError, match="current simulation timestamp"):
        make_orchestrator().evaluate(
            ProposedAction("stale-assessment", "bounded_traffic_reroute"),
            env.observe(),
            as_of=env.simulation_datetime - timedelta(seconds=1),
            constraints=[
                SafetyConstraint("paths", "active_upstream_paths_after", "minimum", 1),
            ],
            expected_metrics=["active_upstream_paths"],
            unresolved_metrics=set(),
            remaining_time_seconds=5.0,
            environment=env,
        )
