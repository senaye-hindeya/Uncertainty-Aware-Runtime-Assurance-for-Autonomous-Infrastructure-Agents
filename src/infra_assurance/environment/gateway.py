"""Minimal execution gate for the simulator."""
from __future__ import annotations
from infra_assurance.models import AssuranceDecision, DecisionKind, ProposedAction


class ExecutionGateway:
    """Only forwards an action when the monitor decision explicitly permits it."""

    def execute(self, action: ProposedAction, decision: AssuranceDecision, environment) -> None:
        if decision.kind != DecisionKind.PERMIT:
            raise PermissionError(f"Execution blocked by monitor decision: {decision.kind.value}")
        if decision.selected_id != action.action_id:
            raise PermissionError(
                "Permit decision is not bound to the action being executed."
            )
        environment.execute(action)
