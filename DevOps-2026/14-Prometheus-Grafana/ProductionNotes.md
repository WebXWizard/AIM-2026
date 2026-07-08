# 🏭 Production Operations & Best Practices: Prometheus & Grafana

This document details how companies manage enterprise-scale telemetry stacks, configure high-availability monitoring, optimize storage utilization, and avoid common metrics design mistakes.

---

## 1. Production Example: High-Availability Monitoring with Thanos / Cortex

At enterprise scale, a single Prometheus instance presents a single point of failure and suffers from storage capacity limits. Companies deploy **Thanos** or **Cortex** to achieve high availability and long-term storage:

```text
 [K8s Prometheus Scraper] ──> [Thanos Sidecar] ──> [Uploads Blocks] ──> [S3 Cold Storage Bucket]
                                      ^
                                      │ Queries
 [Grafana Dashboard] ────────> [Thanos Querier Engine]
```

* **Thanos Sidecar**: Runs adjacent to Prometheus. It intercepts Prometheus TSDB 2-hour blocks and uploads them to object storage (like AWS S3) for long-term archiving.
* **Thanos Querier**: Directs query routing. When Grafana sends a query, Thanos Querier pulls real-time data from Prometheus and historical data from the S3 bucket, merging them seamlessly into a single graph dashboard. This enables endless metric retention at minimal cost.

---

## 2. Real DevOps Scenario: Remediating Cardinality Explosion Outages

### Problem
A company's Prometheus server ran out of memory (OOM) and crashed repeatedly. Investigation showed that a developer had instrumented an application metrics tracker using **User ID** as a label:
```text
http_requests_total{user_id="120938"}
```
With 5 million active users, this created 5 million unique time-series streams in the database. This is known as **Cardinality Explosion**. The TSDB ran out of RAM capacity to index these series, crashing the system.

### Resolution
We resolved the cardinality outage using the following steps:

1. **Applied Metric Relabel Configurations**: Configured Prometheus to drop the high-cardinality label at scrape time:
   ```yaml
   # prometheus.yml
   metric_relabel_configs:
     - source_labels: [__name__]
       regex: "http_requests_total"
       action: keep
     - regex: "user_id"
       action: labeldrop
   ```
2. **Cleaned up TSDB blocks**: Deleted the corrupted high-cardinality blocks and rebooted the server.
3. **Established Instrumentation Guidelines**: Standardized developer guides to never use high-cardinality fields (IDs, email addresses, timestamps, UUIDs) as metric labels. Use logs or traces for tracking user-specific transactions.

---

## 3. Security Best Practices

1. **Disable Public Scrape Access**: Restrict metrics endpoints (`/metrics`) to internal VPC networks or set up basic authentication:
   ```yaml
   basic_auth:
     username: admin
     password: password_secure
   ```
2. **Restrict Grafana Access**: Disable anonymous user logins and integrate single sign-on (SSO) authentication (like Google OAuth or LDAP).
3. **Isolate Alertmanager endpoints**: Secure Alertmanager APIs to prevent malicious actors from silencing alerts.

---

## 4. Performance Optimization

1. **Enforce Retention Limits**: Set maximum disk usage or retention limits inside the Prometheus startup configurations to prevent disk saturation:
   ```text
   --storage.tsdb.retention.time=15d
   --storage.tsdb.retention.size=50GB
   ```
2. **Scrape Interval Tuning**: Adjust scrape intervals based on concern (e.g. scrape business APIs every 60s instead of 15s to save CPU cycles).
3. **Leverage Recording Rules**: Compute complex, slow PromQL queries beforehand on a schedule, saving the result as a new metric (e.g., `job:http_requests:rate5m`), speeding up Grafana panel loads.

---

## 5. Common Configuration Mistakes

* **Using high-cardinality labels**: Tagging metrics with unique values (UUIDs, transaction IDs), causing cardinality explosions.
* **Confusing Counter and Gauge functions**: Using `rate()` on Gauges (like memory usage metrics) or querying Gauges directly without aggregation, returning misleading average lines.
* **Scraping targets too frequently**: Setting `scrape_interval: 1s`, overloading application processes and flooding database storage.
* **Not configuring Alert grouping**: Failing to group alerts in Alertmanager, causing alert fatigue (e.g. sending 100 separate Slack messages when a single network switch goes down).
```
