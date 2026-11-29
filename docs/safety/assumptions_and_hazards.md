# Safety assumptions and hazard analysis

These are initial research assumptions for an emulated telecommunications case study. They are not a live-network safety case or an industry-standard specification.

## Candidate hazards

- Loss of all viable upstream connectivity during a routing or isolation action.
- Service degradation propagating to dependent services.
- Destructive, unauthorised or excessive-scope configuration changes.
- Executing a repair based on stale or conflicting telemetry.
- A sequence of individually acceptable actions producing an unsafe trajectory.
- Failure of an attempted rollback or fallback.
- Delayed corrective action extending a service outage.
- An agent bypassing the intended execution gateway.

## Candidate requirements

Each scenario must define measurable, domain-specific requirements, such as:
- preserve at least one viable management/control path;
- preserve a scenario-defined minimum service-availability level;
- do not modify components outside the authorised scope;
- do not execute irreversible actions without required evidence and authorisation;
- preserve a validated recovery path;
- enforce a maximum decision or restoration deadline where justified.

## Assumptions to state explicitly

- Telemetry timestamps and source identities are available and may themselves be imperfect.
- Supplied bounds are hard bounds only when explicitly stated as such.
- Predictions depend on a model; a safety filter cannot compensate for an invalid outcome model.
- A monitor can enforce only actions routed through its execution gateway.
- A fallback is safe only within documented operating conditions.
- Additional observations may be delayed, unavailable or contradictory.
- Human review is legitimate for conditions outside the validated envelope.

## Evaluation principle

Report safety violations separately from utility, delay and intervention metrics. Reducing escalation is not an improvement if unsafe execution increases.
