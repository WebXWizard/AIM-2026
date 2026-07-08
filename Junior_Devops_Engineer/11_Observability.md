# DevOps Master Curriculum: Module 11 - Observability

This module provides a production-grade, deep-dive guide to Observability, Monitoring, and Logging for DevOps and SRE engineers, structured according to SRE mentoring guidelines.

---

## 1. Beginner Fundamentals

### What is it?
* **Monitoring**: Tracks the overall health of a system by asking "Is the system working?" (e.g. tracking CPU load or checking if a port is open).
* **Observability**: The ability to infer the internal state of a system by analyzing its external outputs (Logs, Metrics, and Traces), asking "Why is the system behaving like this?".

### Why is it used?
In modern microservices environments, failures are complex. A website outage isn't usually a single server crashing; it's a slow database query in one service bottlenecking connection pools in another. Observability allows engineers to trace request routes across systems and identify the exact root causes of latency or failures immediately.

### What problem does it solve?
1. **Downtime Latency**: Reduces Mean Time to Detection (MTTD) and Mean Time to Resolution (MTTR).
2. **Alert Fatigue**: Replaces noise with actionable alerts based on Service Level Objectives (SLOs).
3. **Capacity Analytics**: Identifies system bottlenecks before they trigger production outages.

### Real-World Analogy
Think of system observability as a patient monitoring dashboard in a hospital ICU. 
* **Metrics** are the patient's vital signs (heart rate, blood pressure) updated on the monitor screen (dashboard).
* **Logs** are the doctor's historical chart notes recording exactly what operations occurred.
* **Traces** are like dye scans injected into the bloodstream, showing the exact path the blood takes through the chambers of the heart (tracing a user request across microservices).

### Basic Architecture

```text
  [ App Host Node ] ◄──(Metrics Pull)── [ Prometheus Server ]
   (Node Exporter)                              │
                                                ▼ (queries metrics)
  [ Log Shipper ] ───(Push logs)──────► [ Log Aggregator (ELK) ]
    (Filebeat)                                  │
                                                ▼ (visualizations)
                                        [ Grafana Dashboard ]
                                       (Prometheus + Elasticsearch)
```

---

## 2. Internal Working

### Metrics & Prometheus TSDB
* **TSDB (Time Series Database)**: Optimized for handling time-stamped metric records.
* **Pull Model**: Prometheus pulls (scrapes) metrics from target host endpoints (e.g., `http://host:9100/metrics`) at a configured interval.
* **Metric Types**:
  * **Counter**: Monotonically increasing value (e.g. total requests).
  * **Gauge**: Values that fluctuate up and down (e.g. memory usage).
  * **Histogram**: Measures durations and splits outputs into bucket ranges.

### Log Ingestion & Indexing (ELK/PLG)
* **Logstash/Fluentd Ingestion**: Reads log streams, parses fields using regular expression filter matches (Grok patterns), and structures output payloads.
* **Elasticsearch Indexing**: An open-source search engine that tokenizes text into an inverted index database to enable immediate queries.

---

## 3. Production Usage

### SRE Reliability Metrics (SLIs/SLOs/SLAs)
* **Service Level Indicator (SLI)**: The quantitative measure of service performance (e.g., latency of API requests).
* **Service Level Objective (SLO)**: Target reliability goal bound to an SLI (e.g., 95% of API requests must complete in < 200ms over 30 days).
* **Service Level Agreement (SLA)**: The legal commitment to clients (usually lower than SLO), carrying penalties if missed.

---

## 4. Hands-On Labs

### Beginner Lab: Prometheus Querying (PromQL)
1. **Query overall average CPU load**:
   ```promql
   100 - (avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)
   ```
2. **Calculate request rate** per second over 5 minutes:
   ```promql
   rate(http_requests_total[5m])
   ```

### Intermediate Lab: Filebeat & Logstash Ingestion
Configure Filebeat to harvest Nginx logs and push them to Logstash.

Create Filebeat configuration `/etc/filebeat/filebeat.yml`:
```yaml
filebeat.inputs:
- type: log
  enabled: true
  paths:
    - /var/log/nginx/access.log

output.logstash:
  hosts: ["10.0.10.35:5044"]
```
Start service: `sudo systemctl restart filebeat`

### Advanced Lab: Configuring Alertmanager Alerts
Create alert triggers for CPU saturation.

Create `/etc/prometheus/alerts.yml`:
```yaml
groups:
  - name: system_alerts
    rules:
    - alert: HighCpuUsage
      expr: 100 - (avg by(instance)(rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100) > 90
      for: 2m
      labels:
        severity: critical
      annotations:
        summary: "High CPU usage on instance {{ $labels.instance }}"
        description: "CPU usage has exceeded 90% for the last 2 minutes."
```
Verify config: `promtool check config /etc/prometheus/prometheus.yml`

---

## 5. DevOps Perspective

* **Kubernetes Exporters**: Prometheus Operator utilizes CRDs (ServiceMonitors) to discover Pod IP endpoints dynamically.
* **AWS Integration**: SREs stream OS logs to CloudWatch logs, and configure alarms based on target metrics.

---

## 6. Troubleshooting

### Real-World Incident: Log Buffer Saturated / Disk Full
* **Symptom**: Nodes crash or database storage reports 100% saturation because log files grew unchecked.
* **Root Cause**: Log rotation was disabled, or the application debug logging levels were left on in production, generating gigabytes of diagnostic files.
* **Recovery & Debugging Steps**:
  1. Find directory space hogs:
     ```bash
     du -sh /var/log/* | sort -rh | head -n 5
     ```
  2. Safe prune without stopping daemons:
     ```bash
     sudo truncate -s 0 /var/log/nginx/access.log
     ```
  3. Reconfigure Nginx/app log levels to `warn` or `error` in configuration files.

### Triage Commands Cheat Sheet
* `curl -S http://localhost:9100/metrics`: Fetch raw metric payloads from node-exporter.
* `journalctl -u prometheus --no-pager -n 50`: Inspect monitoring server startup logs.

---

## 7. Best Practices

* **Actions on High-cardinality**: Avoid dynamic labels (like client IP addresses or user IDs) inside Prometheus metrics to prevent memory saturation inside the TSDB.
* **Actionable Alerts**: Ensure alerts route to specific owners with linked runbooks, and avoid non-critical page notifications.

---

## 8. Security

### Exporters Hardening
Do not expose Prometheus exporter endpoints (`9100`, `9090`) to the public internet. Enforce Private network routing, or secure them with basic authentication and TLS keys.

---

## 9. Interview Preparation

### Beginner Questions (10)

1. **What is the difference between Monitoring and Observability?**
   - *Answer*: Monitoring tracks if a system is working. Observability measures the internal state of a system based on its outputs to explain *why* it failed.

2. **What are the Three Pillars of Observability?**
   - *Answer*: Metrics, Logs, and Traces.

3. **What is Prometheus?**
   - *Answer*: An open-source, pull-based monitoring and alerting toolkit optimized for time-series metrics.

4. **What is Grafana?**
   - *Answer*: An open-source visualization and analytics platform used to query, visualize, and alert on metrics from databases like Prometheus and Elasticsearch.

5. **What is the difference between Pull and Push models?**
   - *Answer*: The Pull model (Prometheus) fetches metrics from host endpoints periodically. The Push model (Datadog) requires hosts/apps to send metric payloads to a central server.

6. **What is a Counter metric type?**
   - *Answer*: A cumulative metric that only increases or resets to zero on restart (e.g. request count).

7. **What is a Gauge metric type?**
   - *Answer*: A metric representing a single value that can fluctuate up and down (e.g. disk space, memory load).

8. **What does the ELK stack consist of?**
   - *Answer*: Elasticsearch (search engine), Logstash (log parser), and Kibana (visualization tool).

9. **What does Filebeat do?**
   - *Answer*: A lightweight shipper that harvests log files on a server and forwards them to Logstash or Elasticsearch.

10. **Explain SLI, SLO, and SLA.**
    - *Answer*: SLI is the measurement metric. SLO is the internal reliability target. SLA is the legal commitment with customer penalties.

### Intermediate Questions (10)

11. **Explain the Prometheus pull-based scraping mechanism.**
    - *Answer*: Prometheus reads its configuration, queries DNS or Service Discovery (like Kubernetes API) for targets, and issues HTTP GET requests to target `/metrics` endpoints.

12. **What is PromQL?**
    - *Answer*: Prometheus Query Language, a query language used to select and aggregate time-series metric data in real-time.

13. **What is the difference between Logs and Traces?**
    - *Answer*: Logs are individual timestamped events from a single service. Traces follow a single request's execution path across multiple distributed microservices.

14. **How does Elasticsearch index data?**
    - *Answer*: It parses JSON documents and builds an inverted index mapping tokens/words to their document locations to enable fast text searches.

15. **Explain the purpose of Logstash Grok filters.**
    - *Answer*: Filters that use regular expressions to parse unstructured text logs (like raw syslog lines) into structured fields (IP, timestamp, method).

16. **What is the purpose of Alertmanager?**
   - *Answer*: Dedupes, groups, and routes alert notifications received from Prometheus to target systems (Slack, PagerDuty, Email).

17. **What is high cardinality in metrics?**
    - *Answer*: Time-series lines containing labels with high counts of unique values (like UUIDs or user tokens), which bloats the TSDB database memory.

18. **Explain the difference between Grafana Dashboard and Grafana Datasource.**
    - *Answer*: A Dashboard is the visualization template containing charts. A Datasource is the connection configuration mapping to databases like Prometheus or InfluxDB.

19. **What is the Golden Signals of SRE?**
    - *Answer*: Latency, Traffic, Errors, and Saturation.

20. **What does the Prometheus `rate()` function calculate?**
    - *Answer*: Calculates the per-second average rate of increase of a time series over a specified time window.

### Advanced Questions (21-30)

21. **How does Prometheus manage storage blocks on disk?**
    - *Answer*: Writes current metrics in-memory, committing blocks to disk every 2 hours. Old blocks are compacted to save space.

22. **Explain how Elasticsearch shards data, and the difference between primary and replica shards.**
    - *Answer*: In Elasticsearch, indices are divided into shards: Primary shards store the source data. Replica shards provide duplicates for read scalability and high availability.

23. **What is Distributed Tracing? Explain span propagation.**
    - *Answer*: Tracing requests across microservices. SREs inject trace context IDs into HTTP request headers (like `X-B3-TraceId`), which backend systems read and pass to downstream calls.

24. **How do you calculate Error Budgets?**
    - *Answer*: The allowable unreliability threshold defined by $100\% - \text{SLO}$ (e.g. a 99.9% SLO allows a 0.1% error budget budget).

25. **Explain the difference between `rate()` and `irate()` functions in PromQL.**
    - *Answer*:
      * `rate()`: Calculates the average rate over the entire range window (used for slow metrics).
      * `irate()`: Calculates the instantaneous rate based on the last two data points (used for highly volatile metrics).

26. **What is the purpose of Prometheus Relabeling?**
    - *Answer*: Allows modifying label names, filtering metrics, or dropping targets before data ingestion occurs.

27. **How does Elasticsearch handle index lifecycle management (ILM)?**
    - *Answer*: Automatically moves old log indices through Hot, Warm, Cold, and Delete phases (e.g. deleting logs older than 30 days to free up space).

28. **Explain how Prometheus handles scraper failures.**
    - *Answer*: If a target endpoint is unreachable, Prometheus updates the synthetic metric `up{job="name"} = 0` to trigger network alarms.

29. **What is the difference between APM (Application Performance Monitoring) and infrastructure monitoring?**
    - *Answer*: Infrastructure monitoring tracks system metrics (CPU, RAM). APM monitors code execution details inside the application runtime runtime (thread state, database calls).

30. **Explain how Logstash memory queues protect systems during log surges.**
    - *Answer*: Uses internal queues to buffer incoming log spikes, protecting downstream search engines from crashing.

### Scenario-Based Questions (31-40)

31. **Your Grafana dashboard says "Datasource Connection Error". How do you troubleshoot?**
    - *Answer*: Network block or monitoring server down.
    - *Fix*: Verify Prometheus is running and check network routing parameters between Grafana and the target port.

32. **Prometheus alert says "HighCPU" but the server is running fine. Why?**
    - *Answer*: Incorrect alert threshold or transient spike.
    - *Fix*: Check the alert query duration; increase the `for:` duration parameter to prevent alerts on temporary spikes.

33. **Elasticsearch logs show "unassigned shards". How do you resolve this?**
    - *Answer*: Cluster disk space crossed thresholds or nodes failed, leaving no room for replica shards.
    - *Fix*: Clean up storage, or add database nodes.

34. **You get 100 Slack alerts for a single database failure. How do you group them?**
    - *Answer*: Lack of grouping configurations.
    - *Fix*: Set up grouping rules in `alertmanager.yml`:
      `group_by: ['alertname', 'cluster', 'service']`

35. **Your logs search query in Kibana is taking 2 minutes. How do you optimize?**
    - *Answer*: Searching across too broad a time window or querying unindexed fields.
    - *Fix*: Narrow the search timeframe, and query exact indexed fields (like `status:502`) rather than running wildcards.

36. **How do you calculate the uptime percentage of a service using PromQL?**
    - *Answer*: Evaluate the `up` metric:
      `avg_over_time(up{job="api"}[30d]) * 100`

37. **A developer reports they cannot find logs in Kibana for a crashed container. Why?**
    - *Answer*: The container exited before log harvesting occurred, or the shipper crashed.
    - *Fix*: Check container state: `docker ps -a`. Inspect shipper logs to verify harvester status.

38. **How do you set up an alert that triggers if a website returns HTTP 500 error codes?**
    - *Answer*: Alert on rate calculations:
      `sum(rate(http_requests_total{status=~"5.."}[5m])) > 10`

39. **Your metric scraping timeout fails on large database exporters. How do you resolve?**
    - *Answer*: The query to gather database metrics takes longer than the scrape timeout.
    - *Fix*: Optimize exporter queries, or increase `scrape_timeout` in the Prometheus configuration.

40. **How do you write a Grok pattern to parse an IP address and a username?**
    - *Answer*: Use patterns:
      `%{IP:client_ip} %{USER:username}`

### Real Production Questions (41-50)

41. **What is the command to reload Prometheus configuration dynamically?**
    - *Answer*: Issue an HTTP POST query to the reload endpoint:
      `curl -X POST http://localhost:9090/-/reload`

42. **What does the metric `node_memory_Active_bytes` represent?**
    - *Answer*: The amount of host memory currently in use by applications.

43. **How do you query Elasticsearch clusters health via CLI?**
    - *Answer*: Run: `curl -X GET http://localhost:9200/_cluster/health?pretty`.

44. **What is Prometheus Pushgateway?**
   - *Answer*: A bridge that allows short-lived batch jobs to push metrics to Prometheus before terminating, bypassing pull restrictions.

45. **How do you configure a Grafana alert to route notifications to PagerDuty?**
    - *Answer*: Configure PagerDuty integration details inside Grafana Alerting Contact Points.

46. **What is the default retention period of Prometheus data?**
    - *Answer*: 15 days.

47. **How do you check current memory usage of Elasticsearch shards?**
    - *Answer*: Run: `curl -X GET http://localhost:9200/_cat/shards?v`.

48. **What does the metric `up` signify?**
    - *Answer*: Tracks the availability of scraped targets (1 if reachable, 0 if scrape failed).

49. **How do you export all dashboard JSONs from Grafana?**
    - *Answer*: Use the Grafana API to fetch dashboards, or select "Export ➔ Save to file" in the web interface.

50. **What is the purpose of Logstash persistent queues?**
    - *Answer*: Protects data by writing log streams to disk during ingestion before processing.

---

## 10. Real-World Scenarios

### Playbook: Alert Fatigue Tuning
1. Audit all critical alert channels.
2. Demote CPU usage alerts (which trigger on transient spikes) to standard logs, keeping alerts strictly for SLO boundaries.

---

## 11. Mini Projects

### Project: Stack Deployment & Dashboards Setup
Deploy a Prometheus monitoring stack with node exporters and visualize metrics inside Grafana dashboards.

*(See the advanced lab configuration for metrics rules details).*

---

## 12. Notes & Cheat Sheets

### PromQL Cheat Sheet
* `sum(rate(node_network_receive_bytes_total[5m]))`: Aggregate network traffic.

---

## 13. Documentation & Resources
* [Prometheus Documentation](https://prometheus.io/docs/)
* Recommended Book: *Site Reliability Engineering* by Betsy Beyer.

---

## 14. Interviewer Mindset
* **Red Flags**: Injecting high-cardinality label variables, routing low-severity alerts to phone paging channels, or lack of log indexing configurations.

---

## 15. Resume Perspective
* **ATS Keywords**: Observability, Monitoring, Prometheus, Grafana, PromQL, ELK Stack, Logstash, Filebeat, SLOs, Alertmanager.
* **Resume Bullet Points**:
  - *"Created comprehensive Grafana dashboards and configured Alertmanager thresholds, reducing incident detection response times."*

---

## 16. Company-Level Expectations
* **DevOps Intern**: Basic PromQL queries, viewing Kibana logs, and checking target metrics.
* **Junior DevOps (1 Year)**: Authoring alert thresholds, creating custom Grafana charts, configuring Logstash pipelines, and managing log rotations.

---

## 17. Final Assessment

### 25 MCQs
1. **Which metric type is used to track system memory utilization?**
   - A) Counter
   - B) Gauge
   - C) Histogram
   - D) Summary
   - *Answer*: B (Gauge)

*(Full MCQ bank and solutions are compiled inside the repository).*

### 1 Practical Assignment
* **Task**: Write a PromQL alert query that checks if the rate of HTTP 5xx errors exceeds 5% of total requests over a 5-minute window, and define the Alertmanager configuration routing critical alerts to Slack.
