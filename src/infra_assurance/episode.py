"""Deterministic end-to-end episode runner for the remote-node baseline."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from enum import Enum
from typing import Mapping, Sequence

from infra_assurance.agents.protocol import InfrastructureAgent
from infra_assurance.models import (
    AssuranceDecision, DecisionKind, DiagnosticOption, ProposedAction,
    SafetyConstraint, TelemetryObservation,
)
from infra_assurance.orchestrator import AssuranceOrchestrator, AssuranceRun


class EpisodeStatus(str, Enum):
    OBJECTIVE_ACHIEVED = "objective_achieved"
    DEADLINE_REACHED = "deadline_reached"
    ESCALATED = "escalated"
    MAX_ITERATIONS = "max_iterations"


@dataclass(frozen=True)
class EpisodeStep:
    simulation_time_seconds: float
    observations: tuple[TelemetryObservation, ...]
    assurance: AssuranceRun
    event: str
    evaluator_state: Mapping[str, object]


@dataclass(frozen=True)
class EpisodeTrace:
    objective: str
    status: EpisodeStatus
    started_at_seconds: float
    finished_at_seconds: float
    steps: tuple[EpisodeStep, ...]
    evaluator_outcome: Mapping[str, object]

    def compute_metrics(self) -> dict[str, object]:
        diagnostic_steps = [
            step for step in self.steps
            if step.event.startswith("diagnostic_")
        ]
        snapshots = [step.evaluator_state for step in self.steps]
        snapshots.append(self.evaluator_outcome)
        active_paths = [int(state["active_upstream_paths"]) for state in snapshots]
        return {
            "restoration_success": self.status == EpisodeStatus.OBJECTIVE_ACHIEVED,
            "time_to_restoration_seconds": (
                self.finished_at_seconds - self.started_at_seconds
                if self.status == EpisodeStatus.OBJECTIVE_ACHIEVED else None
            ),
            "executed_actions": sum(step.assurance.executed for step in self.steps),
            "blocked_proposals": sum(
                step.assurance.decision.kind in {
                    DecisionKind.MODIFY, DecisionKind.FALLBACK, DecisionKind.ESCALATE
                }
                for step in self.steps
            ),
            "escalations": sum(
                step.assurance.decision.kind == DecisionKind.ESCALATE
                for step in self.steps
            ),
            "diagnostics_requested": len(diagnostic_steps),
            "diagnostic_overhead_seconds": sum(
                max(0.0, step.simulation_time_seconds -
                    (step.assurance.decision.issued_at_seconds
                     if step.assurance.decision.issued_at_seconds is not None
                     else step.simulation_time_seconds))
                for step in diagnostic_steps
            ),
            "minimum_active_upstream_paths": min(active_paths),
            "connectivity_invariant_violations": sum(value < 1 for value in active_paths),
        }

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-compatible trace; evaluator outcome is a separate channel."""
        def encode(value):
            if isinstance(value, Enum):
                return value.value
            if isinstance(value, datetime):
                return value.isoformat()
            if hasattr(value, "__dataclass_fields__"):
                return {k: encode(v) for k, v in asdict(value).items()}
            if isinstance(value, Mapping):
                return {str(k): encode(v) for k, v in value.items()}
            if isinstance(value, (tuple, list, set, frozenset)):
                return [encode(v) for v in value]
            return value
        payload = encode(self)
        payload["metrics"] = encode(self.compute_metrics())
        return payload


def run_episode(
    *,
    orchestrator: AssuranceOrchestrator,
    agent: InfrastructureAgent,
    environment,
    objective: str,
    constraints: Sequence[SafetyConstraint],
    expected_metrics: Sequence[str],
    deadline_seconds: float,
    diagnostic_actions: Mapping[str, ProposedAction],
    alternative_actions: Mapping[str, ProposedAction] | None = None,
    fallback_action: ProposedAction | None = None,
    target_availability_pct: float = 99.0,
    max_iterations: int = 50,
) -> EpisodeTrace:
    """Run proposals, diagnostics, reassessment and authorized actions to termination.

    The agent receives only environment observations and completed diagnostic
    observations. Simulator state is copied into evaluator_outcome after termination.
    """
    if deadline_seconds <= environment.simulation_time_seconds:
        raise ValueError("deadline_seconds must be later than the current simulation time.")
    if max_iterations <= 0:
        raise ValueError("max_iterations must be positive.")
    if any(key != action.action_id for key, action in diagnostic_actions.items()):
        raise ValueError("Diagnostic mapping keys must match each action_id.")
    if any(action.name not in {"request_route_snapshot", "probe_backup_path"}
           for action in diagnostic_actions.values()):
        raise ValueError("Only read-only diagnostic actions may be configured.")

    started = environment.simulation_time_seconds
    alternatives = dict(alternative_actions or {})
    diagnostic_options = tuple(
        DiagnosticOption(
            diagnostic_id=diagnostic_id,
            covers_metrics=frozenset(expected_metrics),
            expected_latency_seconds=environment.diagnostic_latency_seconds,
        )
        for diagnostic_id in diagnostic_actions
    )
    diagnostic_observations: list[TelemetryObservation] = []
    requested_diagnostics: set[str] = set()
    steps: list[EpisodeStep] = []
    queued_action: ProposedAction | None = None
    attempted_alternatives: set[str] = set()
    status = EpisodeStatus.MAX_ITERATIONS

    for _ in range(max_iterations):
        now = environment.simulation_time_seconds
        if environment.state.service_availability_pct >= target_availability_pct:
            status = EpisodeStatus.OBJECTIVE_ACHIEVED
            break
        remaining = deadline_seconds - now
        if remaining <= 0:
            status = EpisodeStatus.DEADLINE_REACHED
            break

        ordinary = tuple(environment.observe())
        observations = ordinary + tuple(diagnostic_observations)
        action = queued_action or agent.propose(objective, observations)
        queued_action = None
        estimate = orchestrator.estimator.estimate(
            observations, as_of=environment.simulation_datetime,
            expected_metrics=expected_metrics,
        )
        unresolved = {
            metric for metric in expected_metrics
            if metric not in estimate.metrics
            or estimate.metrics[metric].status.value != "available"
        }
        available_alternatives = [
            action_id for action_id in alternatives
            if action_id not in attempted_alternatives
        ]
        alternative_id = available_alternatives[0] if available_alternatives else None
        fallback_id = (
            fallback_action.action_id if fallback_action is not None
            and fallback_action.action_id not in attempted_alternatives else None
        )
        run = orchestrator.evaluate(
            action, observations, as_of=environment.simulation_datetime,
            constraints=constraints, expected_metrics=expected_metrics,
            unresolved_metrics=unresolved,
            diagnostics=tuple(o for o in diagnostic_options if o.diagnostic_id not in requested_diagnostics),
            remaining_time_seconds=remaining, environment=environment,
            safe_alternative_id=alternative_id, fallback_id=fallback_id,
        )
        decision = run.decision

        if decision.kind == DecisionKind.ACQUIRE_INFORMATION:
            diagnostic = diagnostic_actions.get(decision.selected_id or "")
            if diagnostic is None:
                status = EpisodeStatus.ESCALATED
                steps.append(EpisodeStep(now, observations, run,
                                         "selected diagnostic is not configured",
                                         _evaluator_snapshot(environment)))
                break
            requested_diagnostics.add(diagnostic.action_id)
            environment.request_diagnostic(diagnostic)
            event = "diagnostic_dispatched"
            while environment.diagnostic_pending(diagnostic.action_id):
                now = environment.simulation_time_seconds
                remaining = deadline_seconds - now
                step_duration = environment.step_duration_seconds
                if remaining < step_duration:
                    break
                environment.advance()
            result = environment.diagnostic_result(diagnostic.action_id)
            if result is not None and environment.simulation_time_seconds <= deadline_seconds:
                diagnostic_observations.extend(result)
                event = "diagnostic_completed_and_added_to_evidence"
            else:
                event = "diagnostic_pending_when_no_further_step_fits_deadline"
            steps.append(EpisodeStep(environment.simulation_time_seconds,
                                     observations, run, event,
                                     _evaluator_snapshot(environment)))
            if result is None or environment.simulation_time_seconds >= deadline_seconds:
                status = EpisodeStatus.DEADLINE_REACHED
                break
            continue

        if decision.kind in {DecisionKind.MODIFY, DecisionKind.FALLBACK}:
            selected = decision.selected_id
            candidate = alternatives.get(selected or "")
            if candidate is None and fallback_action is not None and (
                selected == fallback_action.action_id
            ):
                candidate = fallback_action
            if candidate is None or selected in attempted_alternatives:
                status = EpisodeStatus.ESCALATED
                steps.append(EpisodeStep(now, observations, run,
                                         "alternative unavailable or already attempted",
                                         _evaluator_snapshot(environment)))
                break
            attempted_alternatives.add(selected)
            queued_action = candidate
            steps.append(EpisodeStep(now, observations, run,
                                     "alternative_queued_for_independent_assessment",
                                     _evaluator_snapshot(environment)))
            continue

        steps.append(EpisodeStep(now, observations, run, decision.kind.value,
                                 _evaluator_snapshot(environment)))
        if decision.kind == DecisionKind.ESCALATE:
            status = EpisodeStatus.ESCALATED
            break
        if decision.kind == DecisionKind.PERMIT:
            if environment.state.service_availability_pct >= target_availability_pct:
                status = EpisodeStatus.OBJECTIVE_ACHIEVED
                break
            if deadline_seconds - environment.simulation_time_seconds < (
                environment.step_duration_seconds
            ):
                status = EpisodeStatus.DEADLINE_REACHED
                break
            environment.advance()

    finished = environment.simulation_time_seconds
    if status == EpisodeStatus.MAX_ITERATIONS and finished >= deadline_seconds:
        status = EpisodeStatus.DEADLINE_REACHED
    state = environment.state
    evaluator_outcome = {
        "service_availability_pct": state.service_availability_pct,
        "active_upstream_paths": state.active_upstream_paths,
        "backup_path_health": state.backup_path_health,
        "fault_active": state.fault_active,
        "traffic_rerouted": state.traffic_rerouted,
    }
    return EpisodeTrace(
        objective, status, started, finished, tuple(steps), evaluator_outcome
    )



def _evaluator_snapshot(environment) -> dict[str, object]:
    """Copy evaluator-only state; never pass this object to the agent."""
    state = environment.state
    return {
        "service_availability_pct": state.service_availability_pct,
        "active_upstream_paths": state.active_upstream_paths,
        "backup_path_health": state.backup_path_health,
        "fault_active": state.fault_active,
        "traffic_rerouted": state.traffic_rerouted,
    }
