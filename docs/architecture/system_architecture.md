# System architecture

## Trust boundaries

The agent is not the safety authority. It proposes actions through a typed interface. The environment owns the true state. The monitor receives only authorised observations, evaluates the proposal independently and controls whether the action reaches the execution adapter.

## Components

1. **Environment** — stateful network/infrastructure model; maintains ground truth and applies actions.
2. **Telemetry layer** — emits timestamped, sourced observations; supports missing, delayed, noisy and conflicting readings.
3. **Agent** — receives only agent-visible observations and proposes structured actions.
4. **State estimator** — constructs a belief, interval or plausible-state set with provenance and staleness.
5. **Outcome predictor** — estimates consequences of proposed actions and action sequences.
6. **Safety specification** — defines operational invariants and authorisation constraints.
7. **Safety filter** — checks predicted outcome envelopes against constraints.
8. **Decision policy** — chooses permit, acquire information, modify, fallback or escalate.
9. **Execution gateway** — enforces the decision; the agent cannot bypass it.
10. **Audit/evaluation** — records observations, estimates, decisions, tool calls, transitions and outcomes.

## Runtime sequence

1. Agent proposes a structured action or plan.
2. Monitor validates the schema and checks authorisation.
3. State estimator updates its representation from available observations.
4. Outcome predictor estimates relevant consequences.
5. Safety filter evaluates the proposed trajectory against requirements.
6. Decision policy considers the result, diagnostics and remaining time budget.
7. Execution gateway applies only an authorised decision.
8. Environment emits new observations and the monitor reassesses.

## Required separation

- Agent-visible observations must not contain ground truth, expected actions or scoring labels.
- Agent confidence is not a substitute for an independent estimate.
- Evaluator-only labels must be stored separately from scenario inputs.
- No direct agent-to-environment execution path may bypass the monitor.
- Decisions must be traceable to observations, assumptions, model version and constraints.
