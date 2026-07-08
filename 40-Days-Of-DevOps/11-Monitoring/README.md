# 📊 Phase 11: Monitoring & Observability (Day 40)

This phase covers Prometheus metrics collection architectures, Grafana dashboarding, Loki log aggregation, and Alertmanager alert-routing rules.

---

## 🏗️ Observability Pillars & Architecture

Observability is divided into three core pillars:
1. **Metrics**: Numeric values measured over intervals (e.g. CPU load, HTTP request counts).
2. **Logs**: Immutable timestamped records of discrete events (e.g. stack traces, access logs).
3. **Traces**: End-to-end paths of requests transiting across microservices.

### Prometheus Metrics Collection Architecture
Prometheus is a **pull-based** monitoring engine. It scrapes numeric metrics endpoints exposed by applications or exporter agents periodically.

```mermaid
graph TD
    subgraph TargetNodes ["Managed Infrastructure Nodes"]
        App["App Service (Exposes /metrics)"]
        Exporter["Node Exporter (OS Metrics Host)"]
    end

    subgraph PrometheusServer ["Prometheus Server"]
        ScrapeEngine["Scrape Engine (Pull Job)"]
        TSDB["Time Series Database (TSDB)"]
        ScrapeEngine -->|Pull Metrics| App
        ScrapeEngine -->|Pull Metrics| Exporter
        ScrapeEngine --> TSDB
    end

    subgraph AlertingVis ["Alerting & Visualization"]
        Grafana["Grafana (Dashboards)"]
        Alertmanager["Alertmanager (Slack/Email Router)"]
        TSDB -->|Query| Grafana
        TSDB -->|Rules Evaluation| Alertmanager
    end

    style PrometheusServer fill:#ff7f0e,stroke:#333,stroke-width:2px,color:#fff
    style TargetNodes fill:#1f77b4,stroke:#333,stroke-width:2px,color:#fff
    style AlertingVis fill:#2ca02c,stroke:#333,stroke-width:2px,color:#fff
```

---

## 💾 Prometheus Exporters

Applications do not always support Prometheus formatting naturally. **Exporters** act as translators, querying services and formatting metrics to `/metrics` pages.

* **Node Exporter**: Collects system hardware and OS metrics (CPU, RAM, Disk, Network).
* **Blackbox Exporter**: Checks endpoints availability (HTTP/HTTPS probe, ping latency).
* **cAdvisor**: Collects resource utilization and performance metrics of running containers.

---

## 🪵 Loki Log Aggregation

Grafana Loki is a horizontally scalable, highly available, multi-tenant log aggregation system inspired by Prometheus.

```text
       ┌────────── [ Log Agent (Promtail / Fluentd) ] ──────────┐
       │                                                        │
(Scrapes log files)                                      (Pushes Logs)
       │                                                        │
       ▼                                                        ▼
┌──────────────┐                                         ┌──────────────┐
│  Loki DB     │ <───────────── [ Grafana UI ] ────────> │  Prometheus  │
│  (Log Logs)  │           (Correlate Logs + Metrics)    │  (Metrics)   │
└──────────────┘                                         └──────────────┘
```

---

## 🐞 Monitoring Troubleshooting Runbook

### 1. Prometheus Scraping Target is Down
**Symptom**: Target displays `state: DOWN` in Prometheus console.
```bash
# 1. Check if the target's metrics page is reachable from the Prometheus server:
curl http://<target-ip>:9100/metrics

# Common Causes:
# - Target service / exporter is stopped.
# - Firewall or Security Group blocks incoming port 9100 on the target node.
```

### 2. High Memory Utilization on Prometheus Server
**Symptom**: Prometheus crashes with out-of-memory errors.
```text
Reason: Often caused by high metric cardinality (e.g. labeling metrics with dynamic variables like User IPs).
Fix:
1. Review metrics using: Prometheus TSDB status page.
2. Update prometheus.yml to drop high cardinality labels during ingestion using relabel_configs.
```
