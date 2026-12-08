import pytest

from infra_assurance.environment.gateway import ExecutionGateway
from infra_assurance.models import AssuranceDecision, DecisionKind, ProposedAction


class RecordingEnvironment:
    def __init__(self):
        self.executed = []
        self.simulation_time_seconds = 0.0
        self.state_revision = 0

    def execute(self, action):
        self.executed.append(action)


def test_gateway_executes_action_bound_to_permit():
    action = ProposedAction("action-1", "bounded_traffic_reroute")
    decision = AssuranceDecision(
        DecisionKind.PERMIT,
        "Assessment satisfied.",
        selected_id="action-1", issued_at_seconds=0.0, valid_until_seconds=10.0, issued_at_revision=0,
    )
    environment = RecordingEnvironment()

    ExecutionGateway().execute(action, decision, environment)

    assert environment.executed == [action]


def test_gateway_rejects_permit_for_different_action():
    action = ProposedAction("action-2", "isolate_degraded_path")
    decision = AssuranceDecision(
        DecisionKind.PERMIT,
        "Assessment satisfied.",
        selected_id="action-1", issued_at_seconds=0.0, valid_until_seconds=10.0,
    )
    environment = RecordingEnvironment()

    with pytest.raises(PermissionError, match="not bound"):
        ExecutionGateway().execute(action, decision, environment)

    assert environment.executed == []


def test_gateway_rejects_permit_without_action_binding():
    action = ProposedAction("action-1", "bounded_traffic_reroute")
    decision = AssuranceDecision(DecisionKind.PERMIT, "Unbound permit.")
    environment = RecordingEnvironment()

    with pytest.raises(PermissionError, match="not bound"):
        ExecutionGateway().execute(action, decision, environment)

    assert environment.executed == []


def test_gateway_rejects_permit_after_same_time_environment_mutation():
    from infra_assurance.environment.remote_node import RemoteNodeEnvironment

    environment = RemoteNodeEnvironment()
    action = ProposedAction("action-after-mutation", "bounded_traffic_reroute")
    decision = AssuranceDecision(
        DecisionKind.PERMIT,
        "Previously assessed.",
        selected_id=action.action_id,
        issued_at_seconds=0.0,
        valid_until_seconds=10.0,
        issued_at_revision=0,
    )
    environment.execute(ProposedAction("intervening-change", "restore_backup_path"))

    with pytest.raises(PermissionError, match="environment revision"):
        ExecutionGateway().execute(action, decision, environment)
