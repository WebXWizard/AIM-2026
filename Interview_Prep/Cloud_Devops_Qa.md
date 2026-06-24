# Interview Prep: Core Cloud & DevOps Q&As

This document compiles the most important Docker, Terraform, AWS, and Kubernetes questions asked in DevOps and Cloud Engineering interviews.

---

## 🐳 1. Docker & Containerization

### Q1: What is the difference between an Image and a Container?
- **A**: An Image is a read-only template containing instructions to build a container (like a blueprint). A Container is a running instance of that image, isolated by namespaces and resource-limited by cgroups.

### Q2: Explain what a Multi-Stage build is. What problem does it solve?
- **A**: A multi-stage build uses multiple `FROM` instructions in a single Dockerfile. Developers can compile code in a temporary "build" container containing full SDKs and compilers, then copy only the compiled executable (like a JAR or static build folder) into a lightweight runtime container. This solves the problem of large image sizes and reduces the surface area for security vulnerabilities.

---

## 🏗️ 2. Infrastructure as Code (Terraform)

### Q3: What is the purpose of the state file in Terraform?
- **A**: The state file (`terraform.tfstate`) acts as Terraform's source of truth. It records resource mappings from declarative HCL code to physical resource IDs in the cloud, allowing Terraform to determine what resources to create, modify, or delete on subsequent runs.

### Q4: Explain the difference between `terraform plan` and `terraform apply`.
- **A**:
  - `plan`: Runs dry checks, comparing HCL code against the current state database to output what actions (add, change, destroy) it will execute.
  - `apply`: Executes the plan by calling target cloud provider APIs to provision the infrastructure, updating the state database upon completion.

---

## ☁️ 3. AWS (Amazon Web Services)

### Q5: What is a NAT Gateway? Why is it placed in a public subnet?
- **A**: A NAT (Network Address Translation) Gateway allows EC2 instances in a private subnet to connect outbound to the internet (for software updates) while preventing the internet from initiating inbound connections to them. It must be placed in a public subnet because it requires a public IP address and a route to the Internet Gateway to transmit traffic.

### Q6: What is the difference between horizontal and vertical scaling?
- **A**:
  - **Horizontal Scaling (Scale-out/in)**: Adding or removing more instances of a server (e.g. running 5 EC2 instances instead of 2).
  - **Vertical Scaling (Scale-up/down)**: Upgrading the hardware of a single instance (e.g. upgrading an EC2 from t2.micro to t2.large).

---

## ☸️ 4. Kubernetes (Orchestration)

### Q7: What are the control plane components of Kubernetes?
- **A**:
  - **kube-apiserver**: The front gateway validating and processing cluster instructions.
  - **etcd**: The consistent key-value database holding all cluster state records.
  - **kube-scheduler**: Assigns unscheduled Pods to target Worker Nodes.
  - **kube-controller-manager**: Runs controller loops regulating resource states.

### Q8: What is a Deployment in Kubernetes?
- **A**: A Deployment is a controller resource that manages a set of identical Pods via a ReplicaSet. It implements declarative updates (like rolling updates), horizontal scaling, and self-healing.

### Q9: Explain the difference between ClusterIP, NodePort, and LoadBalancer Service types.
- **A**:
  - **ClusterIP (Default)**: Exposes the service on a private IP internal to the cluster.
  - **NodePort**: Exposes the service on each node’s IP at a static port (30000-32767).
  - **LoadBalancer**: Provisions a cloud load balancer (e.g. AWS ALB) that routes traffic directly to the service.

### Q10: *"Our pods are crashing immediately due to a configuration bug, and we need to rollback to the last stable deployment. How do you do it?"*
- **A**: Run `kubectl rollout undo deployment <deployment-name>`.
