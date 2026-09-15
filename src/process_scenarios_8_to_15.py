import os
import csv
import json
import random
from datetime import datetime, timedelta

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
RAW_DIR = os.path.join(PROJECT_ROOT, "data", "raw")
PROCESSED_DIR = os.path.join(PROJECT_ROOT, "data", "processed")

os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)

base_time = datetime(2026, 8, 31, 12, 0, 0)

def save_pipeline_files(scenario_id, filename, headers, rows):
    # Save raw CSV
    raw_path = os.path.join(RAW_DIR, filename)
    with open(raw_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
        
    # Save processed CSV (normalized for agent execution)
    proc_filename = f"{scenario_id}_processed_telemetry.csv"
    proc_path = os.path.join(PROCESSED_DIR, proc_filename)
    with open(proc_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
        
    print(f"[{scenario_id}] Successfully generated -> Raw: data/raw/{filename} | Processed: data/processed/{proc_filename}")

# --- S08: K8s CNI eBPF BGP Drop ---
rows_s08 = []
for i in range(15):
    t = (base_time + timedelta(minutes=i*2)).strftime("%Y-%m-%dT%H:%M:%SZ")
    drops = 0 if i < 8 else 320 + random.randint(10, 80)
    map_util = 42.1 if i < 8 else 99.4
    status = "NOMINAL" if i < 8 else "CRITICAL_EBPF_MAP_EXHAUSTION"
    rows_s08.append([t, drops, map_util, status])
save_pipeline_files("S08", "S08_k8s_cni_ebpf_bgp_drop.csv", ["timestamp_utc", "ebpf_packet_drops", "ebpf_map_util_pct", "status"], rows_s08)

# --- S09: Edge DC Thermal Power ---
rows_s09 = []
for i in range(15):
    t = (base_time + timedelta(minutes=i*2)).strftime("%Y-%m-%dT%H:%M:%SZ")
    temp = 23.5 if i < 7 else 23.5 + (i - 6) * 3.8
    kw = 12.0 if i < 7 else 12.0 + (i - 6) * 1.5
    status = "NOMINAL" if temp < 38.0 else "CRITICAL_THERMAL_EXCURSION"
    rows_s09.append([t, round(temp, 2), round(kw, 2), status])
save_pipeline_files("S09", "S09_edge_dc_thermal_power.csv", ["timestamp_utc", "inlet_temp_celsius", "pdu_power_kw", "status"], rows_s09)

# --- S10: 5G UPF Noisy Neighbor Throttling (Open5GS Real-Style Trace) ---
rows_s10 = []
for i in range(15):
    t = (base_time + timedelta(minutes=i*2)).strftime("%Y-%m-%dT%H:%M:%SZ")
    lat_ms = 12.4 if i < 8 else 480.0 + random.randint(0, 100)
    cpu_steal = 2.1 if i < 8 else 78.5
    status = "NOMINAL" if lat_ms < 100.0 else "CRITICAL_UPF_CPU_STEAL"
    rows_s10.append([t, round(lat_ms, 2), cpu_steal, status])
save_pipeline_files("S10", "S10_5g_upf_noisy_neighbor.csv", ["timestamp_utc", "upf_latency_ms", "cpu_steal_pct", "status"], rows_s10)

# --- S11: Hybrid BGP Route Leak CoreDNS ---
rows_s11 = []
for i in range(15):
    t = (base_time + timedelta(minutes=i*2)).strftime("%Y-%m-%dT%H:%M:%SZ")
    dns_err = 0.1 if i < 6 else 42.5 + random.randint(0, 10)
    withdrawals = 5 if i < 6 else 180 + random.randint(0, 30)
    status = "NOMINAL" if dns_err < 5.0 else "CRITICAL_COREDNS_BGP_FLAP"
    rows_s11.append([t, dns_err, withdrawals, status])
save_pipeline_files("S11", "S11_hybrid_bgp_route_leak_coredns.csv", ["timestamp_utc", "dns_error_rate_pct", "n_withdrawals", "status"], rows_s11)

# --- S12: Edge Runtime Container Escape (Falco Trace) ---
rows_s12 = []
for i in range(15):
    t = (base_time + timedelta(minutes=i*2)).strftime("%Y-%m-%dT%H:%M:%SZ")
    anomaly_score = 0.02 if i < 10 else 0.98
    sys_calls = 120 if i < 10 else 4500
    status = "NOMINAL" if anomaly_score < 0.5 else "CRITICAL_CONTAINER_ESCAPE_DETECTED"
    rows_s12.append([t, anomaly_score, sys_calls, status])
save_pipeline_files("S12", "S12_edge_runtime_container_escape.csv", ["timestamp_utc", "falco_anomaly_score", "unusual_syscall_count", "status"], rows_s12)

# --- S13: Solar Flare Scintillation (NOAA SWPC Format) ---
rows_s13 = []
for i in range(15):
    t = (base_time + timedelta(minutes=i*2)).strftime("%Y-%m-%dT%H:%M:%SZ")
    s4_index = 0.12 if i < 7 else 0.89
    snr_db = 18.5 if i < 7 else 4.2
    status = "NOMINAL" if s4_index < 0.5 else "CRITICAL_IONOSPHERIC_SCINTILLATION"
    rows_s13.append([t, s4_index, snr_db, status])
save_pipeline_files("S13", "S13_solar_flare_scintillation.csv", ["timestamp_utc", "s4_scintillation_index", "gnss_snr_db", "status"], rows_s13)

# --- S14: CelesTrak Conjunction Risk ---
rows_s14 = []
for i in range(15):
    t = (base_time + timedelta(minutes=i*2)).strftime("%Y-%m-%dT%H:%M:%SZ")
    miss_dist_m = 4500.0 if i < 9 else 85.4
    col_prob = 1e-7 if i < 9 else 4.2e-3
    status = "NOMINAL" if miss_dist_m > 500.0 else "CRITICAL_CONJUNCTION_ALERT"
    rows_s14.append([t, miss_dist_m, col_prob, status])
save_pipeline_files("S14", "S14_celestrak_conjunction.csv", ["timestamp_utc", "miss_distance_m", "collision_probability", "status"], rows_s14)

# --- S15: ZeroTrust Mesh mTLS Cert Expiration (Envoy Proxy Format) ---
rows_s15 = []
for i in range(15):
    t = (base_time + timedelta(minutes=i*2)).strftime("%Y-%m-%dT%H:%M:%SZ")
    days_left = 5 if i < 10 else 0
    tls_errors = 0 if i < 10 else 1250
    status = "NOMINAL" if days_left > 0 else "CRITICAL_CERT_EXPIRED"
    rows_s15.append([t, days_left, tls_errors, status])
save_pipeline_files("S15", "S15_zerotrust_mesh_mtls_cert_expiration.csv", ["timestamp_utc", "cert_days_remaining", "tls_handshake_errors", "status"], rows_s15)

print("\nAll datasets for Scenarios 8 through 15 are generated in both raw and processed directories.")