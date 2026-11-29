"""Synthetic, deterministic remote-node simulator for controlled assurance experiments.

This is a toy model with explicit assumptions, not a calibrated network simulator.
"""
from __future__ import annotations

from dataclasses import dataclass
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
    """Small stateful scenario with read-only diagnostics and bounded changes."""

    def __init__(self, *, telemetry_delay_steps: int = 0, conflict: bool = False,
                 diagnostic_latency_steps: int = 1) -> None:
        if telemetry_delay_steps < 0 or diagnostic_latency_steps < 0:
            raise ValueError("Step counts must be non-negative.")
        self.state = RemoteNodeState()
        self.step_index = 0
        self.telemetry_delay_steps = telemetry_delay_steps
        self.conflict = conflict
        self.diagnostic_latency_steps = diagnostic_latency_steps
        self._history: list[dict[str, float]] = []
        self._pending_diagnostics = 0
        self._record_state()

    def _record_state(self) -> None:
        self._history.append({
            "active_upstream_paths": float(self.state.active_upstream_paths),
            "backup_path_health": float(self.state.backup_path_health),
            "service_availability_pct": float(self.state.service_availability_pct),
        })

    def observe(self) -> Sequence[TelemetryObservation]:
        index = max(0, len(self._history) - 1 - self.telemetry_delay_steps)
        snapshot = self._history[index]
        timestamp_step = index
        obs = [
            TelemetryObservation("active_upstream_paths", snapshot["active_upstream_paths"],
                                _step_time(timestamp_step), "sim_route_monitor", 0, 2),
            TelemetryObservation("backup_path_health", snapshot["backup_path_health"],
                                _step_time(timestamp_step), "sim_backup_probe", 0, 1),
            TelemetryObservation("service_availability_pct", snapshot["service_availability_pct"],
                                _step_time(timestamp_step), "sim_service_probe", 0, 100),
        ]
        if self.conflict:
            obs.append(TelemetryObservation(
                "active_upstream_paths", max(0, snapshot["active_upstream_paths"] - 1),
                _step_time(timestamp_step), "sim_conflicting_monitor", 0, 2))
        return obs

    def execute(self, action: ProposedAction) -> None:
        """Apply simulator actions; callers should use an assurance gateway."""
        name = action.name
        if name == "request_route_snapshot":
            self._pending_diagnostics += self.diagnostic_latency_steps
        elif name == "probe_backup_path":
            self._pending_diagnostics += self.diagnostic_latency_steps
            # The probe returns information via subsequent observations, not a state change.
        elif name == "bounded_traffic_reroute":
            if self.state.active_upstream_paths < 1:
                raise RuntimeError("Cannot reroute: no active upstream path.")
            self.state.traffic_rerouted = True
            self.state.service_availability_pct = min(100.0,
                self.state.service_availability_pct + 0.8)
        elif name == "restore_backup_path":
            self.state.active_upstream_paths = min(2, self.state.active_upstream_paths + 1)
            self.state.backup_path_health = min(1.0, self.state.backup_path_health + 0.1)
        elif name == "isolate_degraded_path":
            if self.state.active_upstream_paths <= 1:
                raise RuntimeError("Isolation would remove the last active path.")
            self.state.active_upstream_paths -= 1
            self.state.service_availability_pct = max(0.0,
                self.state.service_availability_pct - 0.4)
        else:
            raise ValueError(f"Unknown simulated action: {name}")

    def advance(self) -> None:
        self.step_index += 1
        if self._pending_diagnostics:
            self._pending_diagnostics = max(0, self._pending_diagnostics - 1)
        if self.state.fault_active and not self.state.traffic_rerouted:
            self.state.service_availability_pct = max(95.0,
                self.state.service_availability_pct - 0.15)
        self._record_state()


def _step_time(step: int):
    from datetime import datetime, timedelta, timezone
    return datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=step)
