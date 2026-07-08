# 🧪 Chapter 14 Labs: Scrapers, PromQL, & Grafana Dashboards

Hands-on exercises to configure metrics scrapers, write PromQL monitoring queries, define alerting rules, and build Grafana dashboards.

---

## 🛠️ Lab 1: Configuring Scrapes and Querying metrics with PromQL

### Goal
Configure Prometheus to scrape a local Node Exporter instance, start the services, verify target health, and execute PromQL queries to check host performance.

---

### Step-by-Step Instructions

#### Step 1: Install Prometheus and Node Exporter
```bash
sudo apt-get update
sudo apt-get install -y prometheus prometheus-node-exporter
```

#### Step 2: Configure Scrape Target
Open `/etc/prometheus/prometheus.yml` and verify the `scrape_configs` block contains the node-exporter job:
```yaml
scrape_configs:
  - job_name: "node-exporter"
    static_configs:
      - targets: ["localhost:9100"]
```

#### Step 3: Restart Prometheus to apply configurations
```bash
sudo systemctl restart prometheus
```

#### Step 4: Verify targets health
1. Open a browser and navigate to `http://<server-ip>:9090`.
2. Go to **Status -> Targets**.
3. Verify that the `node-exporter` endpoint displays a status of **UP**.

#### Step 5: Execute PromQL queries in the console
Navigate to the graph/query panel in the Prometheus UI and run:
1. **Check active CPU cores**:
   ```promql
   count(node_cpu_seconds_total{mode="idle"})
   ```
2. **Calculate Free Memory (GB)**:
   ```promql
   node_memory_MemFree_bytes / 1024 / 1024 / 1024
   ```
3. **Check rate of disk writes (5-minute average)**:
   ```promql
   rate(node_disk_written_bytes_total[5m])
   ```

---

## 🛠️ Lab 2: Creating Alert Rules and routing to Alertmanager

### Goal
Define a custom alerting rule in Prometheus that fires if CPU utilization exceeds 80%, start Alertmanager, and verify the alert state pipeline.

---

### Step-by-Step Instructions

#### Step 1: Install Alertmanager
```bash
sudo apt-get install -y prometheus-alertmanager
```

#### Step 2: Create the Alerting Rules file
Create a file named `/etc/prometheus/rules.yml`:
```yaml
groups:
  - name: host_alerts
    rules:
      - alert: HighCPUUsage
        expr: (1 - sum(rate(node_cpu_seconds_total{mode="idle"}[5m])) by (instance) / sum(rate(node_cpu_seconds_total[5m])) by (instance)) * 100 > 80
        for: 2m
        labels:
          severity: warning
        annotations:
          summary: "Host High CPU Usage Warning"
          description: "CPU usage on {{ $labels.instance }} has exceeded 80% for 2 minutes."
```

#### Step 3: Register the rules file in `prometheus.yml`
Edit `/etc/prometheus/prometheus.yml` and add the reference:
```yaml
rule_files:
  - "/etc/prometheus/rules.yml"
```

#### Step 4: Validate syntax and reload services
1. Validate rule syntax:
   ```bash
   promtool check rules /etc/prometheus/rules.yml
   # Confirm validation output returns success
   ```
2. Reload Prometheus configurations:
   ```bash
   sudo systemctl restart prometheus
   ```

#### Step 5: Verify the Alert state pipeline
1. Navigate to `http://<server-ip>:9090/alerts`.
2. Locate the `HighCPUUsage` alert.
3. Simulate load using `stress` (e.g. `stress --cpu 4`).
4. Watch the alert state transition from **INACTIVE** to **PENDING**, and finally to **FIRING** after 2 minutes.
5. Check Alertmanager UI at `http://<server-ip>:9093` to verify it received the firing alert.
```
