"""Run a deterministic illustration of the reference assurance primitives."""
from infra_assurance.decision.policy import TimeAwareBaselinePolicy
from infra_assurance.models import (
    DiagnosticOption, Interval, OutcomeEnvelope, SafetyConstraint,
)
from infra_assurance.safety.filter import IntervalSafetyFilter


def main() -> None:
    safety_filter = IntervalSafetyFilter()
    policy = TimeAwareBaselinePolicy()
    constraints = [
        SafetyConstraint("SC-01", "active_upstream_paths_after", "minimum", 1,
                         "Preserve at least one viable upstream path."),
        SafetyConstraint("SC-02", "service_availability_pct_after", "minimum", 99.0,
                         "Maintain the scenario-defined availability floor."),
    ]

    uncertain = OutcomeEnvelope({
        "active_upstream_paths_after": Interval(0, 1),
        "service_availability_pct_after": Interval(98.8, 99.3),
    }, predictor_id="illustrative-demo-only")
    assessment = safety_filter.assess(uncertain, constraints)
    decision = policy.decide(
        assessment,
        unresolved_metrics={"active_upstream_paths_after", "service_availability_pct_after"},
        diagnostics=[DiagnosticOption(
            "fresh_route_and_service_probe",
            frozenset({"active_upstream_paths_after", "service_availability_pct_after"}),
            1.8,
        )],
        remaining_time_seconds=5.0,
        fallback_id="preserve_current_configuration",
    )
    print("Initial assessment:", assessment.status.value)
    print("Initial decision:", decision.kind.value, "-", decision.reason)

    # Hypothetical result after diagnostics; no network simulator is involved.
    updated = OutcomeEnvelope({
        "active_upstream_paths_after": Interval(1, 1),
        "service_availability_pct_after": Interval(99.1, 99.3),
    }, predictor_id="illustrative-demo-after-diagnostic")
    updated_assessment = safety_filter.assess(updated, constraints)
    updated_decision = policy.decide(
        updated_assessment, unresolved_metrics=set(), diagnostics=[], remaining_time_seconds=2.5
    )
    print("Updated assessment:", updated_assessment.status.value)
    print("Updated decision:", updated_decision.kind.value)


if __name__ == "__main__":
    main()
