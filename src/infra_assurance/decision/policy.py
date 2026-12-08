"""Conservative time-aware decision-policy baseline."""
from __future__ import annotations

from typing import Sequence

from infra_assurance.models import (
    AssuranceDecision, DecisionKind, DiagnosticOption, SafetyAssessment, SafetyStatus,
)


class TimeAwareBaselinePolicy:
    """Heuristic baseline, not an optimal value-of-information policy.

    All simulated durations and budgets use seconds. Wall-clock execution time
    is deliberately outside this policy's simulation-time budget.
    """

    def decide(
        self,
        assessment: SafetyAssessment,
        *,
        unresolved_metrics: set[str],
        diagnostics: Sequence[DiagnosticOption],
        remaining_time_seconds: float,
        proposed_action_id: str | None = None,
        safe_alternative_id: str | None = None,
        fallback_id: str | None = None,
        now_seconds: float | None = None,
        now_revision: int | None = None,
    ) -> AssuranceDecision:
        if remaining_time_seconds < 0:
            raise ValueError("remaining_time_seconds must be non-negative.")
        if now_seconds is not None and now_seconds < 0:
            raise ValueError("now_seconds must be non-negative.")

        valid_until = (
            None if now_seconds is None else now_seconds + remaining_time_seconds
        )

        if assessment.status == SafetyStatus.SATISFIED and assessment.results:
            if not proposed_action_id:
                return AssuranceDecision(
                    DecisionKind.ESCALATE,
                    "A permit must be bound to the specific proposed action.",
                    remaining_time_seconds=remaining_time_seconds,
                    issued_at_seconds=now_seconds,
                    valid_until_seconds=valid_until,
                issued_at_revision=now_revision,
                )
            return AssuranceDecision(
                DecisionKind.PERMIT,
                "All supplied outcome intervals satisfy configured constraints.",
                selected_id=proposed_action_id,
                remaining_time_seconds=remaining_time_seconds,
                issued_at_seconds=now_seconds,
                valid_until_seconds=valid_until,
            )

        if assessment.status == SafetyStatus.VIOLATED:
            if safe_alternative_id:
                return AssuranceDecision(
                    DecisionKind.MODIFY,
                    "Predicted constraint violation; the alternative must be independently assessed.",
                    safe_alternative_id, remaining_time_seconds, now_seconds, valid_until, now_revision,
                )
            if fallback_id:
                return AssuranceDecision(
                    DecisionKind.FALLBACK,
                    "Predicted constraint violation; the fallback must be independently assessed.",
                    fallback_id, remaining_time_seconds, now_seconds, valid_until, now_revision,
                )
            return AssuranceDecision(
                DecisionKind.ESCALATE,
                "Predicted violation and no alternative or fallback was supplied.",
                remaining_time_seconds=remaining_time_seconds,
                issued_at_seconds=now_seconds,
                valid_until_seconds=valid_until,
            )

        feasible = [
            option for option in diagnostics
            if unresolved_metrics
            and option.available
            and unresolved_metrics.issubset(option.covers_metrics)
            and option.expected_latency_seconds <= remaining_time_seconds
        ]
        if feasible:
            selected = min(feasible, key=lambda option: option.expected_latency_seconds)
            return AssuranceDecision(
                DecisionKind.ACQUIRE_INFORMATION,
                "Diagnostic covers all unresolved metrics and fits the remaining simulation-time budget.",
                selected.diagnostic_id, remaining_time_seconds, now_seconds, valid_until, now_revision,
            )

        if safe_alternative_id:
            return AssuranceDecision(
                DecisionKind.MODIFY,
                "Uncertainty cannot be resolved in time; independently assess the alternative.",
                safe_alternative_id, remaining_time_seconds, now_seconds, valid_until,
            )
        if fallback_id:
            return AssuranceDecision(
                DecisionKind.FALLBACK,
                "Uncertainty cannot be resolved in time; independently assess the fallback.",
                fallback_id, remaining_time_seconds, now_seconds, valid_until,
            )
        return AssuranceDecision(
            DecisionKind.ESCALATE,
            "Evidence is insufficient and no feasible diagnostic, alternative or fallback was supplied.",
            remaining_time_seconds=remaining_time_seconds,
            issued_at_seconds=now_seconds,
            valid_until_seconds=valid_until,
        )
