"""Framework-independent interface for a timed infrastructure environment."""
from __future__ import annotations

from datetime import datetime
from typing import Protocol, Sequence

from infra_assurance.models import ProposedAction, TelemetryObservation


class InfrastructureEnvironment(Protocol):
    @property
    def simulation_time_seconds(self) -> float:
        """Current simulation clock, in seconds."""
    @property
    def simulation_datetime(self) -> datetime:
        """UTC timestamp corresponding to the simulation clock."""
    @property
    def state_revision(self) -> int:
        """Monotonic revision invalidating permits after state changes."""
    @property
    def step_duration_seconds(self) -> float:
        """Duration advanced by one discrete simulator step."""
    @property
    def diagnostic_latency_seconds(self) -> float:
        """Configured read-only diagnostic latency, in seconds."""
    def observe(self) -> Sequence[TelemetryObservation]:
        """Return only observations permitted by the scenario model."""
    def request_diagnostic(self, action: ProposedAction) -> None:
        """Dispatch a read-only diagnostic request."""
    def diagnostic_pending(self, diagnostic_id: str) -> bool:
        """Whether a dispatched diagnostic is still pending."""
    def diagnostic_result(
        self, diagnostic_id: str
    ) -> Sequence[TelemetryObservation] | None:
        """Return a completed diagnostic result, or None while pending/unknown."""
    def execute(self, action: ProposedAction) -> None:
        """Apply a consequential action only after gateway authorization."""
    def advance(self) -> None:
        """Advance the deterministic simulation clock by one configured step."""
