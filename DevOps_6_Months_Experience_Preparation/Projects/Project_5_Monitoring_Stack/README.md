# 📊 Project 5: Monitoring Stack (Prometheus & Grafana)

## Overview
This project deploys a complete local monitoring and observability stack using Docker Compose. The stack provisions three core components:
1. **Prometheus:** Collects metrics periodically from targets.
2. **Grafana:** Displays real-time dashboards of system metrics.
3. **Node Exporter:** Collects system-level hardware metrics (CPU, memory, disk, network) from the host machine and exposes them for Prometheus to scrape.

---

## Folder Layout
```
Project_5_Monitoring_Stack/
├── docker-compose.yml     # Stack orchestrator
├── prometheus.yml         # Prometheus scrape configuration
└── README.md              # Project documentation
```

---

## Execution Guide

### 1. Launch the Stack
Start the monitoring stack containers:
```bash
docker-compose up -d
```

### 2. Verify Port Accessibility
* **Prometheus Dashboard:** Access `http://localhost:9090`
* **Grafana Dashboard:** Access `http://localhost:3000` (Default credentials: `admin` / `admin`)
* **Node Exporter Endpoint:** Access `http://localhost:9100/metrics`

### 3. Check Prometheus Targets
1. Open Prometheus (`http://localhost:9090`).
2. Navigate to **Status > Targets**.
3. Verify the status for both `prometheus` and `node-exporter` targets shows "UP".

### 4. Configure Grafana Dashboard
1. Open Grafana (`http://localhost:3000`), log in, and go to **Connections > Data Sources**.
2. Click **Add data source**, select **Prometheus**, and set URL to `http://prometheus:9090`. Click **Save & test**.
3. To load a ready dashboard: Go to **Dashboards > Import**.
4. Enter Dashboard ID `1860` (Standard Linux Node Exporter dashboard) and click **Load**. Select your Prometheus data source and click **Import**.
5. You should now see real-time graphics of your server CPU, memory, and network utilization!
