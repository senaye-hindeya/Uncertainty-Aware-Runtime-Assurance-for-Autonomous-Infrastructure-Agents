# Related-work map (initial reading notes)

This is a starting bibliography, not an exhaustive survey. The listed works overlap with parts of the problem. Their presence does not establish a gap; compare their assumptions, problem formulations and guarantees before making novelty claims.

## Partial observability and conformal safety

**Jahanshahi and Chen (2026), “Control Barrier–Value Functions under Partial Observability: Safety Guarantees via Conformal Prediction.”** This is close to the proposed combination of state estimation, conformal prediction and safety filtering. It is a reason not to claim that this combination alone is novel.

Paper: https://arxiv.org/abs/2608.13819

Compare:
- What is the controlled system and action model?
- What assumptions are made about observations and calibration data?
- What safety property is established, and over what horizon?
- Does it reason about diagnostics, action sequences and operational deadlines?
- How does it handle nonstationarity or adversarially unreliable telemetry?

## Agentic network operations and assurance

**Bilal et al. (2026 online / 2027 volume), “Large Language Models for Agentic NetOps and AIOps: Architectures, Evaluation, and Safety.”** Relevant to tool permissions, evidence quality, runtime gates, staged changes, rollback, latency and human intervention.

DOI: https://doi.org/10.1016/j.cosrev.2026.101075

Compare:
- Which assurance mechanisms are implemented versus proposed?
- How are action sequences and dependencies represented?
- Are information-gathering actions selected using an explicit decision-theoretic objective?
- How are safety, operational latency and service continuity jointly evaluated?

## Network emulation for agentic AI

**Mininet-AI: Emulating Network Agentic AI (2026).** Relevant as an existing network-emulation platform and a reason to build on existing infrastructure rather than claim to introduce agentic network emulation.

Paper DOI: https://doi.org/10.1109/NetSoft70012.2026.11603423

## Formal verification and control

Read selected work by Alessandro Abate and the Oxford Control and Verification group on probabilistic verification, data-efficient verification of parametric Markov chains, safe control and formal synthesis.

Group: https://oxcav.github.io/
Supervisor profile: https://www.cs.ox.ac.uk/people/alessandro.abate/

## Research gaps to test, not assume

1. Whether active sensing/value-of-information approaches model the cost of delaying corrective actions in infrastructure operations.
2. Whether existing assurance mechanisms assess complete multi-step operational trajectories and retain recovery options.
3. Whether uncertainty-aware monitors distinguish resolvable uncertainty from uncertainty that requires fallback or escalation.
4. Whether current agentic NetOps testbeds support controlled comparisons of these policies under partial observability and distribution shift.

A gap should only be claimed after comparing the closest papers and their assumptions.
