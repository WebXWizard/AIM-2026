# 🎓 Top 20 DevOps Engineer (6-Month Experience) Interview Questions

This document compiles the top 20 questions asked in interviews for DevOps Engineers with 6 months of experience.

---

### 1. What is DevOps and why do companies adopt it?
* **Answer:** DevOps is a culture, methodology, and set of tools that combines Software Development (Dev) and IT Operations (Ops). It automates and integrates code integration, building, testing, security, and deployment. Companies adopt it to release updates faster, reduce deployment failure rates, establish automated rollbacks, and align development features with environment stability.

### 2. Explain the phases of the DevOps Lifecycle.
* **Answer:** The lifecycle is continuous, represented by an infinity loop:
  1. **Plan:** Requirements gathering and issue tracking.
  2. **Code:** Source code creation and version control (Git).
  3. **Build:** Compiling code, pulling packages, and building Docker container images.
  4. **Test:** Running automated checks (unit, integration, and security scans).
  5. **Release:** Pushing verified build objects to registries (e.g. Docker Hub, Nexus).
  6. **Deploy:** Provisioning and running application layers on servers.
  7. **Operate:** Configuration management, routing, and scaling.
  8. **Monitor:** Active logging, metric tracking, and alert triggers (Prometheus, Grafana).

### 3. What is Linux and why is it preferred for server environments?
* **Answer:** Linux is an open-source, Unix-like operating system kernel. It is preferred for servers because it is stable, secure, resource-efficient (runs headless without GUI overhead), highly customizable, and easily automated using shell scripting languages (Bash/sh).

### 4. What is a Process in Linux and how is it managed?
* **Answer:** A process is an active instance of a running program. It is managed by the OS kernel, which assigns a unique Process ID (PID) and allocates memory pages. Management commands include `ps aux` to list processes, `top`/`htop` to monitor execution resource usage, and `kill` signals (e.g., SIGTERM 15 for graceful termination, SIGKILL 9 for force stops).

### 5. How does DNS resolution work?
* **Answer:** DNS (Domain Name System) translates host domain names (like `google.com`) into IP addresses. When a user requests a URL:
  1. Local system checks cache.
  2. Resolver queries root nameservers (`.`).
  3. Resolver queries TLD nameservers (like `.com`).
  4. Resolver queries authoritative nameservers to fetch the IP records, which are returned and cached locally.

### 6. Explain the differences between TCP and UDP.
* **Answer:**
  * **TCP (Transmission Control Protocol):** Connection-oriented. It uses a 3-way handshake to establish a reliable connection. It guarantees packet delivery, error correction, and packet ordering. (Used in: HTTP, SSH, Database connections).
  * **UDP (User Datagram Protocol):** Connectionless. It sends packets directly to the destination without handshakes or delivery checks, making it fast but unreliable. (Used in: DNS query traffic, video streaming, VoIP).

### 7. What is Git and why is it called a "distributed" version control system?
* **Answer:** Git is a tool to track code changes. It is "distributed" because every developer clones a complete copy of the repository's history, commit logs, and branches locally on their machine, rather than relying on a single central server.

### 8. Explain the difference between Git Merge and Git Rebase.
* **Answer:**
  * **Git Merge:** Combines commits from one branch into the target branch via a special "merge commit," preserving the complete chronological history of both branches.
  * **Git Rebase:** Moves the base of your feature branch commits to the tip of the target branch, rewriting history. It creates a clean, linear commit timeline, but should never be used on shared remote branches.

### 9. What is Docker and what problem does it solve?
* **Answer:** Docker is a containerization platform. It packages code and dependencies into portable images that run in isolated user-space containers on the host OS kernel. It solves the "works on my machine" problem by ensuring applications run identically across development, staging, and production.

### 10. Virtual Machine vs Container?
* **Answer:**
  * **VM:** Runs on a Hypervisor. Each VM contains a complete Guest OS, virtual drivers, and applications, consuming gigabytes of memory and taking minutes to boot.
  * **Container:** Shares the Host OS kernel. It uses kernel namespaces and cgroups to isolate user-space processes, booting in seconds and consuming megabytes of memory.

### 11. What is CI/CD and what are the main benefits?
* **Answer:** CI/CD automates code integration (build, test) and continuous deployment/delivery (staging, production releases). It provides rapid feedback loops to developers, reduces manual deployment steps, prevents regressions, and accelerates time-to-market.

### 12. Explain Jenkins Architecture.
* **Answer:** Jenkins operates on a **Controller-Agent** model. The **Controller (Master)** hosts the web dashboard, manages job configurations, stores build history, and coordinates task scheduling. **Agents (Workers)** are separate virtual machines or containers running lightweight executors that carry out the actual build steps.

### 13. What is AWS EC2 and what are its key compute options?
* **Answer:** AWS EC2 provides resizable virtual servers (instances) in the cloud. Compute options include **On-Demand** (pay-as-you-go), **Reserved Instances** (discount for committing to 1-3 years), and **Spot Instances** (spare AWS compute at up to 90% discount, but subject to termination with 2 minutes' notice).

### 14. What is the difference between AWS EBS and AWS S3?
* **Answer:**
  * **EBS (Elastic Block Store):** High-performance block storage attached directly to a single EC2 instance (functions like a local hard drive). Ideal for OS boot drives and database storage.
  * **S3 (Simple Storage Service):** Globally accessible, scalable object storage managed via APIs. Ideal for backups, logs, static files, and assets.

### 15. What is AWS IAM and how does it secure resources?
* **Answer:** IAM controls authentication and authorization. It secures resources using **Users** (entities with login credentials), **Groups** (collections of users inheriting permissions), and **Roles** (temporary credentials assumed by services or users). Permissions are defined in declarative JSON **Policies**.

### 16. What is Terraform and why do companies use it?
* **Answer:** Terraform is an open-source Infrastructure as Code (IaC) tool. It uses HCL configuration files to define, provision, and version cloud infrastructure resources. Companies use it to automate provisioning, eliminate environment drift, and track state changes in `.tfstate` files.

### 17. What is Kubernetes and how does it orchestrate containers?
* **Answer:** Kubernetes is an open-source container orchestration engine. It automates container deployment, scaling, health monitoring, and network routing. It groups containers into Pods, monitors target replica states, restarts failed containers, and load balances traffic.

### 18. What is a Pod in Kubernetes?
* **Answer:** A Pod is the smallest, basic deployable unit in Kubernetes. It represents a single running process in the cluster and can host one or more containers (e.g., an app container and a sidecar logging helper) that share network namespaces (IP address, port range), storage volumes, and lifecycle configs.

### 19. What is Monitoring and why is it critical in production?
* **Answer:** Monitoring is the collection, analysis, and alerting of system health metrics, log files, and request traces. It is critical to proactively detect outages, analyze performance bottlenecks, and resolve service issues before they impact customers.

### 20. Explain a project you worked on.
* **Answer:** "I implemented a containerized application deployment on AWS using Terraform and GitHub Actions. First, I used Terraform to provision a secure VPC network containing public and private subnets, security group firewalls, and an EC2 instance. Next, I containerized a Node.js API using a multi-stage Dockerfile to keep the final image size minimal. I then built a GitHub Actions pipeline that triggered on push to `main`, ran automated unit tests, compiled the Docker image, and pushed it to Docker Hub. Finally, the pipeline deployed the container onto the EC2 instance and configured a Prometheus/Grafana stack to monitor CPU, memory, and application port connections."
