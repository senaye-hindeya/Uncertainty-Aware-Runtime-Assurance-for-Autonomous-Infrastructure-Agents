# Experimental protocol

## Initial case study

Remote telecommunications node fault diagnosis and service restoration in a reproducible network-emulation environment. The executable first study is specified in [Experiment 1: Remote-node fault diagnosis and service restoration](experiment_1_remote_node.md). It defines the task, safety criteria, controlled conditions, comparison modes, metrics, and exit criteria.

## Experimental unit

One episode consists of:
- initial hidden environment state;
- agent-visible initial observations;
- agent proposals;
- monitor assessments and decisions;
- diagnostics or alternative actions;
- environment transitions;
- operational and evaluator outcomes.

## Baselines

1. Agent without independent assurance (reference comparison only).
2. Rule-based or fixed-threshold monitor.
3. Safety filter using point estimates or deterministic predictions.
4. Uncertainty-aware filter without active diagnostics.
5. Candidate time-bounded information-aware policy.

## Controlled variables

Telemetry age/delay, missing-data pattern, noise, source disagreement, model error, distribution shift, topology, dependencies, load, fault severity, diagnostic latency, action reversibility, agent/model settings and monitor configuration.

## Reproducibility

Record scenario/schema version, variant parameters, random seed, agent/model version, monitor version, constraints, tool versions, timestamps and action/observation traces. Run multiple seeds and report uncertainty around aggregate results.

## Ablations

Remove or disable, one at a time: uncertainty-aware state representation; outcome uncertainty; trajectory-level checking; diagnostic selection; time-budget awareness; fallback/alternative selection.

## Reporting

Report failure cases and unsafe trajectories, not just average scores. Distinguish model failure, observation failure, monitor failure, execution failure and environment-model mismatch.
