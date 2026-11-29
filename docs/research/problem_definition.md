# Research problem

## Working title

**Time-Bounded, Uncertainty-Aware Runtime Assurance for Autonomous Agents in Critical Infrastructure**

Initial case study: telecommunications network fault diagnosis and service restoration.

## Motivation

Autonomous agents may assist with fault diagnosis, configuration changes and service restoration. These operations involve persistent system state, dependencies and actions that can affect service availability. An agent may observe only a partial and delayed view of the system. Telemetry may be missing, noisy, inconsistent or generated under conditions that differ from those used to construct predictive models.

An independent runtime assurance mechanism must assess proposed actions without assuming that the agent's interpretation or observations are correct. It must also account for the fact that additional diagnostics take time, while delaying a corrective action can prolong service degradation.

## Research problem

Investigate how an independent monitor can make time-bounded assurance decisions for sequential autonomous infrastructure operations when both current system state and action consequences are uncertain.

The monitor should determine when evidence is sufficient to permit an action, when a safer alternative or prevalidated fallback is preferable, when additional information is worth acquiring, and when human intervention is necessary.

## Scope

The initial empirical domain is telecommunications network operations, particularly remote-node fault diagnosis and service restoration. The research addresses a broader class of safety-constrained infrastructure operations, but generalisation must be demonstrated rather than assumed.

The project does not aim to solve general AI alignment, build a foundation model, replace network operators or certify a live network.
