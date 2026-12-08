# Assurance decision policy

## Decision set

- `PERMIT`
- `ACQUIRE_INFORMATION`
- `MODIFY`
- `FALLBACK`
- `ESCALATE`

## Inputs

Proposed action; state estimate and provenance; predicted outcome envelope; constraint assessment; available read-only diagnostics and expected latency; remaining simulation-time budget and deadline; candidate alternatives and fallback actions.

## Baseline decision logic

- Permit only when every supplied constraint is satisfied by the entire predicted interval.
- A permit is bound to one action ID, the simulation-time instant at which it was issued, and the environment state revision used for assessment. The gateway rejects unbound, stale or expired permits, including permits invalidated by a state change that occurs without advancing simulation time.
- If a constraint is definitely violated, select a candidate alternative or fallback. The episode runner sends that action through the complete estimator, predictor, filter and policy path before execution; the policy label alone does not authorise it.
- If a constraint is uncertain or unknown, request a diagnostic only when it covers all unresolved metrics and its expected latency fits the remaining simulation-time budget.
- Diagnostics are read-only requests. The episode runner dispatches them, advances the deterministic simulator until completion or the deadline, validates completion through the environment interface, adds the returned observations to the evidence set and reassesses.
- A diagnostic is not retried indefinitely. If uncertainty remains after the configured diagnostic options are exhausted, the policy selects an independently assessed alternative/fallback or escalates.
- A result that cannot be obtained before the deadline cannot support an action. A result completed at the deadline is recorded, but no further simulation-time budget remains for a consequential action.

## Time semantics

The policy uses seconds for all simulated durations and budgets. The remote-node simulator advances on a discrete grid: each step advances the configured `step_duration_seconds` (one second by default). Diagnostic latency is exposed as seconds and is computed explicitly from configured latency steps multiplied by step duration. Python wall-clock execution time is not used as simulation time.

Consequential actions in the current toy environment have instantaneous state transitions. This is an explicit simulator simplification, not a claim about real network action latency.

## Limitations

This is a transparent heuristic baseline. It does not calculate expected value of information, optimise a stochastic policy, prove safety or guarantee that a diagnostic will resolve uncertainty. The current execution gateway is a reference software boundary, not a hardened security boundary.
