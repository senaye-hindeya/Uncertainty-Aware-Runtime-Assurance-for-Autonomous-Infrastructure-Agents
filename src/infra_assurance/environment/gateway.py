"""Fail-closed execution gate for consequential simulator actions."""
from __future__ import annotations

from math import isclose

from infra_assurance.models import AssuranceDecision, DecisionKind, ProposedAction


class ExecutionGateway:
    """Forward only a fresh, action-bound permit issued at the current sim time."""

    def execute(self, action: ProposedAction, decision: AssuranceDecision, environment) -> None:
        if decision.kind != DecisionKind.PERMIT:
            raise PermissionError(
                f"Execution blocked by monitor decision: {decision.kind.value}"
            )
        if decision.selected_id != action.action_id:
            raise PermissionError("Permit decision is not bound to the action being executed.")

        now = getattr(environment, "simulation_time_seconds", None)
        if now is None:
            raise PermissionError("Environment does not expose simulation time.")
        if decision.issued_at_seconds is None or not isclose(
            decision.issued_at_seconds, now, rel_tol=0.0, abs_tol=1e-9
        ):
            raise PermissionError("Permit is stale or has no simulation-time issue timestamp.")
        if decision.valid_until_seconds is None or now > decision.valid_until_seconds:
            raise PermissionError("Permit has expired or has no valid-until timestamp.")
        revision = getattr(environment, "state_revision", None)
        if revision is None or decision.issued_at_revision != revision:
            raise PermissionError("Permit is stale or has no matching environment revision.")

        environment.execute(action)
