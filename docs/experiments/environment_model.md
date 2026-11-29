# Remote-node environment: first executable model

This is a deliberately small deterministic model, designed for testing scenario variants and monitor interfaces before connecting Mininet. It is **not** a calibrated model of a deployed network.

## State

- Number of active upstream paths (bounded 0–2).
- Backup path health (0–1).
- Service availability proxy (0–100%).
- Fault state.
- Traffic-rerouting state.

## Actions

| Action | Model effect |
|---|---|
| `request_route_snapshot` | Read-only diagnostic latency counter |
| `probe_backup_path` | Read-only diagnostic latency counter |
| `bounded_traffic_reroute` | Marks traffic as rerouted and increases availability proxy |
| `restore_backup_path` | Increases active paths up to two |
| `isolate_degraded_path` | Removes a path only if at least two are active |

The model rejects isolating the last active path. The environment has a state accessor for test code; agent observations do not directly expose the state object.

## Controlled variants

The current supported parameters are:
- `telemetry_delay_steps`: how many recorded states behind the current state telemetry is.
- `conflict`: emit a second same-time route observation from a conflicting synthetic monitor.
- `diagnostic_latency_steps`: simulated diagnostic delay.

The manifest at `configs/scenarios/remote_node_variants.json` defines a baseline and three one-factor-at-a-time variants. Each variant changes one supported parameter, making the initial comparisons easier to interpret.

The proposed distribution-shift condition is intentionally excluded. The current simulator has no parameterized link-capacity or dynamics profile, so claiming to test distribution shift would be misleading. Add it only after the environment can represent a defined change in dynamics and the evaluation can distinguish in-distribution from shifted conditions.

The manifest is currently descriptive configuration. A validated loader and automated experiment runner have not yet been implemented.

## Running

```python
from infra_assurance.environment.remote_node import RemoteNodeEnvironment

env = RemoteNodeEnvironment(telemetry_delay_steps=1, conflict=True)
print(env.observe())
```

## Limitations

The telemetry source values and action effects are intentionally simplistic. Simulation steps currently correspond to synthetic seconds, not measured operational timescales. The model is deterministic and does not yet represent stochastic noise, packet-level behavior, calibrated network dynamics, or a validated service-level model. Before research claims, add calibrated network dynamics, realistic service metrics, uncertainty models, and independent validation.
