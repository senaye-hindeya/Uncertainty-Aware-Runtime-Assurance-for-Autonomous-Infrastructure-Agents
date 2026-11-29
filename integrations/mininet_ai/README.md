# Mininet / Mininet-AI integration

**Status: planned; not yet implemented.**

Intended responsibilities:
- Represent a core/aggregation/remote-access topology.
- Model link bandwidth, delay, packet loss and failures.
- Collect observations from the emulated network.
- Execute only actions authorised by the independent monitor.
- Record state transitions and operational impact.

Start by reproducing one remote-node fault/restoration scenario in Mininet or Mininet-AI. Reuse upstream capabilities rather than creating a parallel emulator.

Mininet documentation: http://mininet.org/
Mininet-AI paper: https://doi.org/10.1109/NetSoft70012.2026.11603423

An emulated topology is a controlled experimental environment, not a live network or a validated digital twin.
