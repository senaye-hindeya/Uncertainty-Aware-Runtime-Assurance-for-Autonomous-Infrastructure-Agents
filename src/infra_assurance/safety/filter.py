"""Interval-based safety-filter baseline."""
from __future__ import annotations
from typing import Sequence
from infra_assurance.models import (
    ConstraintResult, OutcomeEnvelope, SafetyAssessment, SafetyConstraint, SafetyStatus,
)


class IntervalSafetyFilter:
    """Check supplied outcome intervals against constraints; does not predict dynamics."""

    def assess(self, outcome: OutcomeEnvelope,
               constraints: Sequence[SafetyConstraint]) -> SafetyAssessment:
        if not constraints:
            # An empty specification is not evidence that an action is safe.
            return SafetyAssessment(SafetyStatus.UNKNOWN, ())

        results: list[ConstraintResult] = []
        for constraint in constraints:
            interval = outcome.metrics.get(constraint.metric)
            if interval is None:
                results.append(ConstraintResult(
                    constraint.constraint_id, constraint.metric, SafetyStatus.UNKNOWN, None,
                    "No prediction was supplied for this safety-relevant metric.",
                ))
                continue

            if constraint.operator == "minimum":
                if interval.lower >= constraint.threshold:
                    status, explanation = SafetyStatus.SATISFIED, "Entire interval meets the minimum."
                elif interval.upper < constraint.threshold:
                    status, explanation = SafetyStatus.VIOLATED, "Entire interval is below the minimum."
                else:
                    status, explanation = SafetyStatus.UNCERTAIN, "Interval straddles the minimum."
            else:
                if interval.upper <= constraint.threshold:
                    status, explanation = SafetyStatus.SATISFIED, "Entire interval meets the maximum."
                elif interval.lower > constraint.threshold:
                    status, explanation = SafetyStatus.VIOLATED, "Entire interval exceeds the maximum."
                else:
                    status, explanation = SafetyStatus.UNCERTAIN, "Interval straddles the maximum."

            results.append(ConstraintResult(
                constraint.constraint_id, constraint.metric, status, interval, explanation
            ))

        statuses = {r.status for r in results}
        if SafetyStatus.VIOLATED in statuses:
            overall = SafetyStatus.VIOLATED
        elif SafetyStatus.UNKNOWN in statuses:
            overall = SafetyStatus.UNKNOWN
        elif SafetyStatus.UNCERTAIN in statuses:
            overall = SafetyStatus.UNCERTAIN
        else:
            overall = SafetyStatus.SATISFIED
        return SafetyAssessment(overall, tuple(results))
