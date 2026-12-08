# Tooling strategy and integration status

## Inspect AI — planned

Use Inspect AI for structured agent tasks, model/tool execution, evaluation logs and scorers. The repository does not yet contain an Inspect task or verified integration.

Official documentation: https://inspect.aisi.org.uk/

## Mininet / Mininet-AI — planned

Use network emulation for stateful topology, link behaviour, network telemetry and action execution. First inspect Mininet-AI's existing capabilities and reuse its interfaces where possible. This repository does not implement Mininet-AI.

Mininet: http://mininet.org/
Mininet-AI paper: https://doi.org/10.1109/NetSoft70012.2026.11603423

## Kubernetes — optional extension

Use Kubernetes to deploy distributed services or network functions that depend on the emulated network. Kubernetes is an orchestrator, not a substitute for network emulation. Start with Mininet/Mininet-AI; add Kubernetes only when the experimental question requires it.

Kubernetes: https://kubernetes.io/

## Integration principle

Keep the research mechanism independent of the chosen agent framework and network emulator. Define interfaces between agent, monitor, environment and execution gateway so the assurance logic does not depend on a single platform.
