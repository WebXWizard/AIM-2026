# Complete DevOps Engineer (1 Year Experience) Roadmap

Targeting a **DevOps Engineer (1 Year Experience)** profile requires mastering not just tool parameters, but their internal workings, systems architecture, troubleshooting, and production best practices.

---

## 🗺️ Roadmap Core Modules

```mermaid
graph TD
    M1[1. Linux Core] --> M2[2. Networking]
    M2 --> M3[3. Git & GitHub]
    M3 --> M4[4. Bash Scripting]
    M4 --> M5[5. Docker Containers]
    M5 --> M6[6. Kubernetes]
    M6 --> M7[7. AWS Cloud]
    M7 --> M8[8. Terraform IaC]
    M8 --> M9[9. CI/CD Pipelines]
    M9 --> M10[10. Nginx Proxy]
    M10 --> M11[11. Observability]
    M11 --> M12[12. Security]
```

---

### 🐧 1. Linux Core (Systems Administration)
* **Master Guide**: [01_Linux.md](file:///c:/Users/shahealam/Desktop/AIM-2026/Junior_Devops_Engineer/01_Linux.md)
* **Architecture**: Monolithic Kernel vs. Microkernel, User Space vs. Kernel Space, System Calls, and OS Boot Sequences.
* **Basic CLI Operations**:
  - Files navigation: `ls`, `cd`, `pwd`, `cp`, `mv`, `rm`
  - Find & Parse patterns: `find`, `grep`, `awk`, `sed`, `sort`, `cut`
* **Access Control & Permissions**:
  - Editing permissions: `chmod`, `chown`
  - Base creation mask: `umask`
* **User Management**: `useradd`, `usermod`, `groupadd`, `passwd`
* **Process Tracking**: `ps`, `top`, `htop`, `kill`, `pkill`, `jobs`
* **Storage & Resource Monitoring**:
  - Memory usage: `free -h`
  - Disk capacity: `df -h`, `du -sh`
  - CPU load & uptime: `uptime`, `vmstat`, `iostat`
* **Log Ingestion**: `journalctl`, `tail -f`, `less`
* **Diagnostic Sockets**: `ping`, `traceroute`, `curl`, `wget`, `nslookup`, `dig`, `ss`, `netstat`

---

### 🌐 2. Networking (Deep Systems Flow)
* **Master Guide**: [02_Networking.md](file:///c:/Users/shahealam/Desktop/AIM-2026/Junior_Devops_Engineer/02_Networking.md)
* **Protocols & Reference Models**: OSI 7-Layer model, TCP/IP Suite, TCP vs. UDP differences, and connection flags.
* **Handshake Lifecycle**:
  - **Three-Way Handshake**: `SYN` ➔ `SYN-ACK` ➔ `ACK`
  - **Four-Way Connection Termination**: `FIN` ➔ `ACK` ➔ `FIN` ➔ `ACK`
* **IPv4 Address Partitioning**: CIDR notation (e.g. `/24`), subnetting math, and RFC 1918 Private ranges (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`) vs. Public ranges.
* **Domain Name System (DNS)**: `A` (IPv4 lookup), `AAAA` (IPv6), `CNAME` (canonical mapping), `MX` (mail routing), and `TXT` (domain verification).
* **Firewalls & NAT**: Static network translation, AWS Security Groups (stateful NIC firewall) vs. Network ACLs (stateless subnet firewall).
* **Network Routing**: Route tables configuration and default gateway hops analysis.

---

### 🐙 3. Git & GitHub (Collaboration & Code Control)
* **Master Guide**: [03_Git_Github.md](file:///c:/Users/shahealam/Desktop/AIM-2026/Junior_Devops_Engineer/03_Git_Github.md)
* **Local Repo Tracking**: `git init`, `git clone`, `git add`, `git commit`
* **Remote Repository Sync**: `git push`, `git pull`, `git fetch`
* **Branch Revisions**:
  - `git merge`: Chronological merge committing.
  - `git rebase`: Rewriting linear commit history hashes.
* **Branching Workflows**: GitFlow, Trunk-Based development, and Pull Request (PR) review boundaries.
* **Git Operations**: Resolving merge conflicts, `git cherry-pick`, `git stash`, tags tracking, and automating git hooks.

---

### 🐚 4. Bash Scripting (Operations Automation)
* **Master Guide**: [04_Bash_Scripting.md](file:///c:/Users/shahealam/Desktop/AIM-2026/Junior_Devops_Engineer/04_Bash_Scripting.md)
* **Script Fundamentals**: Shebang definition (`#!/bin/bash`), input parameters, variable declarations, loops (`for`, `while`), conditional checks (`if-else`, `case`), functions, and arrays.
* **Hands-on SRE Script Templates**:
  - Log Cleanup: Check files older than X days and run compress/delete.
  - Backup: Package assets directory and push to AWS S3.
  - Health check: Ping server endpoints and return HTTP alert codes.
  - Automated deployment: Run container restarts on code pushes.

---

### 🐳 5. Docker (Containers Virtualization)
* **Master Guide**: [05_Docker.md](file:///c:/Users/shahealam/Desktop/AIM-2026/Junior_Devops_Engineer/05_Docker.md)
* **Isolation Mechanics**: Linux kernel namespaces (PID, NET, MNT, IPC) for process grouping and cgroups for resource caps.
* **Compilation & Running**: Images registries, running containers lifecycle, network bridges, and persistent volume mounts.
* **Dockerfile Syntax**: `FROM`, `WORKDIR`, `COPY`, `ADD`, `RUN`, `CMD`, `ENTRYPOINT`, `EXPOSE`, `ENV`, `ARG`
* **Image Optimizations**: Multi-stage builds compile separation, layer caching techniques, and lightweight alpine base images.
* **Orchestration**: `docker-compose.yml` local orchestration (services, environment credentials, networking, and volumes).

---

### ☸️ 6. Kubernetes (Production Container Orchestration)
* **Master Guide**: [06_Kubernetes.md](file:///c:/Users/shahealam/Desktop/AIM-2026/Junior_Devops_Engineer/06_Kubernetes.md)
* **Control Plane Nodes**: kube-apiserver gateway, etcd cluster database state registry, kube-scheduler scheduling, and kube-controller-manager loops.
* **Worker Nodes Agent**: kubelet node lifecycle agent, kube-proxy iptables router, and Container Runtime interface (containerd).
* **Core API Objects**: Pods, Deployments replica scale, ReplicaSets, Services, ConfigMaps, Secrets, Ingress traffic controllers, Namespaces isolation, and storage components (PV, PVC, StorageClasses).
* **Networking Types**: ClusterIP (internal), NodePort (host ports exposure `30000-32767`), and LoadBalancer cloud gateway.
* **Troubleshooting Logs**: `kubectl get pods`, `kubectl logs`, `kubectl describe`, `kubectl exec`

---

### ☁️ 7. AWS Cloud Infrastructure
* **Master Guide**: [07_AWS_Cloud.md](file:///c:/Users/shahealam/Desktop/AIM-2026/Junior_Devops_Engineer/07_AWS_Cloud.md)
* **Identity Access (IAM)**: Users policies, IAM groups, assumed roles, and Least Privilege access control.
* **Virtual Servers (EC2)**: AMIs, instance sizing, key pairs SSH keys, Security Groups, and bootstrap user-data.
* **Storage Tiers**: S3 object storage lifecycle policies, EBS block volumes, and EFS shared network file systems.
* **Networking (VPC)**: Subnets (public vs private), route tables mapping, Internet Gateways (IGW), and NAT Gateways.
* **Observability & Alerts**: CloudWatch performance logs, CloudTrail API audits, Application Load Balancer (ALB) Layer 7 path routing, and Network Load Balancer (NLB) Layer 4 socket proxy.
* **Databases**: RDS managed relational databases (Multi-AZ HA vs Read Replicas).

---

### 🏗️ 8. Terraform (Infrastructure as Code)
* **Master Guide**: [08_Terraform.md](file:///c:/Users/shahealam/Desktop/AIM-2026/Junior_Devops_Engineer/08_Terraform.md)
* **Syntax Blocks**: `provider` definitions, `resource` configurations, input `variable`, `output` values, and reusable `module` blocks.
* **Local State Flow**: `terraform init`, `terraform plan`, `terraform apply`, `terraform destroy`
* **Production Operations**: Remote S3 state files tracking, DynamoDB state concurrent locking, and multi-environment workspaces.

---

### 🔄 9. CI/CD Automation (Pipelines Control)
* **Master Guide**: [09_CI_CD.md](file:///c:/Users/shahealam/Desktop/AIM-2026/Junior_Devops_Engineer/09_CI_CD.md)
* **GitHub Actions Workflows**: Workflow configurations, parallel runner jobs, sequential task steps, and secrets variables.
* **Continuous Integration Steps**:
  `Code Pull` ➔ `Build Compilation` ➔ `Testing Execution` ➔ `Docker Compile` ➔ `Push Registry` ➔ `Server Deploy`
* **Troubleshooting Pipelines**: Debugging runner timeouts, managing self-hosted runners, and secure secrets handling.

---

### 🚀 10. Nginx (Reverse Proxy & Load Balancing)
* **Master Guide**: [10_Nginx.md](file:///c:/Users/shahealam/Desktop/AIM-2026/Junior_Devops_Engineer/10_Nginx.md)
* **Web Proxy Routing**: Reverse proxy mapping, Layer 7 load balancing algorithms, virtual hosts index configurations, and HTTP headers forwards.
* **Core Directives**: `server`, `location`, `proxy_pass`
* **Transport Encryption**: SSL certificates installation, SSL termination, and Certbot automation.

---

### 📊 11. Monitoring & Logging (Observability)
* **Master Guide**: [11_Observability.md](file:///c:/Users/shahealam/Desktop/AIM-2026/Junior_Devops_Engineer/11_Observability.md)
* **Prometheus**: Time-series collection, HTTP scrape metrics endpoints, node exporters configuration, and PromQL alerts.
* **Grafana**: Dashboard configurations, log datasources mapping, and alerts routing.
* **Centralized Logging**: Elasticsearch, Logstash, Kibana (ELK) stack, Loki lightweight logs collector, and Filebeat/Fluentd shippers.
* **SRE Performance Metrics**: Tracking Host CPU loads, memory footprints, disk IOPS limits, and network interface drops.

---

### 🔒 12. Security Best Practices
* **Master Guide**: [12_Security.md](file:///c:/Users/shahealam/Desktop/AIM-2026/Junior_Devops_Engineer/12_Security.md)
* **Linux Security**: SSH key hardening, disabling root password login, and fail2ban installation.
* **AWS Cloud Security**: Least Privilege IAM, VPC isolation, and limiting public Security Group rules.
* **Containers Security**: Non-root container base executions, Docker content trust, and secrets management tools.

---

## 📁 13. Production Projects You Must Explain

### 🛠️ Project 1: Automated MERN Deployment
* **Workflow**: A code push triggers GitHub Actions ➔ runs lint tests ➔ builds Docker image ➔ pushes to ECR ➔ SSH triggers AWS EC2 deployment ➔ Nginx serves traffic over HTTP port 80.
* [Go to Project 1 Folder](file:///c:/Users/shahealam/Desktop/AIM-2026/automated-mern-build-workflow/)

### 🏗️ Project 2: Terraform AWS VPC Network Infrastructure
* **Workflow**: Terraform HCL declares a multi-AZ VPC, subnets, NAT Gateways, Security Groups, and EC2 instance, backing state files safely in S3 with DynamoDB lock support.
* [Go to Project 2 Folder](file:///c:/Users/shahealam/Desktop/AIM-2026/WebXWizard-SRE/Projects/terraform-aws-network-infrastructure/)

---

## 🎯 Technical Interview Prep Priority List
* 📄 **YAML Configuration Mastery**: [Core_Yaml_Mastery.md](file:///c:/Users/shahealam/Desktop/AIM-2026/Junior_Devops_Engineer/Core_Yaml_Mastery.md) - Learn to write the 9 core DevOps files from memory.
* 📝 **YAML Fundamentals**: [14_yaml_fundamentals.md](file:///c:/Users/shahealam/Desktop/AIM-2026/Junior_Devops_Engineer/14_yaml_fundamentals.md) - Deep dive into YAML syntax, data types, and interview questions.
* 📝 **YAML Short Notes**: [13_yaml.md](file:///c:/Users/shahealam/Desktop/AIM-2026/Junior_Devops_Engineer/13_yaml.md) - Quick reference for the most important production-ready YAML files.
* **Priority 1 (Must Know)**:
  - Linux Systems
  - Networking Models & DNS
  - Git Branching & Workflows
  - Docker Containers Isolation
  - Docker Compose Configuration
  - AWS EC2, VPC, IAM
  - GitHub Actions Pipelines
  - Terraform IaC Fundamentals
* **Priority 2 (Highly Recommended)**:
  - Kubernetes Controllers
  - Nginx configuration directives
  - Centralized Logging & Monitoring (Prometheus/Grafana)
* **Priority 3 (Nice to Know)**:
  - GitOps tools (ArgoCD)
  - Helm package manager
