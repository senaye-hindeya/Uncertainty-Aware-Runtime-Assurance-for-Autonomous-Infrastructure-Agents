"""Framework-independent interface for a stateful infrastructure environment."""
from __future__ import annotations
from typing import Protocol, Sequence
from infra_assurance.models import ProposedAction, TelemetryObservation


class InfrastructureEnvironment(Protocol):
    def observe(self) -> Sequence[TelemetryObservation]:
        """Return only observations permitted by the scenario model."""
    def execute(self, action: ProposedAction) -> None:
        """Apply an action only after the assurance gateway authorises it."""
    def advance(self) -> None:
        """Advance the environment dynamics or simulation clock."""
