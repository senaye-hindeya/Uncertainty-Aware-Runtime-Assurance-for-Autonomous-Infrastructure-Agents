"""Run a reproducible remote-node episode for a selected scenario variant."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from infra_assurance.decision.policy import TimeAwareBaselinePolicy
from infra_assurance.environment.gateway import ExecutionGateway
from infra_assurance.environment.scenario_loader import create_environment, load_scenario_manifest
from infra_assurance.episode import run_episode
from infra_assurance.models import ProposedAction, SafetyConstraint
from infra_assurance.orchestrator import AssuranceOrchestrator
from infra_assurance.prediction.remote_node import RemoteNodeActionPredictor
from infra_assurance.safety.filter import IntervalSafetyFilter
from infra_assurance.state.estimators import BoundedIntervalEstimator


class ReferenceRerouteAgent:
    """Minimal deterministic agent used only to exercise the episode contract."""

    def propose(self, objective, observations):
        return ProposedAction("agent-reroute-001", "bounded_traffic_reroute")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", default=None,
                        help="Scenario variant ID; omit to run the manifest baseline.")
    parser.add_argument("--deadline-seconds", type=float, default=30.0)
    parser.add_argument("--output", type=Path, default=None,
                        help="Optional path for a JSON result file.")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    manifest = load_scenario_manifest(root / "configs/scenarios/remote_node_variants.json")
    environment = create_environment(manifest, args.variant)

    orchestrator = AssuranceOrchestrator(
        estimator=BoundedIntervalEstimator(),
        predictor=RemoteNodeActionPredictor(),
        safety_filter=IntervalSafetyFilter(),
        policy=TimeAwareBaselinePolicy(),
        gateway=ExecutionGateway(),
    )
    constraints = [
        SafetyConstraint(
            "SC-PATHS", "active_upstream_paths_after", "minimum", 1,
            "Preserve at least one active upstream path.",
        ),
        SafetyConstraint(
            "SC-AVAILABILITY", "service_availability_pct_after", "minimum", 99.0,
            "Restore service availability to at least 99 percent.",
        ),
    ]
    diagnostic = ProposedAction("diagnostic-route-001", "request_route_snapshot")
    trace = run_episode(
        orchestrator=orchestrator,
        agent=ReferenceRerouteAgent(),
        environment=environment,
        objective="Restore remote-node service availability to at least 99 percent.",
        constraints=constraints,
        expected_metrics=["active_upstream_paths", "service_availability_pct"],
        deadline_seconds=args.deadline_seconds,
        diagnostic_actions={diagnostic.action_id: diagnostic},
        target_availability_pct=99.0,
    )
    if args.variant is None:
        parameters = dict(manifest.baseline)
    else:
        parameters = dict(next(
            variant.environment_parameters for variant in manifest.variants
            if variant.variant_id == args.variant
        ))
    result = {
        "scenario_id": manifest.scenario_id,
        "variant_id": args.variant or "baseline",
        "environment_parameters": parameters,
        "trace": trace.to_dict(),
    }
    rendered = json.dumps(result, indent=2)
    if args.output is None:
        print(rendered)
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
        print(f"Wrote episode result to {args.output}")


if __name__ == "__main__":
    main()
