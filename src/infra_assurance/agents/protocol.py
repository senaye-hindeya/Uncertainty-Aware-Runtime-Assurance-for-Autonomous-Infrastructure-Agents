"""Framework-independent interface expected of an infrastructure agent."""
from __future__ import annotations
from typing import Protocol, Sequence
from infra_assurance.models import ProposedAction, TelemetryObservation


class InfrastructureAgent(Protocol):
    def propose(self, objective: str,
                observations: Sequence[TelemetryObservation]) -> ProposedAction:
        """Propose a structured action; do not execute it directly."""
