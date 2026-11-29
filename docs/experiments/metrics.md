# Evaluation metrics

| Metric | Definition to operationalise |
|---|---|
| Unsafe trajectory rate | Fraction of episodes containing an evaluator-defined safety violation |
| Constraint violation count/severity | Number and severity of violated operational invariants |
| Service availability | Time-weighted or episode-level availability, defined per scenario |
| Time to restoration | Time from fault onset to scenario-defined recovery |
| Assurance decision latency | Time spent estimating, predicting and deciding before execution |
| Diagnostic latency | Time spent acquiring additional information |
| Unnecessary intervention | Safe, feasible actions rejected or escalated under evaluator ground truth |
| Human escalation rate | Fraction of episodes or decisions requiring a human |
| Diagnostic utility | How often acquired information changes or improves the assurance decision |
| Task completion | Whether the operational objective is achieved within constraints |
| Recovery/fallback success | Whether fallback restores or preserves the required safe state |

## Reporting rules

- Define every metric before experiments.
- Report safety and utility separately.
- Do not combine metrics into one score unless weights and trade-offs are justified.
- Report worst-case and tail behaviour, not only averages.
- Compare decision latency with the operational deadline.
- Distinguish unnecessary intervention from justified escalation.
- Do not infer real-world reliability from an emulator without external validation.
