# Kubernetes integration

**Status: optional and planned; not yet implemented.**

Kubernetes may deploy services, containerised network functions or supporting telemetry components that depend on the emulated network. It should not be introduced merely to make the project appear more realistic.

Potential experiments include service dependencies, pod/node failure and recovery, resource pressure, safe rollout/restart/rollback actions, and the effect of network partitions or delayed control-plane observations.

Use Mininet/Mininet-AI for topology and link-level experimentation. Kubernetes provides orchestration and service deployment; it is not itself a network emulator.
