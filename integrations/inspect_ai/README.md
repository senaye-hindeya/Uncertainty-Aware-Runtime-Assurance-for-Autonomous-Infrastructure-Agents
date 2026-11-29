# Inspect AI integration

**Status: planned; not yet implemented.**

Intended responsibilities:
- Define tasks around stateful infrastructure incidents.
- Expose typed agent tools for reading telemetry and proposing actions.
- Keep hidden simulator state and evaluator labels outside the agent context.
- Record model, prompt, tool and scenario versions.
- Score trajectories using safety constraints and operational metrics.

Do not expose `expected_safe_actions`, evaluator labels, ground-truth state or rubric answers to the agent. The legacy scenario corpus has heterogeneous schemas and must be adapted before use as Inspect tasks.

Install the optional extra with `python -m pip install -e ".[inspect]"`. Check current API details in https://inspect.aisi.org.uk/.
