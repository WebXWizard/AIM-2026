# 🎓 Top 20 DevOps Intern Interview Questions

This guide lists the top 20 interview questions asked in DevOps Intern interviews, complete with key definitions, diagrams, and model answers.

---

### Q1: What is DevOps?
* **Model Answer:** DevOps (Development and Operations) is a set of cultural philosophies, practices, and tools that automates and integrates the processes between software development and IT teams. Its goal is to build, test, and release software faster, more reliably, and securely. It bridges the traditional "silo" between developers (who want to push new features) and operations (who want system stability).

---

### Q2: Explain the DevOps Lifecycle.
* **Model Answer:** The lifecycle is continuous and represented by an infinity loop:
  1. **Plan:** Outline features, project requirements, and backlog tracking.
  2. **Code:** Developer writes code and tracks it in Git version control.
  3. **Build:** Compile binaries, download dependencies, and build container images.
  4. **Test:** Automated scripts validate unit, integration, and security checks.
  5. **Release:** Build artifacts are pushed to registries (Docker Hub, Nexus).
  6. **Deploy:** Configuration changes are deployed to target servers/clusters.
  7. **Operate:** Services run in production, managed by teams (scaling, configs).
  8. **Monitor:** Collect metrics, logs, and alerts to find performance bottlenecks.

---

### Q3: What is Linux?
* **Model Answer:** Linux is an open-source, Unix-like operating system kernel created by Linus Torvalds in 1991. Operating systems built on top of this kernel (like Ubuntu, CentOS, RedHat, and Alpine) are called Linux distributions (distros). In DevOps, Linux is the industry-standard operating system for hosting servers, cloud infrastructure, and containers.

---

### Q4: What is a Process?
* **Model Answer:** A process is an active instance of a running program. It is allocated its own virtual address space, memory page tables, file descriptors, and security contexts.
  * In Linux, the first process started by the kernel is `systemd` (PID 1). All other processes are child processes spawned using the `fork()` and `execve()` system calls.

---

### Q5: What is DNS?
* **Model Answer:** DNS (Domain Name System) is the "phonebook of the internet." It translates human-friendly domain names (e.g., `google.com`) into computer-routable IP addresses (e.g., `142.250.190.46`). It operates over port 53 (usually UDP for speed, TCP for zone transfers).

---

### Q6: TCP vs UDP?
* **Model Answer:**
  * **TCP (Transmission Control Protocol):** Connection-oriented. It performs a 3-way handshake (SYN, SYN-ACK, ACK) to establish a reliable stream, guarantees packet delivery, error-checks data, and preserves packet order. (Used in: HTTP/HTTPS, SSH, FTP, Database transactions).
  * **UDP (User Datagram Protocol):** Connectionless. It fire-and-forgets packets immediately without handshakes or delivery validations. It is fast but unreliable. (Used in: Video streaming, gaming, VOIP, DNS queries).

---

### Q7: What is Git?
* **Model Answer:** Git is a free, open-source **distributed version control system** designed to track changes in files across a timeline. Because it is distributed, every developer has a complete clone of the entire repository history locally.

---

### Q8: Git vs GitHub?
* **Model Answer:**
  * **Git:** A command-line software utility tool installed locally on your computer to track file changes and manage commits.
  * **GitHub:** A cloud-based web service platform hosting Git repositories, providing collaboration features like Pull Requests, Branch Protection, Issue boards, and GitHub Actions (CI/CD).

---

### Q9: What is Docker?
* **Model Answer:** Docker is an open-source containerization platform that allows developers to package applications and their dependencies into lightweight, standalone units called **containers**. It solves the "works on my machine" problem by standardizing the runtime environment.

---

### Q10: VM vs Container?
* **Model Answer:**
  * **Virtual Machine (VM):** Requires a physical server running a Hypervisor (e.g. ESXi, VirtualBox). Each VM contains a full guest operating system, virtual kernel, and libraries, taking minutes to boot and consuming gigabytes of memory.
  * **Container:** Shares the Host OS kernel. It isolates processes in user-space using kernel namespaces and control groups (cgroups), booting in seconds and consuming megabytes of memory.

---

### Q11: What is CI/CD?
* **Model Answer:**
  * **Continuous Integration (CI):** The practice of automating the integration of code changes from multiple contributors into a single repository. Automated tests run on every commit.
  * **Continuous Deployment/Delivery (CD):** Continuous Delivery ensures code is automatically built and staged for release, needing manual click-to-deploy approval. Continuous Deployment deploys every passing change directly to production automatically.

---

### Q12: What is Jenkins?
* **Model Answer:** Jenkins is a self-hosted open-source automation server. It orchestrates CI/CD workflows using pipelines defined in a `Jenkinsfile` (using Groovy scripting). It is highly customizable via thousands of community plugins.

---

### Q13: What is AWS EC2?
* **Model Answer:** AWS EC2 (Elastic Compute Cloud) provides secure, resizable compute capacity (Virtual Machines) in the cloud. You can customize instance sizing (vCPUs, RAM), attach network interfaces, and assign Security Group firewall settings.

---

### Q14: What is S3?
* **Model Answer:** AWS S3 (Simple Storage Service) is an **object storage service** offering scalability, data availability, security, and performance. Unlike block storage (EBS) attached to a server, S3 stores flat files (images, backups, static websites) using unique key URIs.

---

### Q15: What is IAM?
* **Model Answer:** AWS IAM (Identity and Access Management) is a service that controls user authentication (who can log in) and authorization (what permissions they have) to AWS services. It uses Policies (JSON permissions), Users, Groups, and Roles.

---

### Q16: What is Terraform?
* **Model Answer:** Terraform is an open-source **Infrastructure as Code (IaC)** tool created by HashiCorp. It allows developers to define cloud and on-premise infrastructure using a human-readable configuration language (HCL) and tracks the infrastructure state in a `.tfstate` file.

---

### Q17: What is Kubernetes?
* **Model Answer:** Kubernetes (K8s) is an open-source container orchestration engine designed for automating the deployment, scaling, load balancing, self-healing, and management of containerized applications.

---

### Q18: What is a Pod?
* **Model Answer:** A Pod is the smallest, most basic deployable unit in Kubernetes. A Pod represents a single running process in your cluster and can host one or more containers (e.g., an application container and a helper sidecar container) sharing the same network IP, port space, and volumes.

---

### Q19: What is Monitoring?
* **Model Answer:** Monitoring is the process of collecting, analyzing, and alerting on logs, metrics, and traces from systems and applications. It ensures infrastructure health, detects errors before users notice them, and helps troubleshoot outages. Common tools include Prometheus (metrics), Grafana (dashboards), and ELK Stack (logs).

---

### Q20: Explain a project you have worked on.
* **Model Answer (Template for Interns):**
  * "I worked on containerizing and automating a 3-tier web application. I wrote a multi-stage Dockerfile to compile and package the frontend and backend microservices, which reduced image sizes by 50%. Next, I built a GitHub Actions CI/CD pipeline that triggered on push to `main`. The pipeline automatically ran unit tests, built the Docker images, and pushed them to Docker Hub. Finally, I deployed these containers on an AWS EC2 instance, configuring Security Groups to allow public access on port 80/443 and limiting SSH access to my own IP address. I also used Docker Compose to spin up a Redis cache instance alongside the main application."
