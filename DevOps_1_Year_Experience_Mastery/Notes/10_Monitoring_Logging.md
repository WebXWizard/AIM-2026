# 📊 Module 10: Monitoring, Observability & Logging (1-Year Mastery)

---

## 1. Concept Explanation
Monitoring and Logging are core pillars of Observability. **Monitoring** aggregates numeric time-series performance metrics (CPU, RAM, latency). **Logging** aggregates textual records of events emitted by software runtimes to diagnose system errors.

---

## 2. Architecture
A standard monitoring and centralized logging pipeline architecture:

```
+--------------------+
|  Target VM / Pod   |
| (Node Exporter/    | -- Pulls metrics --> [Prometheus] <--- Queries --- [Grafana]
|  Logspout Agent)   |                                                      (Dashboards)
+---------+----------+
          | Sends logs
          v
+---------+----------+      Consolidates      +-------------------+
|     Logstash       | =====================> |   Elasticsearch   |
| (Log Aggregation)  |                        |  (Search Index)   |
+--------------------+                        +---------+---------+
                                                        |
                                                        v Queries
                                              +---------+---------+
                                              |      Kibana       |
                                              |  (Visualization)  |
                                              +-------------------+
```

---

## 3. Hands-on Practical
### Key Commands & Endpoints
* Prometheus metrics endpoint: `http://localhost:9100/metrics`
* Prometheus Query UI: `http://localhost:9090`
* Grafana Dashboards: `http://localhost:3000` (Default credential: `admin`/`admin`)
* Log checking (Loki / ELK query filters): e.g. `{app="my-service"} |= "error"`

---

## 4. Production Scenario
### Incident: "Grafana dashboard panels are blank, failing to load metrics."
* **Investigation & Resolution:**
  1. Verify the data source connection in Grafana. Ensure the Prometheus URL is correctly defined (e.g. `http://prometheus:9090`).
  2. Verify the Prometheus server is online: `curl -I http://prometheus:9090`.
  3. Navigate to `http://localhost:9090/targets` inside Prometheus. If targets are offline (e.g. Node Exporter is down), SSH to the target machine and verify Node Exporter is active: `systemctl status node-exporter`.

---

## 5. Interview Preparation
### Q1: How does Prometheus collect metrics?
* Prometheus uses a **pull-based** model. It periodically makes HTTP GET queries to target configurations (defined under `/metrics` paths) at defined intervals (defined in `prometheus.yml`), rather than having applications push metric lines.

### Q2: Explain the ELK Stack architecture.
* **Elasticsearch:** A search database engine storing and indexing log records.
* **Logstash:** A server pipeline engine processing, filtering, and structuring raw logs.
* **Kibana:** A dashboard application used to query and visualize Elasticsearch data.

---

## 6. Resume Preparation
* **Resume Point:** "Implemented centralized logging and metrics visualization pipelines using ELK and Grafana, reducing incident resolution times by 40%."
* **Project Idea:** Docker Compose stack deploying Prometheus, Node Exporter, and Grafana with pre-configured dashboard templates.

---

## 7. Common Mistakes
* **Alert Fatigue:** Setting alert triggers too low (e.g. alert on transient CPU spikes), causing teams to ignore notifications. Alert on user-facing metrics (latency, HTTP 5xx rates) instead.
* **No data retention limit:** Not configuring TSDB data retention limits, causing storage drives to fill up and crash the monitoring node.

---

## 8. DevOps Engineer Perspective
* **Monitoring:** Use Prometheus to track memory consumption, network throughput, and API latency.
* **Security:** Limit access to Kibana and Grafana dashboards using authentication controls.
* **Scalability & HA:** Deploy Prometheus in HA configurations or use Thanos to aggregate metrics from multiple clusters.

---

## 9. Mini Project: Local Node Exporter Monitor
Launch Node Exporter and Prometheus using Docker:
1. Create `prometheus.yml`:
   ```yaml
   global:
     scrape_interval: 15s

   scrape_configs:
     - job_name: 'node-exporter'
       static_configs:
         - targets: ['node-exporter:9100']
   ```
2. Create `docker-compose.yml`:
   ```yaml
   version: '3.8'
   services:
     prometheus:
       image: prom/prometheus
       ports:
         - "9090:9090"
       volumes:
         - ./prometheus.yml:/etc/prometheus/prometheus.yml
     node-exporter:
       image: prom/node-exporter
       ports:
         - "9100:9100"
   ```
3. Run: `docker-compose up -d`. Verify targets on `http://localhost:9090/targets`.

---

## 10. Cheat Sheet
* `Exporter`: An agent process exposing target system metrics in Prometheus format.
* `TSDB`: Time Series Database storing data points indexed by timestamps.
* `Loki`: A lightweight, cost-effective log aggregation system (similar to ELK).
