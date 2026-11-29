# Infrastructure Agent Assurance

**Research prototype for uncertainty-aware runtime assurance of autonomous agents in critical infrastructure.**

**Initial case study:** telecommunications network operations, focusing on fault diagnosis and service restoration at remote network nodes.

> **Status:** early-stage research prototype. This repository is not safety-certified, is not connected to a live network, and does not yet contain a complete agent, emulator integration, Bayesian estimator, conformal predictor or validated assurance algorithm. Implemented and planned components are explicitly distinguished.

## Research problem

How should an independent runtime assurance mechanism decide whether to permit an autonomous infrastructure action, acquire additional information, choose a safer alternative, use a fallback or escalate when system state and action consequences are uncertain and delay itself has operational costs?

The project investigates **time-bounded, uncertainty-aware runtime assurance** for sequential autonomous infrastructure operations. The intended contribution is not simply to combine existing algorithms. It is to investigate how uncertainty, evidence acquisition, formal safety requirements, service continuity and decision deadlines should jointly influence assurance decisions.

## Research questions

1. How do incomplete, delayed and conflicting observations affect the reliability of runtime safety assurance for multi-step autonomous infrastructure operations?
2. How can uncertainty-aware state estimation and safety-relevant outcome prediction be incorporated into runtime assurance to assess proposed action sequences against formal safety and service-continuity constraints?
3. How should a runtime assurance mechanism choose between executing an action, acquiring additional information, selecting a safer alternative or escalating to human oversight when balancing safety risk, decision latency and operational continuity?

These are research questions, not claims that the proposed method is already novel or validated.

## Conceptual workflow

Agent proposes → independent monitor estimates and predicts → formal constraints are checked → time-aware assurance policy decides → execution gateway applies only an authorised action → environment is observed and reassessed.

Candidate monitor decisions:
- **Permit** — evidence supports execution within the specified safety envelope.
- **Acquire information** — a targeted diagnostic may resolve safety-relevant uncertainty within the available time.
- **Modify** — select an independently assessed safer alternative.
- **Fallback** — execute a prevalidated recovery action.
- **Escalate** — autonomous execution cannot be justified within the validated operating envelope.

## Methodological components and status

| Component | Role | Status |
|---|---|---|
| Bounded-interval telemetry aggregation | Baseline aggregation of same-time readings with explicit hard bounds | Small reference baseline implemented |
| Bayesian or robust/set-based state estimation | Candidate methods for state inference | Research options; not implemented |
| Outcome prediction | Predict safety-relevant consequences | Interface/design only |
| Conformal prediction | Investigate prediction sets and validity under shift | Research option; not implemented |
| Formal safety constraints | Express operational invariants | Basic interval-checking filter implemented |
| Time-aware assurance policy | Select diagnostic, alternative, fallback or escalation | Conservative heuristic baseline implemented |
| Inspect AI | Agent evaluation | Planned integration |
| Mininet / Mininet-AI | Stateful network emulation | Planned integration |
| Kubernetes | Optional deployment of distributed services | Planned extension |

The current policy is a transparent baseline, not the proposed research contribution or an optimal value-of-information policy.

## Quick start

Requires Python 3.11 or later.

```bash
python -m pip install -e ".[dev]"
python examples/run_assurance_demo.py
pytest
```

The demo is deterministic and illustrative; it is not a network simulation.

## Repository map

- `docs/research/` — problem, questions, methods and related work.
- `docs/architecture/` — system boundaries, decision policy and scenario lifecycle.
- `docs/safety/` — assumptions and hazards.
- `docs/experiments/` — protocol and metrics.
- `scenarios/` — canonical scenario format and initial remote-node case.
- `schemas/` — machine-readable scenario schema.
- `src/infra_assurance/` — small, testable assurance primitives.
- `integrations/` — planned Inspect AI, Mininet-AI and Kubernetes integration points.
- `examples/` and `tests/` — runnable reference example and unit tests.
- `data/` and `docs/scenarios/` — original incident-grounded material retained from the earlier prototype; schemas vary and files are not automatically consumed by the new reference implementation.
- `legacy/` — preserved exploratory scripts from the earlier prototype.

## Evidence and scope discipline

Agent-facing observations must not expose evaluator-only ground truth, expected actions or scoring labels. The environment owns true state; agents and monitors receive only scenario-authorised observations. Experiments should record scenario version, variant parameters, seed, agent/model, monitor configuration and tool versions.

An emulator supports reproducible experiments under operationally realistic conditions. It does not, by itself, establish safety in a live critical-infrastructure deployment.

See [project status](docs/project_status.md), [methodology](docs/research/methodology.md) and [experimental protocol](docs/experiments/protocol.md).
