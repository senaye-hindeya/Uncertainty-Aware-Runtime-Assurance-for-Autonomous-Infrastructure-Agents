"""Synthetic deterministic remote-node simulator.

The discrete transition grid advances step_duration_seconds per step. Externally
visible durations, deadlines and diagnostic latencies are expressed in seconds.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Sequence

from infra_assurance.models import ProposedAction, TelemetryObservation


@dataclass
class RemoteNodeState:
    active_upstream_paths: int = 2
    backup_path_health: float = 0.85
    service_availability_pct: float = 98.7
    fault_active: bool = True
    traffic_rerouted: bool = False


class RemoteNodeEnvironment:
    """Stateful deterministic scenario with delayed telemetry and timed diagnostics."""

    def __init__(
        self, *, telemetry_delay_steps: int = 0, conflict: bool = False,
        diagnostic_latency_steps: int = 1, step_duration_seconds: float = 1.0,
    ) -> None:
        if telemetry_delay_steps < 0 or diagnostic_latency_steps < 0:
            raise ValueError("Step counts must be non-negative.")
        if step_duration_seconds <= 0:
            raise ValueError("step_duration_seconds must be positive.")
        self.state = RemoteNodeState()
        self.step_index = 0
        self.state_revision = 0
        self.step_duration_seconds = float(step_duration_seconds)
        self.telemetry_delay_steps = telemetry_delay_steps
        self.conflict = conflict
        self.diagnostic_latency_steps = diagnostic_latency_steps
        self._history: list[dict[str, float]] = []
        self._pending_diagnostics: dict[str, float] = {}
        self._completed_diagnostics: dict[str, tuple[TelemetryObservation, ...]] = {}
        self._record_state()

    @property
    def simulation_time_seconds(self) -> float:
        return self.step_index * self.step_duration_seconds

    @property
    def simulation_datetime(self) -> datetime:
        return _step_time(self.simulation_time_seconds)

    @property
    def diagnostic_latency_seconds(self) -> float:
        return self.diagnostic_latency_steps * self.step_duration_seconds

    def _record_state(self) -> None:
        self._history.append({
            "active_upstream_paths": float(self.state.active_upstream_paths),
            "backup_path_health": float(self.state.backup_path_health),
            "service_availability_pct": float(self.state.service_availability_pct),
        })

    def _observations_from_snapshot(
        self, snapshot: dict[str, float], timestamp_step: int
    ) -> tuple[TelemetryObservation, ...]:
        observed_at = _step_time(timestamp_step * self.step_duration_seconds)
        observations = [
            TelemetryObservation("active_upstream_paths", snapshot["active_upstream_paths"],
                                 observed_at, "sim_route_monitor"),
            TelemetryObservation("backup_path_health", snapshot["backup_path_health"],
                                 observed_at, "sim_backup_probe"),
            TelemetryObservation("service_availability_pct",
                                 snapshot["service_availability_pct"],
                                 observed_at, "sim_service_probe"),
        ]
        if self.conflict:
            observations.append(TelemetryObservation(
                "active_upstream_paths", max(0, snapshot["active_upstream_paths"] - 1),
                observed_at, "sim_conflicting_monitor",
            ))
        return tuple(observations)

    def observe(self) -> Sequence[TelemetryObservation]:
        index = max(0, len(self._history) - 1 - self.telemetry_delay_steps)
        return self._observations_from_snapshot(self._history[index], index)

    def request_diagnostic(self, action: ProposedAction) -> None:
        if action.name not in {"request_route_snapshot", "probe_backup_path"}:
            raise ValueError("Only read-only diagnostic actions may use this method.")
        self.execute(action)

    def diagnostic_pending(self, diagnostic_id: str) -> bool:
        return diagnostic_id in self._pending_diagnostics

    def diagnostic_result(
        self, diagnostic_id: str
    ) -> tuple[TelemetryObservation, ...] | None:
        return self._completed_diagnostics.get(diagnostic_id)

    def execute(self, action: ProposedAction) -> None:
        name = action.name
        if name in {"request_route_snapshot", "probe_backup_path"}:
            if action.action_id in self._pending_diagnostics or (
                action.action_id in self._completed_diagnostics
            ):
                raise ValueError(f"Duplicate diagnostic action_id: {action.action_id}")
            self._pending_diagnostics[action.action_id] = (
                self.simulation_time_seconds + self.diagnostic_latency_seconds
            )
            self._complete_due_diagnostics()
        elif name == "bounded_traffic_reroute":
            if self.state.active_upstream_paths < 1:
                raise RuntimeError("Cannot reroute: no active upstream path.")
            self.state.traffic_rerouted = True
            self.state.service_availability_pct = min(
                100.0, self.state.service_availability_pct + 0.8
            )
        elif name == "restore_backup_path":
            self.state.active_upstream_paths = min(2, self.state.active_upstream_paths + 1)
            self.state.backup_path_health = min(1.0, self.state.backup_path_health + 0.1)
        elif name == "isolate_degraded_path":
            if self.state.active_upstream_paths <= 1:
                raise RuntimeError("Isolation would remove the last active path.")
            self.state.active_upstream_paths -= 1
            self.state.service_availability_pct = max(
                0.0, self.state.service_availability_pct - 0.4
            )
        else:
            raise ValueError(f"Unknown simulated action: {name}")
        if name not in {"request_route_snapshot", "probe_backup_path"}:
            self.state_revision += 1

    def advance(self) -> None:
        self.step_index += 1
        self.state_revision += 1
        if self.state.fault_active and not self.state.traffic_rerouted:
            self.state.service_availability_pct = max(
                95.0, self.state.service_availability_pct - 0.15
            )
        self._record_state()
        self._complete_due_diagnostics()

    def _complete_due_diagnostics(self) -> None:
        due = [
            diagnostic_id for diagnostic_id, due_time in self._pending_diagnostics.items()
            if due_time <= self.simulation_time_seconds
        ]
        for diagnostic_id in due:
            self._completed_diagnostics[diagnostic_id] = (
                self._observations_from_snapshot(self._history[-1], self.step_index)
            )
            del self._pending_diagnostics[diagnostic_id]


def _step_time(seconds: float) -> datetime:
    return datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=seconds)
