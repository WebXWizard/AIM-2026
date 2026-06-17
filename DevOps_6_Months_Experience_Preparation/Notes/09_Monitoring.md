# 📊 Module 09: Monitoring & Observability

---

## 1. Concept
Monitoring is the process of collecting, aggregating, analyzing, and alerting on system performance data (metrics, logs, and traces). It provides visibility into server CPU/RAM utilization, network throughput, API response times, and application error logs. Observability takes this further by enabling teams to understand why a system is behaving a certain way from external outputs.

---

## 2. Why Companies Use It
* **Proactive Outage Detection:** Alerts notify engineers when system metrics breach safe thresholds (e.g. CPU > 90%), allowing them to intervene before services fail.
* **Troubleshooting Root Causes:** Consolidates logs and execution timelines in a single place to make debugging fast.
* **Capacity Planning:** Helps teams analyze long-term resource usage patterns to scale infrastructure efficiently.
* **Business SLA Tracking:** Validates application uptime metrics to ensure contractual obligations are met.

---

## 3. Real-world Examples
* **Auto-alerting:** Setting up an alert that sends a Slack message to the team if API HTTP 5xx error responses exceed 1% over a 5-minute window.
* **Interactive Dashboards:** Viewing real-time CPU, Memory, Disk IOPS, and active network connections of 50 servers inside a unified Grafana panel.

---

## 4. Key Concepts & Tools
* **Prometheus:** An open-source, metrics-based monitoring and alerting toolkit. It uses a pull-based model, scraping metrics endpoints (e.g. `/metrics`) of targets at regular intervals. It stores metrics in a time-series database (TSDB).
* **Grafana:** A visualization and dashboard suite that connects to data sources like Prometheus, CloudWatch, and Elasticsearch to render interactive graphs.
* **CloudWatch:** AWS native service providing log storage, metric collections, and alarm configurations.
* **Node Exporter:** A Prometheus helper daemon running on Linux servers that exports hardware and OS metrics.

---

## 5. Common Interview Questions
### Q1: What is Prometheus, and is it push or pull based?
* Prometheus is an open-source system monitoring and alerting tool. It is primarily **pull-based**, meaning it scrapes metrics from target applications via HTTP endpoints (e.g. `http://target-ip:9100/metrics`) at configured intervals, rather than applications pushing metrics to it.

### Q2: What is Grafana, and how does it relate to Prometheus?
* Grafana is a visualization platform. It does not store metrics or logs itself. It connects to database engines (like Prometheus) as a **data source**, querying their databases and rendering the output in user-friendly dashboards.

### Q3: What is the difference between Metrics, Logs, and Traces?
* **Metrics:** Numeric values measured over time (e.g., CPU load: 42%, request count: 120/sec). Excellent for real-time alerting.
* **Logs:** Text lines written by applications when events occur (e.g., "Database connection failed"). Excellent for detailed root-cause troubleshooting.
* **Traces:** Traces track the execution path of a single web request across multiple microservice components, showing exactly where latency bottlenecks occur.

---

## 6. Scenario-based Questions
### Scenario 1: A "High Memory Usage" alert triggers. How will you troubleshoot?
1. **Verify Alert Validity:** Log in to Grafana or the target machine. Run `free -m` to verify the actual free memory.
2. **Identify Memory Hog:** Run `top` or `htop`, press `M` to sort running processes by memory utilization. Note the PID.
3. **Inspect Logs:** Run `lsof -p <PID>` or inspect the application logs for memory leak patterns (such as OOM exceptions or full garbage collections).
4. **Resolution:** Gracefully restart the service to flush memory. If it is a recurring leak, notify the development team to audit the application code.

### Scenario 2: Service Health Check Alert is failing.
1. **Verify HTTP Status:** Use `curl -Iv http://localhost:<port>/health` to check if the application is returning an HTTP 200.
2. **Verify Process Status:** Check if the process is running: `systemctl status <service_name>`.
3. **Verify Log errors:** Check `/var/log/syslog` or application log files to check for database connection failures, port conflicts, or startup crashes.

---

## 7. Troubleshooting Steps
1. **Grafana Dashboards Blank:** Check the data source connection configuration. Ensure the Prometheus server is online and accessible.
2. **Prometheus Targets Offline:** Go to the Prometheus dashboard under the `/targets` path. Check the error status. If it displays connection refused, ensure the Node Exporter service is running on the target server.

---

## 8. Hands-on Project: Local Prometheus Node Exporter Setup
Monitor your local server's hardware metrics:
1. Run Node Exporter using Docker to expose hardware stats:
   ```bash
   docker run -d -p 9100:9100 --name node-exporter prom/node-exporter
   ```
2. Verify metrics are visible in your browser:
   ```bash
   curl http://localhost:9100/metrics
   ```
3. Create a `prometheus.yml` configuration file:
   ```yaml
   global:
     scrape_interval: 15s

   scrape_configs:
     - job_name: 'node'
       static_configs:
         - targets: ['host.docker.internal:9100']
   ```
4. Start Prometheus using Docker, mounting the configuration file:
   ```bash
   docker run -d -p 9090:9090 -v $(pwd)/prometheus.yml:/etc/prometheus/prometheus.yml --name prometheus prom/prometheus
   ```
5. Navigate to `http://localhost:9090/targets` in your browser. Verify the `node` target status shows "UP".

---

## 9. Resume Points
* "Configured system and container monitoring dashboards inside Grafana using Prometheus data sources, decreasing time-to-detection of failures."
* "Implemented Prometheus Node Exporter daemons and alert triggers, tracking host and runtime performance."

---

## 10. Common Mistakes
* **Alert Fatigue:** Setting alert thresholds too low, causing alert messages to trigger constantly. This leads to engineers ignoring alerts, potentially missing critical outages. Keep alerts focused on user-facing metrics (like error rates and response times) rather than temporary CPU spikes.
* **Not retaining metrics data:** Forgetting to configure Prometheus disk storage limits and retention periods, causing the TSDB to consume all available disk space, crashing the monitoring node.
