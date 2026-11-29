# Assurance decision policy

## Decision set

- `PERMIT`
- `ACQUIRE_INFORMATION`
- `MODIFY`
- `FALLBACK`
- `ESCALATE`

## Inputs

Proposed action/sequence; state estimate and provenance; predicted outcome envelope; constraint assessment; available diagnostics and expected latency; remaining time budget and operational deadline; independently validated alternatives and fallback actions.

## Baseline decision logic

The current reference implementation is deliberately conservative:
- Permit only when every supplied constraint is satisfied by the entire predicted interval.
- If a constraint is definitely violated, select a prevalidated alternative or fallback; otherwise escalate.
- If a constraint is uncertain or unknown, request a diagnostic only when it covers all unresolved metrics and fits within the remaining time budget.
- If diagnostics cannot resolve uncertainty in time, use a prevalidated alternative/fallback or escalate.

This is a transparent heuristic baseline. It does not calculate expected value of information, optimise a stochastic policy, prove safety or guarantee that a diagnostic will resolve uncertainty.

## Research questions for the policy

- How should the monitor estimate the value of a diagnostic observation?
- How should it account for service degradation while waiting?
- How should it reason about dependent actions and intermediate unsafe states?
- How should it handle diagnostic failure, non-response and contradictory results?
- How should deadlines influence fallback selection without relaxing hard safety requirements?
- Under what assumptions can the policy provide probabilistic or formal guarantees?
