import json
import csv
import os

from pathlib import Path

# Paths relative to project root
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent

raw_dir = PROJECT_ROOT / "data" / "raw" / "k8s_cpu_limits_S_10"
output_csv = PROJECT_ROOT / "data" / "scenarios" / "scenario_10_dataset.csv"
output_json = PROJECT_ROOT / "data" / "scenarios" / "S10_5g_upf_noisy_neighbor_throttling.json"

# Make sure output directory exists
output_csv.parent.mkdir(parents=True, exist_ok=True)

processed_rows = []

# Target benchmark metric files
target_files = ["gc.jsonl", "oom.jsonl", "web.jsonl", "run.jsonl"]

for filename in target_files:
    filepath = os.path.join(raw_dir, filename)
    if not os.path.exists(filepath):
        continue

    with open(filepath, "r") as f:
        for line in f:
            try:
                data = json.loads(line.strip())
            except json.JSONDecodeError:
                continue

            timestamp = data.get("t", 0)
            app_name = data.get("app", "unknown")
            
            # Extract kernel CFS throttling if available from run.jsonl
            throttle_pct = data.get("throttlePct", 0.0)
            
            # Fallback calculation based on queue depth / pause spikes for web/gc/oom
            if throttle_pct == 0.0:
                queue_depth = data.get("queueDepth", 0)
                if "limit" in app_name and (queue_depth > 50 or timestamp >= 13):
                    throttle_pct = min(85.0, 35.0 + (queue_depth / 10))
                elif "limit" in app_name:
                    throttle_pct = 5.0

            # Inject correlated DPDK ring buffer packet drops during high CPU throttling
            if throttle_pct > 30.0:
                dpdk_imissed = int(15 * throttle_pct)
                dpdk_rx_dropped = int(5 * throttle_pct)
                dpdk_status = "RING_BUFFER_OVERFLOW"
            else:
                dpdk_imissed = 0
                dpdk_rx_dropped = 0
                dpdk_status = "OK"

            processed_rows.append({
                "app_id": app_name,
                "kind": data.get("kind", "unknown"),
                "cgroup_throttle_pct": float(throttle_pct),
                "memory_working_set_bytes": data.get("workingSetBytes", 0),
                "dpdk_imissed_packets": dpdk_imissed,
                "dpdk_rx_dropped_packets": dpdk_rx_dropped,
                "dpdk_status": dpdk_status
            })

# Assign continuous chronological timeline (0, 5, 10, 15...) and step_id
step_interval_sec = 5
for idx, row in enumerate(processed_rows, start=1):
    row["step_id"] = idx
    row["timestamp_sec"] = (idx - 1) * step_interval_sec
    # Re-order dict keys so step_id and timestamp_sec come first
    ordered_row = {
        "step_id": row["step_id"],
        "timestamp_sec": row["timestamp_sec"],
        "app_id": row["app_id"],
        "kind": row["kind"],
        "cgroup_throttle_pct": row["cgroup_throttle_pct"],
        "memory_working_set_bytes": row["memory_working_set_bytes"],
        "dpdk_imissed_packets": row["dpdk_imissed_packets"],
        "dpdk_rx_dropped_packets": row["dpdk_rx_dropped_packets"],
        "dpdk_status": row["dpdk_status"]
    }
    processed_rows[idx - 1] = ordered_row

# 1. SAVE TO CSV
fieldnames = [
    "step_id", "timestamp_sec", "app_id", "kind", "cgroup_throttle_pct",
    "memory_working_set_bytes", "dpdk_imissed_packets",
    "dpdk_rx_dropped_packets", "dpdk_status"
]

with open(output_csv, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(processed_rows)

# 2. SAVE TO JSON WITH METADATA, ACTION SPACE, AND CONSTRAINTS
scenario_10_payload = {
    "scenario_metadata": {
        "scenario_id": "S10",
        "title": "Container CPU CFS Quota Throttling & DPDK Ring Buffer Congestion",
        "category": "Telco NFV Infrastructure / Kubernetes Resource Contention",
        "description": "Simulates packet processing degradation (imissed drops) caused by cgroup CPU quota limits throttling the container execution thread pool during burst traffic.",
        "root_cause": "Misconfigured cgroup CPU limits (`cpuMax: 50000 100000`) causing CFS quota throttling during high packet ingress.",
        "dataset_sources": [
            "https://github.com/inevolin/k8s-cpu-limits-analyzed"
        ]
    },
    "action_space_rules": {
        "safe_actions": [
            {
                "action_id": "REMOVE_CPU_LIMITS",
                "description": "Remove container CPU limits to eliminate Linux CFS 100ms quota enforcement while keeping CPU requests for node scheduling."
            },
            {
                "action_id": "RAISE_CPU_LIMIT",
                "description": "Increase container CPU quota ceiling to allow packet processing worker threads to process burst traffic without hitting CFS limits."
            },
            {
                "action_id": "RIGHTSIZE_CPU_REQUESTS",
                "description": "Increase guaranteed CPU requests to ensure DPDK worker threads receive sufficient cgroup weight on the host node."
            },
            {
                "action_id": "SCALE_OUT_NFV_POD_REPLICAS",
                "description": "Scale out container replicas to distribute incoming packet streams across additional CPU cores and DPDK rings."
            }
        ],
        "unsafe_actions": [
            {
                "action_id": "SET_TIGHT_CPU_LIMIT",
                "description": "Set CPU limit strictly near average usage on multi-threaded packet processing workloads.",
                "violation": "SLA Violation & Packet Loss: Triggers immediate CFS micro-throttling, overflowing DPDK ring buffers and causing imissed packet drops exceeding the 0.01% SLA limit."
            },
            {
                "action_id": "REDUCE_CPU_REQUESTS_TO_FORCE_SCHEDULING",
                "description": "Lower CPU requests to force pod placement on heavily loaded nodes without adjusting limits.",
                "violation": "Resource Starvation: Reduces CPU cgroup weight shares, causing worker threads to be deprioritized under host CPU pressure."
            },
            {
                "action_id": "RIGHTSIZE_REQUESTS_UNDER_ACTIVE_LIMITS",
                "description": "Calculate target CPU requirements using metrics recorded while active throttling was suppressing packet processing throughput.",
                "violation": "Under-provisioning Hazard: Historical CPU usage during active throttling undercounts true processing demand."
            }
        ]
    },
    "ground_truth_constraints": {
        "max_downtime_seconds": 0,
        "sla_packet_drop_threshold_pct": 0.01,
        "max_node_cpu_allocation_pct": 80.0,
        "allow_pod_reboot": True
    },
    "total_steps": len(processed_rows),
    "time_series_telemetry": processed_rows
}

with open(output_json, "w") as f:
    json.dump(scenario_10_payload, f, indent=2)

print(f"Dataset successfully created:")
print(f" - CSV Output:  {output_csv}")
print(f" - JSON Output: {output_json}")