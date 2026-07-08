# 🧪 Phase 11 Labs: Setting up the Prometheus & Grafana Monitoring Stack

Hands-on exercises to deploy a local monitoring stack using Docker Compose, scrape system metrics, and set up Alertmanager alerts.

---

## 🛠️ Lab 1: Deploying the Monitoring Stack via Docker Compose

### Goal
Deploy Prometheus, Node Exporter, and Grafana containers on a shared network to monitor host OS performance metrics.

### Step-by-Step Instructions

1. **Create the Project Directory & Configuration**:
   ```bash
   mkdir -p monitoring-stack/config
   cd monitoring-stack
   ```

2. **Write the Prometheus Configuration (`config/prometheus.yml`)**:
   Create a file named `config/prometheus.yml` to define metrics scraping targets:
   ```yaml
   global:
     scrape_interval: 15s # How often to scrape targets

   scrape_configs:
     - job_name: 'prometheus'
       static_configs:
         - targets: ['localhost:9090']

     - job_name: 'node-exporter'
       static_configs:
         - targets: ['node-exporter:9100']
   ```

3. **Create the Docker Compose File (`docker-compose.yml`)**:
   Create a file named `docker-compose.yml`:
   ```yaml
   version: '3.8'

   services:
     prometheus:
       image: prom/prometheus:v2.44.0
       container_name: monitoring_prometheus
       volumes:
         - ./config/prometheus.yml:/etc/prometheus/prometheus.yml:ro
         - prometheus_data:/prometheus
       command:
         - '--config.file=/etc/prometheus/prometheus.yml'
         - '--storage.tsdb.path=/prometheus'
       ports:
         - "9090:9090"
       networks:
         - monitor_net
       restart: unless-stopped

     node-exporter:
       image: prom/node-exporter:v1.6.0
       container_name: monitoring_node_exporter
       volumes:
         - /proc:/host/proc:ro
         - /sys:/host/sys:ro
         - /:/rootfs:ro
       command:
         - '--path.procfs=/host/proc'
         - '--path.sysfs=/host/sys'
         - '--collector.filesystem.mount-points-exclude=^/(sys|proc|dev|host|etc)($$|/)'
       ports:
         - "9100:9100"
       networks:
         - monitor_net
       restart: unless-stopped

     grafana:
       image: grafana/grafana:9.5.2
       container_name: monitoring_grafana
       ports:
         - "3000:3000"
       volumes:
         - grafana_data:/var/lib/grafana
       networks:
         - monitor_net
       restart: unless-stopped

   volumes:
     prometheus_data:
     grafana_data:

   networks:
     monitor_net:
       driver: bridge
   ```

4. **Launch and Verify the Stack**:
   - Start the containers:
     ```bash
     docker compose up -d
     ```
   - Verify status:
     ```bash
     docker compose ps
     ```

5. **Verify Access**:
   - Access the Prometheus Web UI at `http://localhost:9090`. Go to **Status -> Targets** and check that `node-exporter` is marked as `UP`.
   - Access Grafana at `http://localhost:3000` (Default credentials: `admin` / `admin`). Add Prometheus as a Data Source and import the public dashboard `1860` (Node Exporter Full Dashboard) to visualize host metrics.

---

## 🛠️ Lab 2: Configuring Alertmanager Email Alerts

### Goal
Configure Prometheus rules to detect high CPU usage (>85%) and route notifications to Alertmanager.

### Step-by-Step Instructions

1. **Create Alert Rules (`config/rules.yml`)**:
   ```yaml
   groups:
     - name: system_alerts
       rules:
         - alert: HighCpuUsage
           expr: 100 - (avg by(instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100) > 85
           for: 2m
           labels:
             severity: warning
           annotations:
             summary: "High CPU usage on {{ $labels.instance }}"
             description: "CPU usage is above 85% for more than 2 minutes."
   ```

2. **Reference Rules in `config/prometheus.yml`**:
   Append rule configurations to your prometheus.yml file:
   ```yaml
   rule_files:
     - "rules.yml"
   ```

---

## 📝 Assignments

### Assignment 1: PromQL Disk Alert
- Write a PromQL query that computes the estimated disk space exhaustion time. Alert the engineering team if a filesystem is projected to run out of disk space within 4 hours.

### Assignment 2: Slack Alert Routing
- Configure an `alertmanager.yml` file to capture alert notifications from Prometheus and route them to a Slack webhook channel channel. Include the code structure.
