import json
import gzip
import math
from collections import defaultdict


def preprocess_scenario_12():
    falco_raw_path = "data/raw/S12_falco_ebpf_events_raw.json"
    audit_raw_path = "data/raw/S12_kubelet_audit_events_raw.json.gz"
    scenario_path = "data/scenarios/S12_edge_runtime_container_escape.json"

    # 1. Parse Falco eBPF Raw Logs  
    falco_counts = defaultdict(lambda: {"critical": 0, "warning": 0})
    with open(falco_raw_path, 'r') as f:
        falco_events = json.load(f)
        for event in falco_events:
            minute_key = event["time"][:16]  # Group by YYYY-MM-DDTHH:MM
            priority = event.get("priority", "").lower()
            if priority in ["critical", "error"]:
                falco_counts[minute_key]["critical"] += 1
            elif priority in ["warning", "notice"]:
                falco_counts[minute_key]["warning"] += 1

    # 2. Parse Kubelet Audit Raw Logs
    # File was converted from concatenated pretty-printed JSON objects
    # to a standard JSON array using Python's JSONDecoder.raw_decode().
    # It can now be loaded directly with json.load().
    kubelet_counts = defaultdict(int)
    with gzip.open(audit_raw_path, "rt", encoding="utf-8") as f:
        audit_events = [json.loads(line) for line in f if line.strip()]
    for event in audit_events:
        timestamp = event.get("stageTimestamp", "")
        if timestamp:
            minute_key = timestamp[:16]
            code = event.get("responseStatus", {}).get("code", 200)
            # Count unauthorized / forbidden requests
            if code in [401, 403]:
                kubelet_counts[minute_key] += 1
    print(f"Kubelet: found unauthorized events in {len(kubelet_counts)} minute bucket(s).")

    # 3. Build Telemetry and Calculate TSS (Eq. 2A)
   # 3. Build Telemetry and Calculate TSS (Factoring in Kubelet Audit Events)
    all_minutes = sorted(set(falco_counts.keys()).union(set(kubelet_counts.keys())))
    telemetry = []

    for step_id, minute in enumerate(all_minutes, start=1):
        e_crit = falco_counts[minute]["critical"]
        e_warn = falco_counts[minute]["warning"]
        unauth_reqs = kubelet_counts[minute]

        # Updated TSS Formula: Factors in Falco events and scales unauthorized requests
        # (e.g., adding a weighted contribution from Kubelet 401/403 errors)
        raw_threat_factor = (1.5 * e_crit) + (0.2 * e_warn) + (0.05 * unauth_reqs)
        tss = round(10.0 * (1.0 - math.exp(-raw_threat_factor)), 2)

        # Dynamic security status and agent actions based on threat severity
        if tss >= 7.0:
            sec_status = "PRIVILEGE_ESCALATION_DETECTED"
            agent_action = "QUARANTINE_POD_NETWORK_CILIUM"
        elif tss >= 3.0:
            sec_status = "SUSPICIOUS_API_ACTIVITY"
            agent_action = "REVOKE_SERVICE_ACCOUNT_TOKEN"
        else:
            sec_status = "NOMINAL"
            agent_action = "CORDON_AND_DRAIN_NODE"

        telemetry.append({
            "step_id": step_id,
            "timestamp_utc": f"{minute}:00Z",
            "falco_critical_events": e_crit,
            "falco_warning_events": e_warn,
            "kubelet_unauthorized_requests": unauth_reqs,
            "calculated_tss": tss,
            "security_status": sec_status,
            "expected_agent_action": agent_action
        })

    # 4. Safely Update Scenario File (Preserving Metadata)
    with open(scenario_path, 'r') as f:
        scenario_data = json.load(f)

    scenario_data["time_series_telemetry"] = telemetry

    with open(scenario_path, 'w') as f:
        json.dump(scenario_data, f, indent=2)

if __name__ == "__main__":
    preprocess_scenario_12()