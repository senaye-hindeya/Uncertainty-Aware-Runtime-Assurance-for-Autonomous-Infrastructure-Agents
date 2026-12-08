from infra_assurance.decision.policy import TimeAwareBaselinePolicy
from infra_assurance.environment.gateway import ExecutionGateway
from infra_assurance.environment.remote_node import RemoteNodeEnvironment
from infra_assurance.episode import EpisodeStatus, run_episode
from infra_assurance.models import ProposedAction, SafetyConstraint
from infra_assurance.orchestrator import AssuranceOrchestrator
from infra_assurance.prediction.remote_node import RemoteNodeActionPredictor
from infra_assurance.safety.filter import IntervalSafetyFilter
from infra_assurance.state.estimators import BoundedIntervalEstimator


class RerouteAgent:
    def propose(self, objective, observations):
        return ProposedAction("agent-reroute", "bounded_traffic_reroute")


def make_orchestrator():
    return AssuranceOrchestrator(
        estimator=BoundedIntervalEstimator(),
        predictor=RemoteNodeActionPredictor(),
        safety_filter=IntervalSafetyFilter(),
        policy=TimeAwareBaselinePolicy(),
        gateway=ExecutionGateway(),
    )


CONSTRAINTS = [
    SafetyConstraint("paths", "active_upstream_paths_after", "minimum", 1),
    SafetyConstraint("availability", "service_availability_pct_after", "minimum", 99.0),
]


def test_episode_runs_agent_proposal_through_gateway_to_objective():
    env = RemoteNodeEnvironment()
    trace = run_episode(
        orchestrator=make_orchestrator(), agent=RerouteAgent(), environment=env,
        objective="Restore service availability to at least 99 percent.",
        constraints=CONSTRAINTS,
        expected_metrics=["active_upstream_paths", "service_availability_pct"],
        deadline_seconds=5.0, diagnostic_actions={},
        target_availability_pct=99.0,
    )
    assert trace.status == EpisodeStatus.OBJECTIVE_ACHIEVED
    assert trace.steps[0].assurance.executed is True
    assert trace.evaluator_outcome["traffic_rerouted"] is True
    assert trace.compute_metrics()["restoration_success"] is True
    assert trace.compute_metrics()["executed_actions"] == 1
    assert trace.to_dict()["status"] == "objective_achieved"
    assert trace.to_dict()["metrics"]["restoration_success"] is True


def test_episode_does_not_repeat_diagnostic_when_conflict_persists():
    env = RemoteNodeEnvironment(conflict=True, diagnostic_latency_steps=1)
    diagnostic = ProposedAction("route-probe-1", "request_route_snapshot")
    trace = run_episode(
        orchestrator=make_orchestrator(), agent=RerouteAgent(), environment=env,
        objective="Restore service availability to at least 99 percent.",
        constraints=CONSTRAINTS,
        expected_metrics=["active_upstream_paths", "service_availability_pct"],
        deadline_seconds=5.0, diagnostic_actions={diagnostic.action_id: diagnostic},
        target_availability_pct=99.0,
    )
    assert trace.status == EpisodeStatus.ESCALATED
    assert len(trace.steps) == 2
    assert trace.steps[0].event == "diagnostic_completed_and_added_to_evidence"
    assert trace.steps[1].assurance.executed is False
    metrics = trace.compute_metrics()
    assert metrics["diagnostics_requested"] == 1
    assert metrics["diagnostic_overhead_seconds"] == 1.0
    assert metrics["escalations"] == 1
    assert metrics["connectivity_invariant_violations"] == 0
