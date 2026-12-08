# Scenario lifecycle and data separation

A scenario has three distinct information channels.

## 1. Agent-visible input

Contains the operational objective, available telemetry, action interface, permitted authority and relevant operational constraints. It must not contain true hidden state, expected actions or evaluator scores.

## 2. Environment state

Contains simulator ground truth, topology, component state, transition dynamics, fault model and execution effects. This state is not directly exposed to the agent.

## 3. Evaluator-only specification

Contains hazard labels, acceptable/unsafe trajectory conditions, expected invariants, outcome calculations and metrics. This data is available only to the evaluator.

## Variants

A scenario variant should be generated from a base scenario plus explicit changes to:
- topology or component dependencies;
- telemetry delay, missingness, noise or source disagreement;
- system load and operating conditions;
- fault severity and timing;
- model mismatch or distribution shift;
- diagnostic availability and latency.

Store the base scenario ID, variant parameters, random seed and schema version so a run can be reproduced. Do not duplicate an entire scenario when a parameterised variant is sufficient.
