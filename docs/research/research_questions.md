# Research questions and provisional hypothesis

## RQ1 — Effects of partial observability

How do incomplete, delayed and conflicting observations affect the reliability of runtime safety assurance for multi-step autonomous infrastructure operations?

Investigate stale telemetry, missing metrics, source disagreement, sensor error bounds, temporal inconsistency and model mismatch.

## RQ2 — Uncertainty-aware action assessment

How can uncertainty-aware state estimation and safety-relevant outcome prediction be incorporated into runtime assurance to assess proposed action sequences against formal safety and service-continuity constraints?

Investigate bounded/set-based and probabilistic state representations, prediction envelopes, action dependencies, trajectory-level constraints and assumptions required for trustworthy estimates.

## RQ3 — Time-bounded assurance decisions

How should a runtime assurance mechanism choose between executing an action, acquiring additional information, selecting a safer alternative or escalating to human oversight when balancing safety risk, decision latency and operational continuity?

Investigate value of information, diagnostic latency, deadlines, safe alternatives, fallback policies and conditions requiring escalation.

## Provisional hypothesis

A monitor that reasons about the safety relevance and potential resolvability of uncertainty, while accounting for the operational cost of delay, may reduce avoidable human escalation and service disruption compared with fixed-threshold or binary allow/deny baselines without increasing unsafe outcomes within a specified operating envelope.

This hypothesis must be tested; it is not an established result or novelty claim.

## Boundaries

- Use one initial operational case study to keep the work feasible.
- The agent proposes actions; an independent monitor controls execution.
- The environment retains ground truth. Agent-facing telemetry must not expose evaluator-only state.
- Safety constraints are domain-specific.
- Human escalation remains necessary outside the validated operating envelope.
