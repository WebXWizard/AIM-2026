# 📋 Prometheus & Grafana Revision Notes & Cheat Sheet

A concise quick-reference resource containing PromQL operators, metric types, configurations, and port mappings.

---

## 1. Quick Revision Notes

* **Metrics Scraping (Pull Model)**: Prometheus polls target nodes at set intervals by fetching HTTP `/metrics` data.
* **Exporters**: Translation layers (like Node Exporter or Blackbox Exporter) that translate local metrics into Prometheus-readable formats.
* **Metric Dimensions**: Use labels to tag metrics (e.g. `http_requests_total{status="500", method="POST"}`), allowing multi-dimensional queries.
* **TSDB storage**: Database optimized to store sequences of time series. Data is written in 2-hour blocks.
* **Alertmanager**: Decoupled alert controller that deduplicates, groups, and routes alerts to notification systems (Slack, PagerDuty).

---

## 2. Common Port Mappings Reference

| Service | Default Port | Description |
| :--- | :--- | :--- |
| **Prometheus Server** | `9090` | Core query UI and API scraper |
| **Grafana** | `3000` | Visualization dashboard web interface |
| **Alertmanager** | `9093` | Alert deduplication and routing engine |
| **Node Exporter** | `9100` | Host OS metrics agent (CPU, RAM, Disk) |
| **Pushgateway** | `9091` | Push endpoint for short-lived metrics |

---

## 3. PromQL Quick Cheatsheet

### Math Aggregations
* `sum(rate(node_cpu_seconds_total[5m]))` - Calculate total CPU seconds rate.
* `sum by (instance) (rate(http_requests_total[5m]))` - Group rate averages by host instance labels.
* `avg(node_load1)` - Get average 1-minute system load across the fleet.

### Metric Query Selectors
* `http_requests_total{status=~"5.."} ` - Select requests returning any 5xx status code (regex filter).
* `http_requests_total{status!="200"}` - Exclude successful 200 requests.
* `node_memory_Active_bytes[1h]` - Select 1 hour of historical data points (Range Vector).

---

## 4. Summary

Prometheus and Grafana are the industry standard observability stack. By pulling multi-dimensional time series metrics via HTTP endpoints and storing them in highly compressed TSDB structures, Prometheus provides real-time alerting capabilities, while Grafana supplies visualization interfaces.
```
