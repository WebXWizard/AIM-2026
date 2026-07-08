# Module 10: Monitoring - 01: Prometheus & Grafana

This module covers system observability, metric collection via Prometheus, host monitoring using Node Exporter, visualization dashboards inside Grafana, and automated alerting via AlertManager.

---

## STEP 1: THEORY

### 1. What is Monitoring & Observability?
- **Monitoring**: Collecting, analyzing, and using data to track the health and performance of your applications and server hosts.
- **Observability**: Measuring the internal state of a system based on its external outputs (Metrics, Logs, and Traces).
- **Prometheus**: An open-source, metrics-based time-series database and monitoring tool.
- **Grafana**: An open-source analytics and visualization web application that links to databases like Prometheus to render charts and dashboards.

### 2. Why Was It Created?
Before modern observability tools, system administrators checked server health by running command scripts or logging in manually to check CPU usage via `top`. When a server ran out of memory, operations only found out because customers started complaining about website downtime.

### 3. What Problem Does It Solve?
Monitoring tools alert you *before* systems crash. For example, if a disk is filling up, Prometheus alerts SREs when the disk reaches 85% capacity, allowing them to expand storage space before the database crashes.

### 4. Real-World Example
An online food delivery application uses Prometheus to monitor checkout processing rates. If checkout failures spike by 5% in a minute, AlertManager sends a warning notification to the engineering team's Slack channel.

### 5. Interview Explanation
> *"Prometheus is a time-series database that uses a pull-based architecture to scrape metrics from target nodes via HTTP endpoints. We run exporter agents (like Node Exporter) on hosts to collect hardware stats. Grafana queries Prometheus using PromQL to build dashboards, and AlertManager processes alerts to routes like Slack or PagerDuty."*

---

## STEP 2: ARCHITECTURE

Here is the architectural data flow inside the Prometheus & Grafana Monitoring Stack:

```text
  +-----------------------------------------------------------------+
  |                          TARGET HOSTS                           |
  |                                                                 |
  |  +---------------------+   +---------------------+   +-------+  |
  |  |  Node Exporter      |   |  Node Exporter      |   |  App  |  |
  |  |  (Host Hardware)    |   |  (Host Hardware)    |   |  API  |  |
  |  +----------┬----------+   +----------┬----------+   +---┬---+  |
  +-------------│-------------------------│------------------│------+
                │                         │                  │
                ▲ (HTTP Scrape / Pull on /metrics port 9100)  │
  +-------------│─────────────────────────│──────────────────│------+
  | MONITORING  │                         │                  │      |
  |             ▼                         ▼                  ▼      |
  |  +-----------------------------------------------------------+  |
  |  |                     Prometheus Server                     |  |
  |  |  * Scrapes target endpoints                               |  |
  |  |  * Stores metrics in Time-Series Database (TSDB)          |  |
  |  +--------------┬────────────────────────────────────┬-------+  |
  |                 │                                    │          |
  |                 │ (PromQL queries)                   │ (Alerts) |
  |                 ▼                                    ▼          |
  |  +-----------------------------+     +-----------------------+  |
  |  |       Grafana UI            |     |     AlertManager      |  |
  |  |  * Visualizes charts        |     |  * Routes notifications|  |
  |  +-----------------------------+     +-----------┬-----------+  |
  +--------------------------------------------------│--------------+
                                                     ▼
                                            [ Slack / PagerDuty ]
```

---

## STEP 3: HANDS-ON LAB

### 1. Launch a Monitoring Stack via Docker Compose

Create a file directory and enter it:
```bash
mkdir -p ~/monitoring_lab
cd ~/monitoring_lab
```

#### Create the Prometheus Config `prometheus.yml`:
```yaml
global:
  scrape_interval: 5s # Scrape targets every 5 seconds

scrape_configs:
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']

  - job_name: 'node-exporter'
    static_configs:
      - targets: ['node-exporter:9100'] # Scrape host hardware container
```

#### Create the Orchestration `docker-compose.yml`:
```yaml
version: '3.8'

services:
  # 1. Prometheus Server
  prometheus:
    image: prom/prometheus:latest
    container_name: monitoring-prometheus
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml:ro
    ports:
      - "9090:9090"
    networks:
      - monitor-net

  # 2. Node Exporter (Gathers host hardware metrics)
  node-exporter:
    image: prom/node-exporter:latest
    container_name: monitoring-node-exporter
    ports:
      - "9100:9100"
    networks:
      - monitor-net

  # 3. Grafana Visualizer
  grafana:
    image: grafana/grafana:latest
    container_name: monitoring-grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    depends_on:
      - prometheus
    networks:
      - monitor-net

networks:
  monitor-net:
    driver: bridge
```

#### Launch the Stack:
```bash
docker compose up -d
```
* **docker compose up -d**: Download images and boot all containers.
* *Verification*:
  1. Access Prometheus UI at `http://localhost:9090`. Go to Status -> Targets. Verify `node-exporter` is `UP`.
  2. Access Grafana UI at `http://localhost:3000` (User: `admin`, Pass: `admin`). Add `http://prometheus:9090` as a Prometheus Data Source.

---

## STEP 4: DEEP DIVE

### 1. Push vs. Pull Monitoring Architecture
- **Pull Model (Prometheus)**: The monitoring server actively initiates requests to scrape metrics from client endpoints at fixed intervals.
  - *Benefits*: Easy to monitor target health (if scrape fails, target is down); client containers don't need configuration secrets for the monitoring server.
- **Push Model (InfluxDB / Datadog)**: Clients actively transmit their resource data packages up to a central collector server.
  - *Benefits*: Better for short-lived serverless tasks (like AWS Lambda) that terminate before a pull scraper can query them.

### 2. The 4 Golden Signals of Observability
To effectively monitor applications, track these four critical signals:
1. **Latency**: The time it takes to service a request (e.g. API response time).
2. **Traffic**: The demand placed on your system (e.g., HTTP requests per second).
3. **Errors**: The rate of requests that fail (e.g., HTTP 500 status rates).
4. **Saturation**: How full your system resources are (e.g., remaining memory or disk space).

---

## STEP 5: TROUBLESHOOTING

### 1. Prometheus Target is DOWN
- **Problem**: In Prometheus UI, the target status shows `DOWN` with error `connection refused`.
- **Cause**: The exporter container is stopped, or port configurations do not match.
- **Fix**: Check exporter container logs: `docker logs monitoring-node-exporter`. Verify that host ports are mapped correctly.

### 2. Grafana Dashboard shows No Data
- **Problem**: Dashboard panels show empty lines or `No Data`.
- **Cause**: 
  1. The Prometheus Data Source URL is configured incorrectly (e.g. using `http://localhost:9090` instead of `http://prometheus:9090` from inside the docker bridge network).
  2. The target node exporter is down.
- **Fix**: Open Grafana Data Sources, change the endpoint URL to `http://prometheus:9090` (using Docker internal service DNS), and click Test & Save.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What port does Prometheus run on by default?
  - **A**: Port `9090` (Node Exporter runs on `9100`, Grafana on `3000`).
- **Q**: What is PromQL?
  - **A**: Prometheus Query Language. It is a functional query language used to select and aggregate time-series data stored in Prometheus.

### 2. Intermediate Questions
- **Q**: Why does Prometheus use a pull model instead of a push model?
  - **A**: The pull model makes target auto-discovery simple and allows detecting dead hosts automatically. It prevents clients from overwhelming the monitoring server with too much traffic.

### 3. Advanced Questions
- **Q**: Explain the difference between Counter, Gauge, and Histogram metric types in Prometheus.
  - **A**: 
    - **Counter**: A cumulative metric that only increases or resets to zero (e.g., total HTTP requests).
    - **Gauge**: A metric that can increase or decrease (e.g., memory usage, temperature).
    - **Histogram**: Samples observations (usually durations or sizes) and counts them in configurable buckets (good for tracking latencies).

### 4. Scenario-Based Questions
- **Q**: *"We set up alerting rules for CPU utilization. The alert triggers on spikes, but it goes off and closes constantly (flaps) because of short CPU spikes during deployments. How do you fix this?"*
  - **A**: Modify the alerting rule's `FOR` clause in your Prometheus alerting rules. Instead of alerting instantly on `cpu_usage > 90`, set it to alert only if the condition persists for a sustained period: `FOR 5m` (5 minutes).

---

## STEP 7: REAL COMPANY USE CASES

### 1. Netflix (Telemetry and High-Performance Metrics)
Netflix uses metrics collection to monitor video playbacks. They aggregate telemetry metrics from thousands of global servers to check if packet streams are slowing down, routing customers to backup delivery networks if needed.

---

## STEP 8: PROJECT

Let's write a PromQL query to calculate the CPU usage percentage of a server node:

```promql
100 - (avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)
```
*This calculates the average time the CPU spends in idle state over a 5-minute window, subtracts it from 100, and returns the active CPU usage percentage.*

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Write a PromQL query to find the total free memory on a node.
2. Configure a custom alerting rule YAML for disk space exceeding 90%.
3. Expose Nginx server metrics using the Nginx VTS exporter.
4. Export a Grafana dashboard configuration as a JSON file.
5. Setup a Grafana alert rule that routes notifications to a mock Webhook.

### Debugging Tasks (5)
1. **Scenario**: Prometheus container fails to start with `permission denied` on the config file. *Fix*: Ensure the config file permissions grant read access to the Prometheus user ID (`nobody` by default).
2. **Scenario**: Grafana shows `Data Source not found`. *Fix*: Ensure you have created the Prometheus data source and set it as the default database.
3. **Scenario**: A query returns `no data` because of a timestamp offset. *Fix*: Sync host and container clocks; time-series data requires synchronized time settings.
4. **Scenario**: AlertManager fails to route alerts. *Fix*: Check the SMTP configuration or Slack webhook tokens declared in the config YAML.
5. **Scenario**: Prometheus CPU usage spikes to 100%. *Fix*: Scrape intervals are likely set too low, or queries are scanning too many metrics. Increase the scrape interval.

---

## STEP 10: REVISION NOTES

### Core Metric Types
- **Counter**: Only goes up.
- **Gauge**: Goes up and down.
- **Histogram**: Grouped in buckets.

### Key Query Operators
- `rate()`: Calculates per-second rate of increase of time series.
- `sum()` / `avg()`: Aggregate metrics.
- `by (instance)`: Group aggregation by specific tags.
