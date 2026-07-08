# 📋 PromQL & LogQL Cheat Sheet (One-Page Reference)

A quick-reference guide for querying metrics in Prometheus and log parsing in Grafana Loki.

---

## 📈 Prometheus Query Language (PromQL)

### CPU Metrics:
* **`100 - (avg by (instance) (irate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)`** - Computes active CPU utilization percentage across hosts.
* **`node_load1`** - Returns the 1-minute system load average.

### Memory & Disk Metrics:
* **`node_memory_Active_bytes`** - Checks active RAM consumption in bytes.
* **`(node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes) / node_memory_MemTotal_bytes * 100`** - Computes RAM utilization percentage.
* **`node_filesystem_free_bytes{mountpoint="/"}`** - Free disk space of the root partition.
* **`(node_filesystem_size_bytes{mountpoint="/"} - node_filesystem_free_bytes{mountpoint="/"}) / node_filesystem_size_bytes{mountpoint="/"}`** - Disk utilization percentage.

### Network Metrics:
* **`rate(node_network_receive_bytes_total[5m])`** - Incoming network traffic rate over 5 minutes.
* **`rate(node_network_transmit_bytes_total[5m])`** - Outgoing network traffic rate.

---

## 🪵 Loki Query Language (LogQL)

LogQL queries are split into: Log stream selectors (filtering log categories) and filter expressions.

### Log Streams & Filtering:
* **`{job="varlogs"}`** - Fetches all logs tagged with job "varlogs".
* **`{container="nginx"} |= "error"`** - Fetches nginx logs containing the string "error".
* **`{container="api"} != "debug"`** - Fetches API logs that do *not* contain the word "debug".
* **`{job="syslog"} |~ "failed|exception"`** - Fetches syslogs matching regex (contains "failed" or "exception").

### Log Metrics Aggregations:
* **`count_over_time({job="nginx"}[5m])`** - Count of Nginx log lines over the last 5 minutes.
* **`rate({app="frontend"} |= "404" [10m])`** - Rate of 404 error log lines over 10 minutes.
