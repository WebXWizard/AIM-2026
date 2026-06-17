# 🚀 DevOps Engineer (6-Month Experience) Preparation Suite

Welcome to the **6-Month Experience DevOps Engineer Preparation Suite**! This directory contains notes, interview guides, and runnable project templates designed to prepare you for mid-level DevOps engineer interviews.

---

## 🗺️ Syllabus & Suite Guide

### 📚 Study Notes
* 🐧 **[01. Linux & Administration](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Notes/01_Linux.md)**: Linux boot process, systemd structures, CPU/Disk diagnostics, and user permissions.
* 🌐 **[02. Networking Fundamentals](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Notes/02_Networking.md)**: OSI model, TCP/IP, DNS routing, SSL handshakes, and reverse proxying.
* 🐙 **[03. Git & Code Collaboration](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Notes/03_Git.md)**: Merge vs Rebase, Reset vs Revert, merge conflict resolution, and pre-commit hooks.
* 🐳 **[04. Docker & Containerization](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Notes/04_Docker.md)**: VM vs Container models, multi-stage compilation, volume mounts, and bridge networks.
* 🛠️ **[05. CI/CD & Pipeline Automation](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Notes/05_CICD.md)**: Jenkins controller-agent architecture, Declarative syntax, shared libraries, and webhooks.
* ☁️ **[06. AWS Cloud Services](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Notes/06_AWS.md)**: Compute (EC2), Storage (S3/EBS), Security Groups vs NACLs, and VPC networking.
* 🏗️ **[07. Terraform (IaC)](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Notes/07_Terraform.md)**: Infrastructure state management, HCL syntax, plans/applies, and remote state locks.
* ☸️ **[08. Kubernetes Basics](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Notes/08_Kubernetes.md)**: Pod architectures, Deployments, services (ClusterIP/NodePort), ConfigMaps, and Secrets.
* 📊 **[09. Monitoring & Observability](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Notes/09_Monitoring.md)**: Prometheus time-series metric pull scraping, Node Exporter, and Grafana dashboard connections.

### ❓ Question Guides
* 🎓 **[Top 20 Technical Questions](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Interview_Prep/Top_20_Questions.md)**: Detailed answers to core architectural questions.
* 🚨 **[Top 25 Scenario Troubleshootings](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Interview_Prep/Top_25_Scenario_Questions.md)**: Actionable resolution playbooks for common infrastructure outages.

---

## 🛠️ Practical Projects
1. **[Project 1: Automated CI/CD Pipeline](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Projects/Project_1_Automated_CICD/README.md)** (Jenkins Declarative Pipeline to EC2)
2. **[Project 2: Dockerized MERN Stack](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Projects/Project_2_Dockerized_MERN/README.md)** (Multi-container orchestration behind Nginx proxy)
3. **[Project 3: AWS Infrastructure using Terraform](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Projects/Project_3_AWS_Terraform/main.tf)** (VPC, public subnets, security groups, and EC2 boot script)
4. **[Project 4: Kubernetes Application Deployment](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Projects/Project_4_Kubernetes/README.md)** (Minikube configs, replicas, health probes, ConfigMaps, and NodePorts)
5. **[Project 5: Monitoring Stack](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Projects/Project_5_Monitoring_Stack/README.md)** (Docker Compose layout for Prometheus, Grafana, and Node Exporter)

---

## 🛡️ Real Production Use Case
### Outage Remediation workflow (Blue-Green Switch Fail)
* **Symptom:** During a green release, the router switch causes high response latencies and HTTP 500 errors on product checkout queries.
* **Production Workflow:**
  1. **Triage:** Monitoring trigger sounds in PagerDuty (Grafana alerting rules detect Latency > 2s).
  2. **Audit logs:** Review centralized logs (CloudWatch/ELK). Notice connection errors indicating database connection pool exhaustion.
  3. **Rollback:** Safe traffic redirection back to blue server using load-balancer targets.
  4. **Post-Mortem:** Identify that the new release environment lacked proper DB connection pooling configurations. Fix HCL variables, push updates, test, and reschedule the rollout.

---

## 📝 Consolidated Cheat Sheet

### Systems & Networks
```bash
sudo ss -tulpn              # List all listening ports and PIDs
journalctl -u nginx -f      # Follow live system logs for Nginx
df -h && free -m            # Check storage partitions and free RAM
nc -zv <host> <port>        # Check if remote port is accepting requests
nslookup google.com         # Check DNS resolution
```

### Git & Containers
```bash
git reflog                  # Trace commit HEAD pointer history
git revert <commit>         # Undo commit safely on remote branches
docker system prune -af     # Reclaim space by cleaning Docker caches
docker exec -it <id> sh     # Shell inside running container
```

### Infrastructure & Orchestration
```bash
terraform plan -out=plan    # Run dry-run and save output state file
terraform apply plan        # Apply safe plan target configurations
kubectl get pods -n default # Get active pods in default namespace
kubectl describe pod <name> # View event messages and boot parameters
kubectl logs <name> --prev  # Check logs of previous container crash
```
