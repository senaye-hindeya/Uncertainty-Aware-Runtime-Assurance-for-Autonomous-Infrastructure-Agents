# Remote-node environment: executable baseline model

This is a deliberately small deterministic model for testing scenario variants and monitor interfaces before connecting Mininet. It is **not** a calibrated model of a deployed network.

## State

- Number of active upstream paths (bounded 0–2).
- Backup path health (0–1).
- Service availability proxy (0–100%).
- Fault state.
- Traffic-rerouting state.

## Actions

| Action | Model effect |
|---|---|
| `request_route_snapshot` | Read-only diagnostic request; result is delayed according to configured latency |
| `probe_backup_path` | Read-only diagnostic request; result is delayed according to configured latency |
| `bounded_traffic_reroute` | Marks traffic as rerouted and increases availability proxy |
| `restore_backup_path` | Increases active paths up to two |
| `isolate_degraded_path` | Removes a path only if at least two are active |

The model rejects isolating the last active path. Agent observations do not expose the internal state object.

## Time model

The simulation clock is measured in seconds. The simulator is discrete: each call to `advance()` increments one step, and each step advances `step_duration_seconds` (default 1.0 second). Telemetry timestamps are derived from this same clock. Diagnostic latency is calculated as `diagnostic_latency_steps * step_duration_seconds` and exposed as seconds. The policy's deadline and remaining-time budget use seconds too. Wall-clock execution time is separate.

The simulator's action effects are instantaneous. Action execution latency is not currently modeled; this is a simplifying assumption and should be kept explicit in any experiment report.

## Controlled variants

- `telemetry_delay_steps`: how many recorded states behind the current state ordinary telemetry is.
- `conflict`: emit a second same-time route observation from a conflicting synthetic monitor.
- `diagnostic_latency_steps`: diagnostic delay in simulator steps.
- `step_duration_seconds`: seconds advanced by each simulation step.

The manifest at `configs/scenarios/remote_node_variants.json` defines the baseline and three one-factor-at-a-time variants. Each variant changes one supported factor.

## Episode execution

`infra_assurance.episode.run_episode` connects the agent proposal interface to the atomic assurance orchestrator. It loops over observations, state estimation, outcome prediction, constraint assessment, policy decisions, diagnostic dispatch and reassessment, gateway-authorised execution, and termination. It records the assurance run and agent-visible observations at each iteration. Evaluator-only final simulator state is stored separately in the episode trace.

Diagnostics are only exposed to the agent as returned telemetry observations. The runner does not pass simulator ground truth to the agent.

## Limitations

The nominal simulator emits exact synthetic point observations; the conflict variant emits a deliberately inconsistent second route reading. The telemetry source values and action effects are intentionally simplistic. The model is deterministic and does not yet represent stochastic noise, packet-level behavior, calibrated network dynamics, or a validated service-level model. The episode runner is a research harness, not a live-network controller or safety-certified system.
