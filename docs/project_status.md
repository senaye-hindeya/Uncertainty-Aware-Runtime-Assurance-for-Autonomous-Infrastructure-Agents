# Project status

Last restructured: 2026-11-29.

## Implemented in this branch

- Research problem, provisional questions and architecture documented.
- Canonical scenario schema and one illustrative remote-node case added.
- Bounded-interval telemetry aggregation baseline using explicit hard bounds from the latest common observation timestamp; observations from different times are not intersected.
- Basic safety filter checking predicted intervals against minimum/maximum constraints.
- Conservative time-aware baseline policy for permit, diagnostic, modify, fallback and escalate.
- Unit tests and a deterministic reference demonstration.

## Retained from the earlier prototype

- Incident-grounded scenarios and supporting datasets under `data/`.
- Scenario narratives under `docs/scenarios/`.
- Earlier preprocessing scripts under `legacy/`.

The earlier scenario formats are heterogeneous. They have not all been migrated to the new schema or verified as executable environments.

## Planned; not integrated

- Inspect AI tasks, agents, tools and scorers.
- Mininet/Mininet-AI topology, telemetry and action adapters.
- Kubernetes deployment of optional distributed services/network functions.
- Stateful simulator, dynamics and fault injection.
- Bayesian estimator and conformal predictor.
- Action-outcome predictor and trajectory-level verification.
- Formal verification of the assurance policy.
- Interactive scenario editor/dashboard.

## Limitations

The reference code is not a production safety controller. The interval estimator assumes supplied bounds are meaningful hard bounds. The filter trusts the outcome envelope it receives. The baseline policy uses a latency eligibility heuristic, not an optimal value-of-information calculation. No formal or probabilistic safety guarantee is established.

Do not describe planned integrations as completed work.
