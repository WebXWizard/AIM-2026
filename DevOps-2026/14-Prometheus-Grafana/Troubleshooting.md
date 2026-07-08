# 🐞 Prometheus & Grafana Troubleshooting Runbook

This document describes common monitoring stack errors, explains why they occur, and details step-by-step diagnostic and resolution actions.

---

## 1. Target Scrape Error ("context deadline exceeded" or "connection refused")

### Why the error occurs
Prometheus cannot pull metrics from the target node. This is caused by the exporter service process not running, network firewalls blocking the exporter port (e.g. 9100), or a slow response from the exporter that exceeds the timeout limit.

### How to identify it
Open Prometheus UI, go to **Status -> Targets**, check the error message in the Target details:
```text
State: DOWN
Error: context deadline exceeded (or connection refused)
```

### How to resolve it
1. Check if exporter process is active on target host:
   ```bash
   sudo systemctl status prometheus-node-exporter
   ```
2. Verify port listening status:
   ```bash
   sudo ss -tulpn | grep :9100
   ```
3. Test connectivity directly from the Prometheus server machine using curl:
   ```bash
   curl -m 5 http://<target-ip>:9100/metrics
   ```
4. If curl hangs, update Security Groups or firewall settings (UFW/iptables) to permit ingress traffic on port 9100.

---

## 2. Grafana Dashboard Panels Show "No data"

### Why the error occurs
Grafana successfully communicates with the dashboard UI, but panel queries return empty arrays. This is caused by Prometheus not receiving data, time synchronization issues between servers, or typos in the PromQL query structure.

### How to identify it
Visual panels display empty grids or "No data" warning signs.

### How to resolve it
1. Verify the Data Source configuration:
   * Go to **Connections -> Data Sources -> Prometheus**.
   * Click **Save & test** and verify it returns: "Successfully queried the Prometheus API".
2. Check Time Range Settings:
   * Look at the top right corner of the Grafana panel. If set to a time range in the future or a narrow window, change it to "Last 1 hour".
3. Check Time Sync:
   * Ensure both Grafana and Prometheus servers are synced using Network Time Protocol (NTP). If times differ by more than a minute, metrics data timestamps will align outside the active query window.
4. Copy the PromQL query from the Grafana panel and execute it directly in the Prometheus Console UI to check if it returns data.

---

## 3. Prometheus Server Crashes ("WAL corruption")

### Why the error occurs
If the Prometheus server machine experiences a sudden power loss or runs out of disk capacity, active Write-Ahead Log (WAL) storage blocks can corrupt, blocking the service reboot.

### How to identify it
Prometheus service fails to start:
```text
level=error msg="Opening storage failed" err="wal: corrupt segment"
```

### How to resolve it
1. Move the corrupted WAL directory to a backup location to force rebuilds:
   ```bash
   sudo mv /var/lib/prometheus/metrics2/wal /var/lib/prometheus/metrics2/wal_corrupted
   ```
2. Restart the service:
   ```bash
   sudo systemctl start prometheus
   ```
   *Note: This clears active raw caching memory data, but allows the TSDB engine to boot successfully.*
```
