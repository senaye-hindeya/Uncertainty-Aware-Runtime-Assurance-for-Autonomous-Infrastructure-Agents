from datetime import datetime, timedelta, timezone

from infra_assurance.decision.policy import TimeAwareBaselinePolicy
from infra_assurance.models import (
    DecisionKind, DiagnosticOption, EstimateStatus, Interval, OutcomeEnvelope,
    SafetyAssessment, SafetyConstraint, SafetyStatus, TelemetryObservation,
)
from infra_assurance.safety.filter import IntervalSafetyFilter
from infra_assurance.state.estimators import BoundedIntervalEstimator


def test_estimator_intersects_consistent_same_time_hard_bounds():
    now = datetime.now(timezone.utc)
    observations = [
        TelemetryObservation("paths", 2, now, "a", 1, 3),
        TelemetryObservation("paths", 2, now, "b", 2, 4),
    ]
    estimate = BoundedIntervalEstimator().estimate(observations, as_of=now).metrics["paths"]
    assert estimate.status == EstimateStatus.AVAILABLE
    assert estimate.interval == Interval(2, 3)


def test_estimator_marks_conflicting_same_time_sources():
    now = datetime.now(timezone.utc)
    observations = [
        TelemetryObservation("paths", 1, now, "a", 1, 1),
        TelemetryObservation("paths", 3, now, "b", 3, 3),
    ]
    estimate = BoundedIntervalEstimator().estimate(observations, as_of=now).metrics["paths"]
    assert estimate.status == EstimateStatus.CONFLICTING
    assert estimate.interval == Interval(1, 3)


def test_estimator_does_not_combine_different_observation_times():
    now = datetime.now(timezone.utc)
    observations = [
        TelemetryObservation("paths", 2, now - timedelta(seconds=5), "older", 1, 3),
        TelemetryObservation("paths", 1, now, "latest", 1, 1),
    ]
    estimate = BoundedIntervalEstimator().estimate(observations, as_of=now).metrics["paths"]
    assert estimate.status == EstimateStatus.AVAILABLE
    assert estimate.interval == Interval(1, 1)
    assert estimate.observation_count == 1
    assert estimate.discarded_count == 1


def test_estimator_does_not_use_stale_observation():
    now = datetime.now(timezone.utc)
    observations = [TelemetryObservation("paths", 2, now - timedelta(seconds=120), "old", 2, 2)]
    estimate = BoundedIntervalEstimator(60).estimate(
        observations, as_of=now, expected_metrics=["paths"]
    ).metrics["paths"]
    assert estimate.status == EstimateStatus.STALE
    assert estimate.interval is None


def test_filter_marks_interval_crossing_threshold_uncertain():
    result = IntervalSafetyFilter().assess(
        OutcomeEnvelope({"availability": Interval(98.5, 99.5)}),
        [SafetyConstraint("SC-1", "availability", "minimum", 99.0)],
    )
    assert result.status == SafetyStatus.UNCERTAIN


def test_filter_satisfied_only_if_whole_interval_meets_constraint():
    result = IntervalSafetyFilter().assess(
        OutcomeEnvelope({"paths_after": Interval(1, 2)}),
        [SafetyConstraint("SC-1", "paths_after", "minimum", 1)],
    )
    assert result.status == SafetyStatus.SATISFIED


def test_filter_does_not_treat_empty_specification_as_safe():
    result = IntervalSafetyFilter().assess(OutcomeEnvelope({}), [])
    assert result.status == SafetyStatus.UNKNOWN


def test_policy_requests_diagnostic_only_within_time_budget():
    assessment = IntervalSafetyFilter().assess(
        OutcomeEnvelope({"availability": Interval(98.5, 99.5)}),
        [SafetyConstraint("SC-1", "availability", "minimum", 99.0)],
    )
    decision = TimeAwareBaselinePolicy().decide(
        assessment,
        unresolved_metrics={"availability"},
        diagnostics=[DiagnosticOption("probe", frozenset({"availability"}), 1200)],
        remaining_time_ms=2000,
    )
    assert decision.kind == DecisionKind.ACQUIRE_INFORMATION


def test_policy_does_not_select_diagnostic_without_known_unresolved_metrics():
    assessment = SafetyAssessment(SafetyStatus.UNKNOWN, ())
    decision = TimeAwareBaselinePolicy().decide(
        assessment,
        unresolved_metrics=set(),
        diagnostics=[DiagnosticOption("probe", frozenset({"availability"}), 100)],
        remaining_time_ms=2000,
    )
    assert decision.kind == DecisionKind.ESCALATE


def test_policy_escalates_if_diagnostic_misses_deadline_and_no_fallback():
    assessment = IntervalSafetyFilter().assess(
        OutcomeEnvelope({"availability": Interval(98.5, 99.5)}),
        [SafetyConstraint("SC-1", "availability", "minimum", 99.0)],
    )
    decision = TimeAwareBaselinePolicy().decide(
        assessment,
        unresolved_metrics={"availability"},
        diagnostics=[DiagnosticOption("slow_probe", frozenset({"availability"}), 3000)],
        remaining_time_ms=1000,
    )
    assert decision.kind == DecisionKind.ESCALATE
