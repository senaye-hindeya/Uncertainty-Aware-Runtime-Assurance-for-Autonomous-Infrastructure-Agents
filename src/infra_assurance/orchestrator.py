"""Single-proposal assurance orchestration.

Episode-level sequencing is implemented separately in episode.py. This module
keeps the atomic assess-and-authorize operation small and auditable.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Sequence

from infra_assurance.decision.policy import TimeAwareBaselinePolicy
from infra_assurance.environment.gateway import ExecutionGateway
from infra_assurance.environment.protocol import InfrastructureEnvironment
from infra_assurance.models import (
    AssuranceDecision, DecisionKind, DiagnosticOption, OutcomeEnvelope,
    ProposedAction, SafetyAssessment, SafetyConstraint, StateEstimate,
    TelemetryObservation,
)
from infra_assurance.prediction.interfaces import OutcomePredictor
from infra_assurance.safety.filter import IntervalSafetyFilter
from infra_assurance.state.estimators import StateEstimator


@dataclass(frozen=True)
class AssuranceRun:
    action: ProposedAction
    estimate: StateEstimate
    prediction: OutcomeEnvelope
    assessment: SafetyAssessment
    decision: AssuranceDecision
    executed: bool


class AssuranceOrchestrator:
    """Connect estimation, prediction, filtering, policy and execution gateway."""

    def __init__(
        self, *, estimator: StateEstimator, predictor: OutcomePredictor,
        safety_filter: IntervalSafetyFilter, policy: TimeAwareBaselinePolicy,
        gateway: ExecutionGateway,
    ) -> None:
        self.estimator = estimator
        self.predictor = predictor
        self.safety_filter = safety_filter
        self.policy = policy
        self.gateway = gateway

    def evaluate(
        self,
        action: ProposedAction,
        observations: Sequence[TelemetryObservation],
        *,
        as_of: datetime,
        constraints: Sequence[SafetyConstraint],
        expected_metrics: Sequence[str],
        unresolved_metrics: set[str],
        diagnostics: Sequence[DiagnosticOption] = (),
        remaining_time_seconds: float,
        environment: InfrastructureEnvironment | None = None,
        safe_alternative_id: str | None = None,
        fallback_id: str | None = None,
    ) -> AssuranceRun:
        if environment is not None and as_of != environment.simulation_datetime:
            raise ValueError(
                "as_of must match the environment current simulation timestamp."
            )
        estimate = self.estimator.estimate(
            observations, as_of=as_of, expected_metrics=expected_metrics
        )
        prediction = self.predictor.predict(action, estimate)
        assessment = self.safety_filter.assess(prediction, constraints)
        now_seconds = (
            None if environment is None else environment.simulation_time_seconds
        )
        now_revision = None if environment is None else environment.state_revision
        decision = self.policy.decide(
            assessment,
            unresolved_metrics=unresolved_metrics,
            diagnostics=diagnostics,
            remaining_time_seconds=remaining_time_seconds,
            proposed_action_id=action.action_id,
            safe_alternative_id=safe_alternative_id,
            fallback_id=fallback_id,
            now_seconds=now_seconds,
            now_revision=now_revision,
        )

        executed = False
        if decision.kind == DecisionKind.PERMIT:
            if environment is None:
                raise ValueError("An environment is required to execute a permitted action.")
            self.gateway.execute(action, decision, environment)
            executed = True

        return AssuranceRun(action, estimate, prediction, assessment, decision, executed)
