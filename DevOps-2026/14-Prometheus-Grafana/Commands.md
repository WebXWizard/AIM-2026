# 💻 Prometheus & Grafana Commands & Configurations

This document details Prometheus system directory structures under `/etc/prometheus/`, explains configuration profiles line-by-line, and covers PromQL query syntaxes.

---

## 1. Directory Structure: `/etc/prometheus/`

On Debian/Ubuntu systems, Prometheus stores configurations, scrapers, and alerting rules under `/etc/prometheus/`:

```text
/etc/prometheus/ (Prometheus Configuration Home)
├── prometheus.yml        -> Main configuration file (scrapes, interval parameters, alerts)
├── rules.yml             -> Rules database containing PromQL alert definitions
└── consoles/             -> Folder housing standard console template scripts
```

---

## 2. Configuration Files Explained: Main Prometheus Profile (`prometheus.yml`)

This YAML configuration defines global parameters, target scrape jobs, and rules endpoints.

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s
# Line Explanation: Sets the default frequency to scrape targets (15s) and evaluate alert rules (15s).

alerting:
  alertmanagers:
    - static_configs:
        - targets:
            - localhost:9093
# Line Explanation: Registers the Alertmanager service port (9093) where Prometheus forwards firing alert JSON payloads.

rule_files:
  - "rules.yml"
# Line Explanation: Imports alerting and record rules configuration details.

scrape_configs:
  - job_name: "prometheus"
    static_configs:
      - targets: ["localhost:9090"]
  # Line Explanation: Scrape job to monitor Prometheus itself.

  - job_name: "node-exporter"
    static_configs:
      - targets: ["localhost:9100"]
  # Line Explanation: Scrape job to collect host CPU, memory, and disk metrics from Node Exporter listening on port 9100.
```

---

## 3. PromQL (Prometheus Query Language) Reference

PromQL is a functional query language used to select and aggregate time series data.

---

### A. Basic Selectors & Filters

#### 1. Filter by Metric and Label
* **Query Syntax**: `<metric_name>{<label_name>="<value>"}`
* **Query Example**:
  ```promql
  node_cpu_seconds_total{mode="idle"}
  ```
* **Production Use Case**: Selecting the raw metric tracking idle CPU seconds.

#### 2. Range Vectors (Retrieve historical block lists)
* **Query Syntax**: `<metric_name>[<duration>]`
* **Query Example**:
  ```promql
  node_cpu_seconds_total{mode="idle"}[5m]
  ```
* **Production Use Case**: Retrieving a 5-minute historical list of idle CPU seconds values.

---

### B. Functions & Aggregations

#### 3. Calculating Rate of Increase (`rate()`)
* **Query Syntax**: `rate(<range_vector>)`
* **Query Example**:
  ```promql
  rate(node_cpu_seconds_total{mode="idle"}[5m])
  ```
* **Production Use Case**: Calculating the per-second rate of increase of CPU seconds over the last 5 minutes (ideal for counter metrics).

#### 4. Computing Percentage Resource Utilization
* **Query Example (CPU Usage)**:
  ```promql
  (1 - sum(rate(node_cpu_seconds_total{mode="idle"}[5m])) by (instance) / sum(rate(node_cpu_seconds_total[5m])) by (instance)) * 100
  ```
* **Production Use Case**: Dynamic panel rendering in Grafana, plotting host CPU utilization percentages.

#### 5. Measuring Memory Utilization
* **Query Example**:
  ```promql
  (node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes) / node_memory_MemTotal_bytes * 100
  ```
* **Production Use Case**: Tracking memory usage percentages on target servers.
```
