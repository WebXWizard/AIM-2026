# ⚡ DevOps One-Shot Interview Revision Guide

This is your ultimate, high-speed revision sheet. Read this right before your interviews to refresh your memory on architectures, core differences, critical commands, and debugging scenarios across all 11 modules.

---

## 🐧 1. Linux Core

### Core Concepts:
- **Ring Architecture**: Kernel space runs in **Ring 0** (unrestricted hardware access). User applications run in **Ring 3** (restricted access; must make **System Calls** to communicate with the kernel).
- **Process ID 1**: The first user-space process spawned is **systemd** (or **init**).
- **Process States**: **R** (Running/Runnable), **S** (Interruptible Sleep), **D** (Uninterruptible Sleep - waiting for disk/network I/O), **T** (Stopped), **Z** (Zombie - process is dead but parent has not read its exit status code).
- **Hard Link vs. Soft Link**: Hard link shares the exact same **inode** (pointer to physical blocks). Soft link is a text file pointing to a path (breaks if the original file is deleted).
- **SUID vs. Sticky Bit**: **SUID** runs the file with owner permissions (e.g., root). **Sticky Bit** (mode `+t`) on directories ensures only the file owner or root can delete files inside.

### Essential Commands:
- `ss -tulpn`: List all active listening TCP/UDP ports and their process IDs.
- `ps aux | grep <name>`: Find running processes by name.
- `kill -9 <PID>`: Send SIGKILL to force terminate a process.
- `df -i`: Check system Inode usage (if full, you cannot create files even with free storage).
- `chmod 755 <file>`: Give rwx to owner, r-x to group, r-x to others.
- `chown root:ubuntu <file>`: Change owner to root and group to ubuntu.

---

## 🌐 2. Networking & Nginx

### Core Concepts:
- **OSI vs. TCP/IP**: OSI has 7 layers. TCP/IP has 4 layers. Routing happens at the **Network Layer** (IP). Switching and MAC address checks happen at the **Data Link Layer**.
- **TCP vs. UDP**: TCP is connection-oriented, guarantees packet delivery via sequence numbers and SYN/ACK handshakes. UDP is connectionless and fast, with no delivery guarantees.
- **TCP 3-Way Handshake**: `SYN` (Client) ──> `SYN-ACK` (Server) ──> `ACK` (Client).
- **Nginx Reverse Proxy**: Receives external user traffic (usually on port 80/443) and forwards it to internal services (e.g., Node.js API on port 5000) using `proxy_pass`.
- **SSL Termination**: Decrypting HTTPS traffic at the reverse proxy (Nginx) and forwarding unencrypted HTTP traffic to internal networks, offloading CPU-intensive cryptography.

### Essential Commands:
- `dig <domain> A`: Retrieve IPv4 address records for a domain.
- `traceroute <host>`: Trace the route hops and identify where network drops occur.
- `tcpdump -i any port 80 -n`: Capture raw packets passing through port 80 in real-time.
- `nginx -t`: Test Nginx configuration file syntax.
- `systemctl reload nginx`: Apply Nginx configuration updates with zero downtime.

---

## 🐙 3. Git & GitHub

### Core Concepts:
- **3-Tree Architecture**: **Working Directory** (local edits) ──(add)──> **Staging Area/Index** (staged) ──(commit)──> **Local Repository** (HEAD).
- **Merge vs. Rebase**: **Merge** creates a merge commit, keeping the exact chronological timeline (preserves history, graph is complex). **Rebase** moves your commits on top of the target branch (rewrites history, graph is linear).
- **Reset vs. Revert**: `git reset` moves the branch pointer back (deletes commits). `git revert` creates a new commit that applies opposite changes (safe for public branches).

### Essential Commands:
- `git reflog`: View the history of local references and HEAD pointer movements (used to recover deleted commits or branches).
- `git stash / git stash pop`: Temporarily save uncommitted changes and restore them later.
- `git commit --amend -m "msg"`: Modify the last commit message.
- `git rm --cached <file>`: Stop tracking a file without deleting it from the local disk.

---

## 🐳 4. Docker & Containerization

### Core Concepts:
- **Container vs. VM**: VMs virtualize physical hardware (hypervisor + Guest OS). Containers virtualize the host OS kernel. Containers share the host kernel while using **namespaces** to isolate environments and **cgroups** to limit resources.
- **Namespaces**: Isolates what a process can *see* (`pid` for processes, `net` for network, `mnt` for filesystems).
- **Control Groups (cgroups)**: Restricts what resources a process can *use* (CPU, Memory limits).
- **Dockerfile Best Practices**: Use multi-stage builds to keep production images tiny. Put instructions that change frequently (like `COPY . .`) at the bottom of the Dockerfile to preserve layer cache.

### Essential Commands:
- `docker build -t <name> .`: Build an image from a Dockerfile.
- `docker run -d -p 80:80 <image>`: Run a container in the background with port mapping.
- `docker exec -it <container> sh`: Open an interactive terminal shell inside a running container.
- `docker compose up -d`: Create, link, and run all services declared in `docker-compose.yml` in the background.
- `docker system prune -a --volumes`: Delete all stopped containers, unused networks, and dangling image volumes.

---

## ☁️ 5. AWS Cloud Infrastructure

### Core Concepts:
- **Security Groups vs. NACLs**: SGs are **stateful** firewalls applied at the instance level (allow rules only). NACLs are **stateless** firewalls applied at the subnet level (require explicit inbound and outbound allow/deny rules).
- **NAT Gateway**: Placed in a public subnet to allow private subnet instances to connect outbound to the internet, while blocking the internet from connecting inbound to them.
- **S3 Tiers**: **Standard** (frequent access), **IA** (infrequent access), **Glacier** (long-term archive backups).
- **GP2 vs. GP3 EBS**: GP2 ties IOPS directly to volume size. GP3 decouples size and IOPS, allowing you to provision speed independently.

---

## 🏗️ 6. Terraform (IaC)

### Core Concepts:
- **Declarative IaC**: You declare the desired state in HCL, and Terraform determines what API calls to run to make the cloud provider match that state.
- **State File**: Matches your code definitions to physical IDs in the cloud. Host it remotely inside an S3 bucket with **DynamoDB state locking** to prevent concurrent execution conflicts.
- **Variable Precedence**: Environment variables < `terraform.tfvars` < `*.auto.tfvars` < CLI `-var` flags (highest).

### Essential Commands:
- `terraform init`: Initialize workspace and download provider plugins.
- `terraform plan`: Run a dry-run check comparing code against state.
- `terraform apply -auto-approve`: Execute changes to provision resources.
- `terraform destroy -auto-approve`: Terminate all resources tracked in the state file.
- `terraform force-unlock <lock-id>`: Force unlock state if a run crashed.

---

## 🔄 7. CI/CD Pipelines

### Core Concepts:
- **Continuous Integration (CI)**: Automating code testing and packaging on every merge.
- **Continuous Delivery (CD)**: Automating deployment preparation.
- **Continuous Deployment (CD)**: Automatically releasing code directly to production hosts without manual approval.
- **GitHub Actions vs. Jenkins**: GitHub Actions is event-driven, cloud-managed, and declared in YAML. Jenkins is master-agent based, self-hosted, and declared in Groovy script.

---

## ☸️ 8. Kubernetes (K8s)

### Core Concepts:
- **Control Plane**: **APIServer** (validates requests), **etcd** (cluster state database), **Scheduler** (assigns nodes to pods), **Controller Manager** (manages loop checks).
- **Worker Node**: **Kubelet** (ensures pods are running as declared), **Kube-Proxy** (manages IP networking rules), **CRI** (Container Runtime).
- **Pod**: Smallest deployable unit, hosting one or more container instances sharing network IP and volumes.
- **Service Types**: **ClusterIP** (internal access), **NodePort** (exposes static port on each node IP), **LoadBalancer** (provisions cloud load balancer).
- **Ingress**: Reverse proxy routing external HTTP/S traffic to internal cluster services based on URL paths.
- **Liveness vs. Readiness**: Liveness checks if the pod container is alive (restarts if fails). Readiness checks if the container is ready to accept traffic (removes from load balancer if fails).

### Essential Commands:
- `kubectl get pods -A`: List all running pods in all namespaces.
- `kubectl describe pod <name>`: Show detailed logs and events (essential for debugging `Pending` or `CrashLoop` states).
- `kubectl logs <pod_name>`: View stdout logs.
- `kubectl rollout undo deployment/<name>`: Roll back deployment to the previous stable revision.

---

## 📦 9. Helm & Ansible

### Core Concepts:
- **Helm**: Kubernetes package manager. Parameterizes YAML manifests into templates using a `values.yaml` configuration override file.
- **Ansible**: Agentless configuration management tool. Connects over SSH. It is **idempotent** (only executes tasks if the host state deviates from the playbook declaration).

### Essential Commands:
- `helm install <name> ./chart`: Deploy a chart package.
- `helm rollback <name> <rev>`: Roll back a release.
- `ansible-playbook -i <inventory_file> <playbook.yml>`: Run a playbook.

---

## 📊 10. Monitoring & Observability

### Core Concepts:
- **Prometheus**: Time-series database. Uses a **pull model** to scrape metrics from targets via HTTP `/metrics` endpoints.
- **Grafana**: Dashboard interface that connects to databases like Prometheus to visualize charts.
- **Observability's 4 Golden Signals**: **Latency**, **Traffic**, **Errors**, and **Saturation** (resource utilization).

---

## 🔄 11. GitOps (ArgoCD)

### Core Concepts:
- **Pull-Based CD**: ArgoCD runs inside Kubernetes, continually comparing the desired Git configuration state against the cluster running state.
- **Self-Healing**: Automatically overwrites manual cluster edits using the configuration declared in Git.
- **Pruning**: Automatically deletes resources in the cluster if they are deleted in Git.
