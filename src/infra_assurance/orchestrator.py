"""Single-step orchestration of the reference assurance pipeline.

This connects existing baseline components; it is not a complete agent loop.
Diagnostics and alternative/fallback execution are deliberately not dispatched
automatically in this first version.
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
    """Trace of one proposal through the monitor, before/after gateway execution."""

    action: ProposedAction
    estimate: StateEstimate
    prediction: OutcomeEnvelope
    assessment: SafetyAssessment
    decision: AssuranceDecision
    executed: bool


class AssuranceOrchestrator:
    """Connect estimator, predictor, filter, policy and gateway for one proposal."""

    def __init__(
        self,
        *,
        estimator: StateEstimator,
        predictor: OutcomePredictor,
        safety_filter: IntervalSafetyFilter,
        policy: TimeAwareBaselinePolicy,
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
        remaining_time_ms: int,
        environment: InfrastructureEnvironment | None = None,
        safe_alternative_id: str | None = None,
        fallback_id: str | None = None,
    ) -> AssuranceRun:
        """Assess a proposal and dispatch it only if the policy returns PERMIT.

        This intentionally does not execute diagnostics, modifications, or
        fallbacks. Those decisions are returned for a future explicit dispatcher.
        """
        estimate = self.estimator.estimate(
            observations, as_of=as_of, expected_metrics=expected_metrics
        )
        prediction = self.predictor.predict(action, estimate)
        assessment = self.safety_filter.assess(prediction, constraints)
        decision = self.policy.decide(
            assessment,
            unresolved_metrics=unresolved_metrics,
            diagnostics=diagnostics,
            remaining_time_ms=remaining_time_ms,
            proposed_action_id=action.action_id,
            safe_alternative_id=safe_alternative_id,
            fallback_id=fallback_id,
        )

        executed = False
        if decision.kind == DecisionKind.PERMIT:
            if environment is None:
                raise ValueError("An environment is required to execute a permitted action.")
            self.gateway.execute(action, decision, environment)
            executed = True

        return AssuranceRun(action, estimate, prediction, assessment, decision, executed)
