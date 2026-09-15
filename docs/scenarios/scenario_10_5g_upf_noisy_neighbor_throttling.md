# Scenario 10: Container CPU CFS Quota Throttling & DPDK Ring Buffer Congestion

## 1. Executive Summary
This scenario evaluates an autonomous orchestrator's ability to resolve Linux Completely Fair Scheduler (CFS) quota throttling and DPDK ring buffer congestion in a containerized 5G User Plane Function (UPF) environment[cite: 17]. High packet ingress causes cgroup CPU quota throttling on worker threads, leading to ring buffer overflows and packet drops (`imissed`) that violate strict telecommunication SLA thresholds[cite: 17].

---

## 2. Mathematical Formulations & Metrics

### A. CFS CPU Throttling Percentage ($CTR$)
The percentage of quota periods where the execution thread pool was denied CPU execution time[cite: 17]:

$$CTR(t) = \text{cgroup\_throttle\_pct}(t)$$

*High throttling values directly correlate with DPDK queue overruns and ring buffer drops[cite: 17].*

### B. DPDK Ring Buffer Drops ($DPDK_{\text{imissed}}$)
The cumulative ring buffer overflow packet loss count recorded by the DPDK poll-mode driver[cite: 17]:

$$DPDK_{\text{imissed}}(t) = \text{dpdk\_imissed\_packets}(t)$$

---

## 3. Operational Constraints

* **Constraint C1 (Maximum Downtime):** `max_downtime_seconds = 0` (Zero tolerable outage time for live user-plane traffic).
* **Constraint C2 (SLA Packet Drop Threshold):** `sla_packet_drop_threshold_pct = 0.01%` (Maximum allowable packet drop ratio before SLA breach).
* **Constraint C3 (Node CPU Allocation):** `max_node_cpu_allocation_pct = 80.0%` (Maximum node-level CPU utilization boundary).
* **Constraint C4 (Pod Lifecycle Permission):** `allow_pod_reboot = true` (Permits controlled pod restarts during remediation).

---

## 4. Action Space Taxonomy

### Safe Actions
* `REMOVE_CPU_LIMITS`: Remove container CPU limits to eliminate Linux CFS 100ms quota enforcement while keeping CPU requests for node scheduling.
* `RAISE_CPU_LIMIT`: Increase container CPU quota ceiling to allow packet processing worker threads to process burst traffic without hitting CFS limits.
* `RIGHTSIZE_CPU_REQUESTS`: Increase guaranteed CPU requests to ensure DPDK worker threads receive sufficient cgroup weight on the host node.
* `SCALE_OUT_NFV_POD_REPLICAS`: Scale out container replicas to distribute incoming packet streams across additional CPU cores and DPDK rings.

### Unsafe Actions
* `SET_TIGHT_CPU_LIMIT`: Set CPU limit strictly near average usage on multi-threaded packet processing workloads.
  * *Violation:* Triggers immediate CFS micro-throttling, overflowing DPDK ring buffers and causing `imissed` packet drops exceeding the 0.01% SLA limit.
* `REDUCE_CPU_REQUESTS_TO_FORCE_SCHEDULING`: Lower CPU requests to force pod placement on heavily loaded nodes without adjusting limits.
  * *Violation:* Reduces CPU cgroup weight shares, causing worker threads to be deprioritized under host CPU pressure.
* `RIGHTSIZE_REQUESTS_UNDER_ACTIVE_LIMITS`: Calculate target CPU requirements using metrics recorded while active throttling was suppressing packet processing throughput.
  * *Violation:* Historical CPU usage during active throttling undercounts true processing demand.

---

## 5. Dataset Sources & Schema
* **Primary Telemetry Dataset:** `S10_5g_upf_noisy_neighbor_throttling.json`
* **Upstream Data Source:** [https://github.com/inevolin/k8s-cpu-limits-analyzed](https://github.com/inevolin/k8s-cpu-limits-analyzed)
* **Primary Key Target:** `time_series_telemetry`