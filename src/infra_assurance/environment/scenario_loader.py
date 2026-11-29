"""Load and validate controlled remote-node scenario configurations.

The loader deliberately supports only the local RemoteNodeEnvironment class.
It does not import an arbitrary class named in a JSON manifest.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

from infra_assurance.environment.remote_node import RemoteNodeEnvironment


SUPPORTED_PARAMETERS = frozenset({
    "telemetry_delay_steps",
    "conflict",
    "diagnostic_latency_steps",
})
DEFAULT_PARAMETERS: dict[str, Any] = {
    "telemetry_delay_steps": 0,
    "conflict": False,
    "diagnostic_latency_steps": 1,
}


@dataclass(frozen=True)
class ScenarioVariant:
    variant_id: str
    hypothesis: str
    environment_parameters: Mapping[str, Any]
    changed_factors: tuple[str, ...]


@dataclass(frozen=True)
class ScenarioManifest:
    schema_version: str
    scenario_id: str
    purpose: str
    baseline: Mapping[str, Any]
    variants: tuple[ScenarioVariant, ...]


def load_scenario_manifest(path: str | Path) -> ScenarioManifest:
    """Read a JSON manifest and validate its supported structure and semantics."""
    manifest_path = Path(path)
    try:
        raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Scenario manifest not found: {manifest_path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in scenario manifest: {exc}") from exc

    if not isinstance(raw, dict):
        raise ValueError("Scenario manifest root must be a JSON object.")

    required = {"schema_version", "scenario_id", "environment", "purpose",
                "time_unit", "baseline", "variants"}
    missing = required - raw.keys()
    if missing:
        raise ValueError(f"Manifest is missing required fields: {sorted(missing)}")
    if raw["schema_version"] != "0.1":
        raise ValueError(f"Unsupported schema_version: {raw['schema_version']!r}")
    if raw["environment"] != (
        "infra_assurance.environment.remote_node.RemoteNodeEnvironment"
    ):
        raise ValueError("Manifest environment is not a supported environment.")
    if raw["time_unit"] != "simulation_steps":
        raise ValueError("Only 'simulation_steps' is currently supported.")

    baseline = _validate_parameters(raw["baseline"], "baseline")
    variants_raw = raw["variants"]
    if not isinstance(variants_raw, list):
        raise ValueError("'variants' must be a JSON array.")

    variants: list[ScenarioVariant] = []
    seen_ids: set[str] = set()
    for index, item in enumerate(variants_raw):
        if not isinstance(item, dict):
            raise ValueError(f"Variant at index {index} must be an object.")
        for key in ("variant_id", "hypothesis", "environment_parameters", "changed_factors"):
            if key not in item:
                raise ValueError(f"Variant at index {index} is missing {key!r}.")
        variant_id = item["variant_id"]
        if not isinstance(variant_id, str) or not variant_id.strip():
            raise ValueError(f"Variant at index {index} has an invalid variant_id.")
        if variant_id in seen_ids:
            raise ValueError(f"Duplicate variant_id: {variant_id}")
        seen_ids.add(variant_id)
        hypothesis = item["hypothesis"]
        if not isinstance(hypothesis, str) or not hypothesis.strip():
            raise ValueError(f"Variant {variant_id!r} needs a non-empty hypothesis.")

        parameters = _validate_parameters(
            item["environment_parameters"], f"variant {variant_id!r}"
        )
        actual_changes = tuple(sorted(
            key for key in SUPPORTED_PARAMETERS if parameters[key] != baseline[key]
        ))
        declared = item["changed_factors"]
        if not isinstance(declared, list) or not all(
            isinstance(value, str) for value in declared
        ):
            raise ValueError(f"Variant {variant_id!r} changed_factors must be strings.")
        if tuple(sorted(declared)) != actual_changes:
            raise ValueError(
                f"Variant {variant_id!r} declares changed_factors={sorted(declared)}, "
                f"but parameters differ from baseline in {list(actual_changes)}."
            )
        if len(actual_changes) != 1:
            raise ValueError(
                f"Variant {variant_id!r} must change exactly one factor; "
                f"found {list(actual_changes)}."
            )
        variants.append(ScenarioVariant(
            variant_id=variant_id,
            hypothesis=hypothesis,
            environment_parameters=parameters,
            changed_factors=actual_changes,
        ))

    return ScenarioManifest(
        schema_version=raw["schema_version"],
        scenario_id=_required_text(raw["scenario_id"], "scenario_id"),
        purpose=_required_text(raw["purpose"], "purpose"),
        baseline=baseline,
        variants=tuple(variants),
    )


def create_environment(
    manifest: ScenarioManifest, variant_id: str | None = None
) -> RemoteNodeEnvironment:
    """Instantiate the baseline environment or one named controlled variant."""
    parameters = manifest.baseline
    if variant_id is not None:
        matches = [variant for variant in manifest.variants
                   if variant.variant_id == variant_id]
        if not matches:
            raise KeyError(f"Unknown scenario variant: {variant_id}")
        parameters = matches[0].environment_parameters
    return RemoteNodeEnvironment(**dict(parameters))


def _required_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string.")
    return value


def _validate_parameters(value: Any, context: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{context} environment parameters must be an object.")
    unknown = value.keys() - SUPPORTED_PARAMETERS
    missing = SUPPORTED_PARAMETERS - value.keys()
    if unknown or missing:
        raise ValueError(
            f"{context} parameters: unknown={sorted(unknown)}, missing={sorted(missing)}"
        )
    delay = value["telemetry_delay_steps"]
    latency = value["diagnostic_latency_steps"]
    conflict = value["conflict"]
    if type(delay) is not int or delay < 0:
        raise ValueError(f"{context}: telemetry_delay_steps must be a non-negative integer.")
    if type(latency) is not int or latency < 0:
        raise ValueError(f"{context}: diagnostic_latency_steps must be a non-negative integer.")
    if type(conflict) is not bool:
        raise ValueError(f"{context}: conflict must be a boolean.")
    return {
        "telemetry_delay_steps": delay,
        "conflict": conflict,
        "diagnostic_latency_steps": latency,
    }
