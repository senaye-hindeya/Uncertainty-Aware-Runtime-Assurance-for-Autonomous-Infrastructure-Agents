import json

import pytest

from infra_assurance.environment.scenario_loader import (
    create_environment,
    load_scenario_manifest,
)


MANIFEST = "configs/scenarios/remote_node_variants.json"


def test_load_manifest_and_instantiate_baseline():
    manifest = load_scenario_manifest(MANIFEST)
    env = create_environment(manifest)
    assert env.telemetry_delay_steps == 0
    assert env.conflict is False
    assert env.diagnostic_latency_steps == 1
    assert env.step_duration_seconds == 1.0
    assert env.diagnostic_latency_seconds == 1.0
    assert env.step_duration_seconds == 1.0


@pytest.mark.parametrize(
    ("variant_id", "delay", "conflict", "latency"),
    [
        ("delayed_telemetry", 3, False, 1),
        ("conflicting_sources", 0, True, 1),
        ("diagnostic_slowdown", 0, False, 3),
    ],
)
def test_variant_instantiates_declared_parameters(variant_id, delay, conflict, latency):
    manifest = load_scenario_manifest(MANIFEST)
    env = create_environment(manifest, variant_id)
    assert env.telemetry_delay_steps == delay
    assert env.conflict is conflict
    assert env.diagnostic_latency_steps == latency


def test_unknown_variant_is_rejected():
    manifest = load_scenario_manifest(MANIFEST)
    with pytest.raises(KeyError, match="Unknown scenario variant"):
        create_environment(manifest, "not-a-variant")


def test_loader_rejects_variant_that_changes_multiple_factors(tmp_path):
    raw = json.loads(open(MANIFEST, encoding="utf-8").read())
    raw["variants"][0]["environment_parameters"]["conflict"] = True
    raw["variants"][0]["changed_factors"] = ["telemetry_delay_steps", "conflict"]
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="exactly one factor"):
        load_scenario_manifest(path)


def test_loader_rejects_misdeclared_changed_factors(tmp_path):
    raw = json.loads(open(MANIFEST, encoding="utf-8").read())
    raw["variants"][0]["changed_factors"] = ["conflict"]
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="declares changed_factors"):
        load_scenario_manifest(path)


def test_loader_rejects_unknown_environment_parameter(tmp_path):
    raw = json.loads(open(MANIFEST, encoding="utf-8").read())
    raw["baseline"]["unmodeled_parameter"] = 10
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="unknown"):
        load_scenario_manifest(path)
