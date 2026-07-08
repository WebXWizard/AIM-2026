# ❓ Chapter 14 Interview Questions: Prometheus & Grafana

This document compiles interview preparation assets, including mock interview QA, multiple-choice questions, theoretical questions, hands-on terminal tasks, and scenario-based troubleshooting questions.

---

## 1. Professional Interview Questions & Answers

### A. Basic Level

#### Q1. Explain the difference between Pull and Push collection models in monitoring.
**Answer**:
* **Pull Model (Prometheus)**: The monitoring server initiates connections, scraping HTTP metric endpoints (`/metrics`) on target nodes at set intervals. This prevents network congestion on the server and allows central scrapers to control collection rates.
* **Push Model (Nagios, InfluxDB)**: Target nodes push metrics packets out to a central collector. This is useful for short-lived cron jobs (using the Prometheus Pushgateway) but risks overloading central collectors under high-traffic spikes.

#### Q2. What is a Time Series Database (TSDB)?
**Answer**: A TSDB is a database optimized for storing sequences of values associated with a timestamp (time series). Unlike relational databases, it optimizes write speeds for rapid, continuous streams of metrics data, using run-length encoding (RLE) to compress and clean data blocks efficiently.

---

### B. Intermediate Level

#### Q3. What is the difference between a Counter and a Gauge metric type?
**Answer**:
* **Counter**: A cumulative metric that only increases or resets to zero upon restart (e.g. `http_requests_total`). We use functions like `rate()` or `increase()` to analyze its rate of change over time.
* **Gauge**: A metric representing a single numerical value that can go up and down arbitrarily (e.g. `node_memory_usage_bytes`, temperature, active thread counts).

#### Q4. Explain the difference between the `rate()` and `irate()` functions in PromQL.
**Answer**:
* **`rate()`**: Calculates the average per-second rate of increase of a counter over a specified range vector window (e.g. `[5m]`). It smooths out spikes and is preferred for alerting rules.
* **`irate()`**: Calculates the instant rate of increase of a counter using only the last two data points in the range window. It captures rapid, sudden spikes, making it ideal for high-resolution Grafana dashboards.

---

### C. Advanced Level

#### Q5. How does Prometheus handle Alerting, and what does the Alertmanager do?
**Answer**: Prometheus evaluates PromQL alert rules at set intervals. If a condition is met, the alert enters a `PENDING` state. If the condition remains true beyond the configured duration (e.g., `for: 5m`), the alert enters the `FIRING` state, and Prometheus forwards the alert payload to **Alertmanager**.
Alertmanager is responsible for:
1. **Deduplication**: Merging redundant alert signals.
2. **Grouping**: Combining related alerts (e.g. grouping 20 node disk warnings into 1 notification).
3. **Routing**: Forwarding alerts to channels (Slack, PagerDuty, Email) based on routing rules.

#### Q6. What is Prometheus federation, and when is it used?
**Answer**: Prometheus federation allows a Prometheus server to scrape metrics from another Prometheus server:
* **Why**: In large-scale systems, a single Prometheus instance cannot scrape millions of targets.
* **How**: We set up local Prometheus scrapers in each database center or Kubernetes cluster, and configure a central Prometheus server to scrape aggregated metrics from the local instances, enabling global dashboarding.

---

### D. HR & Scenario Level

#### Q7. A production dashboard is displaying empty graphs for host metrics. How do you troubleshoot?
**Answer**: I follow a structured checklist:
1. **Verify Exporter Status**: SSH into the target host and verify the `node_exporter` service is running:
   ```bash
   sudo systemctl status prometheus-node-exporter
   ```
2. **Check Port Connectivity**: Query the metrics port from the Prometheus server:
   ```bash
   curl http://<host-ip>:9100/metrics
   ```
3. **Inspect Prometheus Target Status**: Open the Prometheus UI, go to **Status -> Targets**, and check if the host displays as `UP` or `DOWN`. If `DOWN`, inspect the error message (e.g. connection refused, network timeout).
4. **Audit Configurations**: Check `prometheus.yml` to verify target IP mappings are correct.

---

## 2. Self-Assessment Questions

### A. 10 Multiple-Choice Questions (MCQs)
1. What default port does Grafana run on?
   * A) 9090
   * B) 8080
   * C) 3000 (Correct)
   * D) 9100
2. Which metric type representing values can only increase or reset to zero?
   * A) Gauge
   * B) Counter (Correct)
   * C) Histogram
   * D) Summary
3. Which function calculates the average per-second rate of increase over a range window?
   * A) `irate()`
   * B) `rate()` (Correct)
   * C) `increase()`
   * D) `sum()`
4. What tool manages deduplication and routing of alerts in the monitoring stack?
   * A) TSDB
   * B) Node Exporter
   * C) Alertmanager (Correct)
   * D) Pushgateway
5. What default path does Prometheus scrape for metrics on target hosts?
   * A) `/status`
   * B) `/healthz`
   * C) `/metrics` (Correct)
   * D) `/vars`
6. Which Prometheus component is optimized to save timestamped metrics?
   * A) SQL Engine
   * B) TSDB (Correct)
   * C) MongoDB
   * D) SQLite
7. What default port does Prometheus Node Exporter listen on?
   * A) 3000
   * B) 9090
   * C) 9100 (Correct)
   * D) 9093
8. Which PromQL function calculates instant rates of change using the last two data points?
   * A) `rate()`
   * B) `irate()` (Correct)
   * C) `increase()`
   * D) `delta()`
9. How is a 5-minute historical block list denoted in PromQL?
   * A) `{5m}`
   * B) `(5m)`
   * C) `[5m]` (Correct)
   * D) `<5m>`
10. In Grafana, what component manages active connection strings to Prometheus?
    * A) Panel
    * B) Data Source (Correct)
    * C) Alert
    * D) Provisioner

### B. 10 Theory Questions
1. Describe the difference between Gauge and Counter metrics.
2. Explain the pros and cons of the Pull model vs the Push model.
3. How does Prometheus service discovery automate target configurations?
4. What is the role of the Prometheus Pushgateway?
5. Explain the purpose of metric label dimensions.
6. What is a Range Vector in PromQL and how does it differ from an Instant Vector?
7. Describe the Alertmanager routing tree parameters.
8. Explain how the `sum by` operator aggregates metrics in PromQL.
9. What are histograms and summaries used for in latency monitoring?
10. Describe how Grafana dashboard variables make panel graphs dynamic.

### C. 10 Practical Terminal Tasks
1. Install Prometheus and Node Exporter on an Ubuntu VM.
2. Verify Node Exporter returns metrics using curl.
3. Add a custom scrape target to `prometheus.yml`.
4. Reload Prometheus configuration configurations without restarting the service process.
5. Launch the Grafana Server daemon.
6. Configure Prometheus as a Grafana data source.
7. Query the current host memory usage using PromQL.
8. Set up a simple Slack receiver config in Alertmanager.
9. Import a pre-configured community dashboard into Grafana.
10. Audit the last 50 lines of the Prometheus system log.

### D. 5 Scenario Questions
1. **Scenario**: You want to get an alert if CPU usage on *any* host exceeds 90% for more than 5 minutes. How do you write this PromQL alert rule?
2. **Scenario**: An application runs as a short-lived backup cron job (exits in 30 seconds). Prometheus pull scraping cannot capture its metrics. How do you monitor this?
3. **Scenario**: Your Prometheus server is consuming 100% of its disk space because metrics are retained for 1 year by default. How do you configure retention limits?
4. **Scenario**: A developer asks you to monitor the HTTP response latency of a web service. Which metric type (Counter, Gauge, Histogram) do you select?
5. **Scenario**: You want to display CPU usage dynamically for a target host selected from a drop-down list in Grafana. How do you write this query?
