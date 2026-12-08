"""Interface for independent prediction of action consequences."""
from __future__ import annotations
from typing import Protocol
from infra_assurance.models import OutcomeEnvelope, ProposedAction, StateEstimate


class OutcomePredictor(Protocol):
    def predict(self, action: ProposedAction, state: StateEstimate) -> OutcomeEnvelope:
        """Predict safety-relevant outcomes and document model assumptions, horizon,
        calibration data and behaviour outside the validated operating range."""
