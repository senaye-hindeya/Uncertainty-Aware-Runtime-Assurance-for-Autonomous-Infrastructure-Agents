"""Explicit, conservative action-outcome prediction for the toy remote-node model.

This is a transparent scenario model, not a learned predictor or calibrated network model.
"""
from __future__ import annotations

from infra_assurance.models import (
    EstimateStatus, Interval, OutcomeEnvelope, ProposedAction, StateEstimate,
)


class RemoteNodeActionPredictor:
    """Predict scenario-defined metric intervals for supported actions.

    Prediction is based exclusively on the supplied estimate. Missing, stale,
    conflicting or unbounded inputs are not silently replaced with simulator state.
    """

    predictor_id = "remote-node-delta-model-v0.1"

    def predict(self, action: ProposedAction, estimate: StateEstimate) -> OutcomeEnvelope:
        required = {
            "active_upstream_paths",
            "service_availability_pct",
        }
        inputs = {
            metric: estimate.metrics.get(metric)
            for metric in required
        }
        # A conflict hull is useful evidence for diagnosis, but it is not a
        # reconciled estimate. Never allow it to support a permit decision.
        if any(
            item is None
            or item.interval is None
            or item.status != EstimateStatus.AVAILABLE
            for item in inputs.values()
        ):
            return OutcomeEnvelope({}, predictor_id=self.predictor_id)

        paths = inputs["active_upstream_paths"].interval
        availability = inputs["service_availability_pct"].interval

        if action.name == "bounded_traffic_reroute":
            predicted_paths = paths
            predicted_availability = _shift_clamped(availability, 0.8, 100.0)
        elif action.name == "isolate_degraded_path":
            predicted_paths = _shift_clamped(paths, -1.0, 2.0)
            predicted_availability = _shift_clamped(availability, -0.4, 100.0)
        elif action.name == "restore_backup_path":
            predicted_paths = _shift_clamped(paths, 1.0, 2.0)
            predicted_availability = availability
        elif action.name in {"request_route_snapshot", "probe_backup_path"}:
            # Diagnostics are observational; this model predicts no state change.
            predicted_paths = paths
            predicted_availability = availability
        else:
            return OutcomeEnvelope({}, predictor_id=self.predictor_id)

        return OutcomeEnvelope(
            # These are post-action quantities. Keep them distinct from the
            # current-state metrics consumed by the estimator.
            metrics={
                "active_upstream_paths_after": predicted_paths,
                "service_availability_pct_after": predicted_availability,
            },
            predictor_id=self.predictor_id,
        )


def _shift_clamped(interval: Interval, delta: float, maximum: float) -> Interval:
    """Apply a scenario delta with bounds clamped to [0, maximum]."""
    return Interval(
        max(0.0, min(maximum, interval.lower + delta)),
        max(0.0, min(maximum, interval.upper + delta)),
    )
