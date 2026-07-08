# 📊 Chapter 14: Prometheus & Grafana Monitoring & Observability

Welcome to Chapter 14 of the **DevOps Master Handbook**. This chapter introduces Prometheus and Grafana, detailing metrics collection models, Time Series Databases (TSDB), PromQL query structures, and dashboard visualizations.

---

## 1. Introduction

**Prometheus** is an open-source, metrics-based monitoring and alerting system featuring a multi-dimensional data model, a flexible query language (PromQL), and a pull collection model.
**Grafana** is an open-source visualization and analytics platform that queries metrics from Prometheus (and other sources) to display dynamic, interactive dashboards.

---

## 2. Why do we need this?

Observability is critical for managing production microservices:
1. **Time-Series Data Model**: Track system behavior over time (e.g. CPU utilization, request counts, error rates) in milliseconds.
2. **Dynamic Alerting**: Define alerts using PromQL rules (e.g. "Trigger an alert if error rates exceed 5% for 2 minutes").
3. **Decoupled Architecture**: Prometheus collects and stores metrics, while Grafana focuses on visualizing data, keeping concerns separate.
4. **Service Discovery**: Automatically discover and monitor new application instances in cloud or Kubernetes environments.

---

## 3. Problem it solves

Before modern time-series monitoring platforms like Prometheus & Grafana:
* **Push-Based Bottlenecks**: Older monitoring systems forced thousands of servers to push logs and metrics to a central database. Under high load, this flooded the database, causing crashes.
* **No Historical Context**: Administrators could see *if* a server was currently up, but had no historical graphs to analyze *why* memory usage rose over the past 24 hours.
* **Poor Visualizations**: Generating dashboard graphs required complex custom script integration, lacking real-time interactivity.

Prometheus solved this by introducing an **efficient Pull Model** (scraping HTTP metrics endpoints) and storing metrics in a highly compressed **Time Series Database (TSDB)**. Grafana added premium, interactive dashboard layers.

---

## 4. Real-World Analogy

Think of Prometheus & Grafana as a **Hospital Patient Vitals Monitor**:
* **The Patient** is the **Server / Application**.
* **Prometheus** is the **Vitals Monitoring Machine**:
  * It hooks sensors up to the patient and **scrapes (pulls)** vital signs (heart rate, blood pressure) every few seconds.
  * It saves these readings in its internal memory log (**TSDB**).
  * If heart rate rises above a safe limit, it triggers a warning buzzer (**Alertmanager**).
* **Grafana** is the **Doctor's Visual Dashboard Screen**:
  * It takes the raw data from the vital monitor and draws clean, real-time graphs.
  * The doctor can zoom in on a specific hour to see how the patient's vitals changed during surgery.
* **Exporters** are the **Sensors / Patches**: (e.g. the thermometer patch, the blood pressure cuff) that translate raw physiological stats into readings the machine understands.

---

## 5. Prometheus & Grafana Architecture Diagrams

### Metrics Scraping and Visualizations Topology
Prometheus pulls metrics from target endpoints, stores them in its TSDB, and exposes them to Grafana dashboards and Alertmanager notification endpoints.

```text
 +-------------------------------------------------------------------------+
 |                               Target Hosts                              |
 |                                                                         |
 |    [ Node Exporter ]                     [ App Container ]              |
 |    (Presents HTTP metrics)               (Presents HTTP /metrics)       |
 +--------------------+--------------------------------+--------------------+
                      ^                                ^
                      │ HTTP Scraping (Default Pull)   │ HTTP Scraping
                      │                                │
 +--------------------+--------------------------------+--------------------+
 |                            Prometheus Server                            |
 |                                                                         |
 |   +----------+     +------------------+     +-----------------------+   |
 |   | AlertMgr |<---|    Prometheus    |--->|     TSDB Engine       |   |
 |   | (Alerts) |     |   Core Engine    |     | (Time Series Storage) |   |
 |   +----------+     +--------+---------+     +-----------------------+   |
 +-----------------------------|-------------------------------------------+
                               │ PromQL Query API (Port 9090)
                               v
 +-----------------------------+-------------------------------------------+
 |                            Grafana Dashboard                            |
 |                                                                         |
 |  - Renders dashboard panels                                             |
 |  - Queries Prometheus dynamically using PromQL                          |
 +-------------------------------------------------------------------------+
```

### Flow Diagram: Alerting Pipeline Lifecycle
```mermaid
sequenceDiagram
    autonumber
    Prometheus Server->>Node Exporter: Scrape HTTP metrics (Every 15s)
    Node Exporter-->>Prometheus Server: Return metrics payload (e.g. cpu_usage=92)
    Prometheus Server->>Prometheus Server: Evaluate PromQL Alert Rules (cpu > 80)
    Note over Prometheus Server: Alert condition met (Status: PENDING)
    Note over Prometheus Server: 5 minutes pass (Status: FIRING)
    Prometheus Server->>Alertmanager: Send Alert JSON payload
    Alertmanager->>Slack/PagerDuty: Forward formatted alert notification
    Grafana Dashboard->>Prometheus Server: Query active metrics to render real-time graphs
```

---

## 6. Internal Working

1. **Pull Model Scraping**: Prometheus queries targets at a configured interval (e.g. 15 seconds) by making an HTTP GET request to `/metrics`. The target must format metrics in plain text key-value pairs (Prometheus exposition format).
2. **TSDB Storage**: Metrics are stored as time series (streams of timestamped values belonging to the same metric name and labels). Data is organized in 2-hour blocks, compressing data to minimize disk I/O.
3. **PromQL Engine**: Evaluates query mathematical models (aggregations, rates of change) dynamically at run time.

---

## 7. Core Components & Subsystems

1. **Prometheus Server**: The core engine that scrapes, stores, and queries metrics.
2. **TSDB (Time Series Database)**: The storage engine for time series metrics.
3. **Exporters**: Libraries/daemons that export existing metrics from third-party systems (e.g. `Node Exporter` for host OS metrics, `Blackbox Exporter` for HTTP checks).
4. **Alertmanager**: Deduplicates, groups, and routes alerts to notification channels (Slack, Email, PagerDuty).
5. **Grafana**: The visualization dashboard interface.

---

## 8. Installation & Setup: Monitoring Stack Bootstrap

Bootstrap Prometheus and Grafana on an Ubuntu server:

1. **Install Prometheus**:
   ```bash
   sudo apt-get update
   sudo apt-get install -y prometheus prometheus-node-exporter
   ```
2. **Verify Prometheus service status**:
   ```bash
   sudo systemctl status prometheus
   # Verify port 9090 is open
   # Test: curl http://localhost:9090
   ```
3. **Install Grafana**:
   ```bash
   sudo apt-get install -y apt-transport-https software-properties-common wget
   sudo mkdir -p /etc/apt/keyrings/
   wget -q -O - https://apt.grafana.com/gpg.key | gpg --dearmor | sudo tee /etc/apt/keyrings/grafana.gpg > /dev/null
   echo "deb [signed-by=/etc/apt/keyrings/grafana.gpg] https://apt.grafana.com stable main" | sudo tee -a /etc/apt/sources.list.d/grafana.list
   sudo apt-get update
   sudo apt-get install -y grafana
   ```
4. **Start Grafana service**:
   ```bash
   sudo systemctl start grafana-server
   sudo systemctl enable grafana-server
   ```
   *Open `http://<server-ip>:3000` to access the Grafana UI (Default login: admin/admin).*
5. **Add Prometheus as a Data Source in Grafana**:
   * Go to **Connections -> Data Sources**.
   * Click **Add data source**, select **Prometheus**.
   * Set the URL to `http://localhost:9090`.
   * Click **Save & test**.
