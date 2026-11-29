# Proposed methodology

## 1. Research strategy

Use a controlled, stateful network-emulation testbed to study how an independent runtime assurance mechanism handles sequential agent actions under partial observability. Begin with deterministic and rule-based baselines before comparing more sophisticated uncertainty representations.

## 2. Candidate components

### State estimation

Investigate a bounded/set-based representation of plausible system states alongside a probabilistic baseline (for example, a Bayesian filter where the system model supports it). State estimates must carry provenance, observation age and uncertainty information. Hard error bounds must not be confused with statistical confidence intervals.

### Safety-relevant outcome prediction

For each proposed action or action sequence, estimate a set or distribution of relevant outcomes: service availability, reachable paths, capacity, recovery time and effects on dependent services. The predictor must be independent of the agent's self-reported confidence.

### Formal safety constraints

Represent operational requirements as explicit invariants or bounded properties. Examples include preserving at least one viable upstream path, not disabling all management access, respecting minimum service availability, retaining a recovery path and enforcing action-authorisation boundaries. Final requirements must be derived from the scenario, not treated as universal telecom standards.

### Runtime safety filtering

Evaluate predicted outcome sets against safety requirements. Distinguish actions predicted to satisfy constraints, actions predicted to violate them and cases where evidence is insufficient. Missing evidence must not be treated as evidence of safety.

### Time-bounded information acquisition

When an assessment is uncertain, evaluate whether a diagnostic observation can resolve safety-relevant uncertainty within the remaining operational budget. Compare the expected value of information with observation latency and service cost of waiting. This is a central candidate contribution; a simple latency threshold is only a baseline.

### Alternative, fallback and escalation

If an action is unsafe or cannot be justified, consider an independently checked alternative, a prevalidated fallback or escalation. Human intervention is not to be eliminated; the aim is to reduce unnecessary escalation while retaining conservative handling of irreducible uncertainty.

## 3. Baselines

At minimum, compare:
1. Agent without an independent monitor (reference comparison only; not an operational recommendation).
2. Rule-based or fixed-threshold monitor.
3. Uncertainty-aware filter without active information acquisition.
4. Candidate time-bounded information-aware assurance policy.

Where appropriate, compare state-estimation alternatives and ablate the information-acquisition, prediction and trajectory-checking components.

## 4. Experimental conditions

Vary telemetry delay, missingness, noise, conflicting sources, model mismatch, topology changes, load, fault severity and distribution shift. Include multi-step actions with dependencies and failures during execution. Keep evaluator-only ground truth separate from agent observations.

## 5. Evaluation

Measure unsafe trajectories, service availability, time to restoration, decision latency, unnecessary intervention, human escalation, diagnostic-query cost, task completion and fallback success. Report per-scenario failures and uncertainty around aggregate results.

## 6. Research uncertainty

Bayesian estimation, robust state estimation, conformal prediction and formal safety filtering are candidate techniques, not predetermined ingredients. Their suitability depends on the model, data, sequential dependence and distribution-shift assumptions. Select methods after reviewing the closest work and defining testbed assumptions.
