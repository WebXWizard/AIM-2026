# 🚀 DevOps Engineer (1-Year Experience) Mastery Suite

Welcome to the **1-Year Experience DevOps Engineer Mastery Suite**! This directory contains notes, interview guides, and runnable project templates designed to prepare you for mid-level DevOps engineer interviews.

---

## 🗺️ Syllabus & Suite Guide

### 📚 Study Notes
* 🐧 **[01. Linux Administration](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Notes/01_Linux.md)**: SUID/SGID, LVM, swap, targets, and diagnostics.
* 🌐 **[02. Networking](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Notes/02_Networking.md)**: Layer 4 vs Layer 7 ELB routing, CIDR subnetting, VPN tunnels, and SSL handshakes.
* 🐙 **[03. Git & GitHub](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Notes/03_Git.md)**: Branch rebases, resets/reverts, stashing stack, cherry-picking, and commit gates.
* 🐳 **[04. Docker & Containers](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Notes/04_Docker.md)**: Namespaces/cgroups, multi-stage compilation, overlay networks, and volume layouts.
* 🛠️ **[05. CI/CD & Pipeline](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Notes/05_CICD.md)**: Jenkins agent runners, Shared Libraries, GitHub Actions, and deployment patterns (Blue-Green, Canary).
* ☁️ **[06. AWS Cloud Services](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Notes/06_AWS.md)**: EC2, Auto Scaling, ELB, EBS vs EFS, VPC design, IAM security policies, and CloudWatch.
* 🏗️ **[07. Terraform (IaC)](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Notes/07_Terraform.md)**: State synchronization, S3 remote backends, DynamoDB state locking, and modular templates.
* 🎛️ **[08. Ansible Configurations](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Notes/08_Ansible.md)**: Agentless YAML playbooks, hosts inventory lists, handlers, roles, and vault secrets.
* ☸️ **[09. Kubernetes Orchestration](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Notes/09_Kubernetes.md)**: Pod lifecycles, Deployments, services (NodePort/ClusterIP), ConfigMaps, and Secrets.
* 📊 **[10. Monitoring & Logging](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Notes/10_Monitoring_Logging.md)**: Prometheus metric scraping targets, Grafana panel queries, ELK Stack logs, and Loki.
* 🛡️ **[11. Security & DevSecOps](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Notes/11_DevSecOps_Security.md)**: Static code analysis (SonarQube), image scanning (Trivy), and credentials security.

### ❓ Question Guides
* 🎓 **[Top 20 Mastery Questions](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Interview_Prep/Top_20_Mastery_Questions.md)**: Advanced architectural Q&A targets.
* 🚨 **[Top 5 Production Outage Playbooks](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Interview_Prep/Top_5_Production_Scenarios.md)**: Outage response steps for database locks, latency spikes, and pipeline crashes.

---

## 🛠️ Practical Projects
1. **[Project 1: CI/CD Pipeline for MERN Application](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Projects/Project_1_MERN_CICD/README.md)** (Jenkins, Docker, AWS EC2, Nginx)
2. **[Project 2: Kubernetes Monitoring Stack](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Projects/Project_2_K8s_Monitoring/README.md)** (Prometheus & Grafana NodePort exposure in Kubernetes namespaces)
3. **[Project 3: AWS Infrastructure Automation](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Projects/Project_3_AWS_Terraform/main.tf)** (Terraform deploying full VPC, subnets, route tables, security groups, and EC2)
4. **[Project 4: Configuration Management](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Projects/Project_4_Ansible_Config/README.md)** (Ansible playbook automating Nginx configurations and UFW settings)
5. **[Project 5: GitHub Actions CI/CD](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Projects/Project_5_GHA_CICD/README.md)** (GitHub Actions pipeline packaging Node images to registries)

---

## 📝 Consolidated Cheat Sheet

### Systems & Networks
```bash
sudo ss -tulpn              # Inspect active ports and listening PIDs
journalctl -u docker -n 100 # Query docker service event history logs
df -h && free -m            # Check storage partitions and free RAM
nc -zv <host> <port>        # Check if remote port is accepting connections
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

---

## 🎯 Hands-on Graduation Assignment
**Challenge:** Automate the provisioning, configuration, containerization, and monitoring of a web application stack.

1. **Infrastructure Provisioning:** Use Terraform inside `Projects/Project_3_AWS_Terraform` to spin up a custom VPC and EC2 VM on AWS.
2. **Server Configuration:** Use the Ansible playbook inside `Projects/Project_4_Ansible_Config` to automate the configuration of the VM over SSH.
3. **Application Build & Package:** Commit a Node application to GitHub and write a GitHub Actions workflow inside `Projects/Project_5_GHA_CICD` using secrets to build and push the container to Docker Hub.
4. **Monitoring Setup:** SSH to the instance and launch the Prometheus, Grafana, and Node Exporter stack using Docker Compose to trace server health.

---

## 💼 Resume Project
### "Automated Multi-Tier Cloud Deployment and Observability Stack"
* **Description:** "Automated cloud infrastructure provisioning (VPC, public/private subnets, Security Groups, EC2 nodes) on AWS using Terraform. Deployed a multi-container web application stack using Ansible configuration playbooks and GitHub Actions CI/CD pipelines. Configured active cluster monitoring and visualization dashboards using Prometheus Node Exporters and Grafana dashboards, decreasing outage detection times by 40%."
* **Technologies:** Terraform, Ansible, AWS (EC2, VPC, IAM), Docker, GitHub Actions, Prometheus, Grafana.
