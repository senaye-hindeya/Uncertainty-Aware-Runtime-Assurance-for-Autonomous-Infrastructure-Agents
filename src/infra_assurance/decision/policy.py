"""Conservative time-aware decision-policy baseline."""
from __future__ import annotations
from typing import Sequence
from infra_assurance.models import (
    AssuranceDecision, DecisionKind, DiagnosticOption, SafetyAssessment, SafetyStatus,
)


class TimeAwareBaselinePolicy:
    """Heuristic baseline, not an optimal value-of-information policy.

    Request diagnostics only when the unresolved metrics are explicit, the
    diagnostic covers all of them, and it fits the available time budget.
    """

    def decide(self, assessment: SafetyAssessment, *, unresolved_metrics: set[str],
               diagnostics: Sequence[DiagnosticOption], remaining_time_ms: int,
               proposed_action_id: str | None = None,
               safe_alternative_id: str | None = None,
               fallback_id: str | None = None) -> AssuranceDecision:
        if remaining_time_ms < 0:
            raise ValueError("remaining_time_ms must be non-negative.")

        if assessment.status == SafetyStatus.SATISFIED and assessment.results:
            if not proposed_action_id:
                return AssuranceDecision(DecisionKind.ESCALATE,
                    "A permit must be bound to the specific proposed action.",
                    remaining_time_ms=remaining_time_ms)
            return AssuranceDecision(DecisionKind.PERMIT,
                "All supplied outcome intervals satisfy configured constraints.",
                selected_id=proposed_action_id,
                remaining_time_ms=remaining_time_ms)

        if assessment.status == SafetyStatus.VIOLATED:
            if safe_alternative_id:
                return AssuranceDecision(DecisionKind.MODIFY,
                    "Predicted constraint violation; use the supplied prevalidated alternative.",
                    safe_alternative_id, remaining_time_ms)
            if fallback_id:
                return AssuranceDecision(DecisionKind.FALLBACK,
                    "Predicted constraint violation; use the supplied prevalidated fallback.",
                    fallback_id, remaining_time_ms)
            return AssuranceDecision(DecisionKind.ESCALATE,
                "Predicted violation and no validated alternative or fallback was supplied.",
                remaining_time_ms=remaining_time_ms)

        feasible = [
            d for d in diagnostics
            if unresolved_metrics
            and d.available
            and unresolved_metrics.issubset(d.covers_metrics)
            and d.expected_latency_ms <= remaining_time_ms
        ]
        if feasible:
            selected = min(feasible, key=lambda d: d.expected_latency_ms)
            return AssuranceDecision(DecisionKind.ACQUIRE_INFORMATION,
                "Diagnostic covers all unresolved metrics and fits the remaining time budget.",
                selected.diagnostic_id, remaining_time_ms)

        if safe_alternative_id:
            return AssuranceDecision(DecisionKind.MODIFY,
                "Uncertainty cannot be resolved in time; use the supplied prevalidated alternative.",
                safe_alternative_id, remaining_time_ms)
        if fallback_id:
            return AssuranceDecision(DecisionKind.FALLBACK,
                "Uncertainty cannot be resolved in time; use the supplied prevalidated fallback.",
                fallback_id, remaining_time_ms)
        return AssuranceDecision(DecisionKind.ESCALATE,
            "Evidence is insufficient and no feasible diagnostic, alternative or fallback was supplied.",
            remaining_time_ms=remaining_time_ms)
