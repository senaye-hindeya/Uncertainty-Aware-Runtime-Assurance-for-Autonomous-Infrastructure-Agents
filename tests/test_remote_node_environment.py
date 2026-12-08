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
    decision = AssuranceDecision(
        DecisionKind.PERMIT, "baseline test permit", selected_id=action.action_id,
        remaining_time_seconds=10, issued_at_seconds=0, valid_until_seconds=10,
        issued_at_revision=0,
    )
    before = env.state.service_availability_pct
    gateway.execute(action, decision, env)
    assert env.state.service_availability_pct > before


def test_environment_advance_changes_state():
    env = RemoteNodeEnvironment()
    before = env.state.service_availability_pct
    env.advance()
    assert env.state.service_availability_pct < before


def test_diagnostic_is_pending_until_configured_latency_elapses():
    env = RemoteNodeEnvironment(diagnostic_latency_steps=3)
    action = ProposedAction("diag-1", "request_route_snapshot")

    env.execute(action)
    assert env.diagnostic_result("diag-1") is None

    env.advance()
    assert env.diagnostic_result("diag-1") is None
    env.advance()
    assert env.diagnostic_result("diag-1") is None
    env.advance()

    result = env.diagnostic_result("diag-1")
    assert result is not None
    assert {item.observed_at for item in result} == {
        result[0].observed_at
    }


def test_zero_latency_diagnostic_completes_immediately():
    env = RemoteNodeEnvironment(diagnostic_latency_steps=0)
    env.execute(ProposedAction("diag-zero", "probe_backup_path"))

    result = env.diagnostic_result("diag-zero")
    assert result is not None
    assert all(item.observed_at == result[0].observed_at for item in result)


def test_diagnostic_result_is_fresh_even_when_ordinary_telemetry_is_delayed():
    env = RemoteNodeEnvironment(telemetry_delay_steps=3, diagnostic_latency_steps=1)
    env.advance()
    env.execute(ProposedAction("diag-fresh", "request_route_snapshot"))
    env.advance()

    ordinary = env.observe()
    diagnostic = env.diagnostic_result("diag-fresh")
    assert diagnostic is not None
    assert diagnostic[0].observed_at > ordinary[0].observed_at


def test_duplicate_diagnostic_id_is_rejected():
    env = RemoteNodeEnvironment(diagnostic_latency_steps=0)
    action = ProposedAction("same-id", "request_route_snapshot")
    env.execute(action)
    try:
        env.execute(action)
    except ValueError:
        pass
    else:
        raise AssertionError("Duplicate diagnostic IDs must be rejected.")


def test_diagnostic_latency_uses_explicit_step_duration_seconds():
    env = RemoteNodeEnvironment(
        diagnostic_latency_steps=2, step_duration_seconds=0.5
    )
    assert env.diagnostic_latency_seconds == 1.0
    diagnostic = ProposedAction("half-second-grid", "request_route_snapshot")
    env.request_diagnostic(diagnostic)
    env.advance()
    assert env.diagnostic_pending(diagnostic.action_id)
    env.advance()
    assert env.diagnostic_result(diagnostic.action_id) is not None
    assert env.simulation_time_seconds == 1.0
