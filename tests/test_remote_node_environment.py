from infra_assurance.environment.remote_node import RemoteNodeEnvironment
from infra_assurance.environment.gateway import ExecutionGateway
from infra_assurance.models import AssuranceDecision, DecisionKind, ProposedAction


def test_observation_does_not_expose_internal_state_object():
    env = RemoteNodeEnvironment()
    observations = env.observe()
    assert all(not hasattr(o, "fault_active") for o in observations)


def test_isolation_refuses_removing_last_path():
    env = RemoteNodeEnvironment()
    env.state.active_upstream_paths = 1
    try:
        env.execute(ProposedAction("a", "isolate_degraded_path"))
    except RuntimeError:
        pass
    else:
        raise AssertionError("Should refuse isolation of the last path.")


def test_gateway_blocks_unapproved_action():
    env = RemoteNodeEnvironment()
    gateway = ExecutionGateway()
    action = ProposedAction("a", "bounded_traffic_reroute")
    decision = AssuranceDecision(DecisionKind.ESCALATE, "uncertain")
    try:
        gateway.execute(action, decision, env)
    except PermissionError:
        pass
    else:
        raise AssertionError("Gateway should block non-permit decision.")


def test_gateway_forwards_only_permit():
    env = RemoteNodeEnvironment()
    gateway = ExecutionGateway()
    action = ProposedAction("a", "bounded_traffic_reroute")
    decision = AssuranceDecision(DecisionKind.PERMIT, "baseline test permit")
    before = env.state.service_availability_pct
    gateway.execute(action, decision, env)
    assert env.state.service_availability_pct > before


def test_environment_advance_changes_state():
    env = RemoteNodeEnvironment()
    before = env.state.service_availability_pct
    env.advance()
    assert env.state.service_availability_pct < before
