# 🎙️ DevOps Portfolio Project Interview Explainer Guide

This guide is designed to help you explain the two key projects on your resume during technical interviews. It provides a simple-language breakdown of the architectures, the rationale behind design choices, and direct scripts/answers to common interviewer questions.

---

## 🚀 PROJECT 1: Automated MERN Build Workflow

### 1. The 30-Second Elevator Pitch
> *"This project is a multi-tier Task Manager application built on the MERN stack (MongoDB, Express, React, Node.js) containerized using Docker and Docker Compose. I configured an Nginx reverse proxy to route traffic between the React client and Express API on a single host. To automate quality checks, I built a GitHub Actions CI pipeline that automatically validates code quality and runs test Docker builds on every pull request."*

### 2. How it Works in Simple Language
- **Frontend**: A user interface built in React where users can create, update, and delete tasks. It communicates with the backend via API calls. It also monitors connection health, showing a status indicator when the backend goes offline.
- **Backend**: A Node.js server that listens for API requests from the frontend, queries or writes data to MongoDB, and returns JSON data.
- **Database**: A MongoDB instance storing tasks securely using volume mounts to prevent data loss when containers restart.
- **Nginx**: Operates as a single entry gate. Instead of exposing ports 3000 (React) and 5000 (Node.js) directly, Nginx listens on port 80 (HTTP). It forwards requests for the web interface to React, and routes any request starting with `/api` to the Node.js server.
- **GitHub Actions**: Every time you push code, GitHub spins up a temporary virtual machine in the cloud, downloads your code, installs dependencies, and runs Docker image compilation dry-runs. If something breaks, the pipeline fails and alerts you, preventing bad code from hitting production.

### 3. Interviewer Q&As for Project 1

* **Q1: Why did you use an Nginx reverse proxy instead of pointing the React frontend directly to the Node API port?**
  * **Answer**: *"Using a reverse proxy like Nginx simplifies client routing and solves Cross-Origin Resource Sharing (CORS) concerns because the frontend and backend are served from the same domain and port (80). Additionally, Nginx is highly optimized to serve static assets directly, offloading compression work from the Node.js runtime, and acts as an additional layer of security to hide the internal backend port."*
* **Q2: What is a Multi-Stage Dockerfile build, and why is it important in your project?**
  * **Answer**: *"A multi-stage build allows us to use temporary, heavy containers to install build dependencies and compile assets, and then copy only the finalized light assets into a clean runtime image (like Nginx alpine). In this project, it allowed me to shrink the frontend container size from over 800MB to under 30MB, which speeds up container pull times in production and reduces the host security attack surface."*
* **Q3: How does your GitHub Actions pipeline ensure code safety?**
  * **Answer**: *"It triggers automatically on pushes and pull requests to the main branch. It runs code dependency checks and test Docker builds for both the frontend and backend. If a developer introduces a syntax error or compiles broken code, the build step fails in the pipeline, preventing merging to the master branch."*
* **Q4: How did you ensure database persistence in your Docker Compose setup?**
  * **Answer**: *"I mapped a Docker named volume (`mongo-data:/data/db`) in the compose file. This ensures that even if the MongoDB container is stopped, updated, or deleted, the actual database files remain intact on the host storage disk and are automatically reattached when the container boots back up."*

---

## 🏗️ PROJECT 2: Terraform AWS Network Infrastructure

### 1. The 30-Second Elevator Pitch
> *"In this project, I provisioned a highly available, multi-Availability Zone AWS network infrastructure using Terraform Infrastructure as Code. The network contains public subnets for web-facing balancers and private subnets to isolate application servers and databases. To route outbound traffic from private networks securely, I deployed redundant NAT Gateways. I also set up a remote state backend using Amazon S3 and DynamoDB to enable secure state storage and concurrent state locking."*

### 2. How it Works in Simple Language
- **VPC (Virtual Private Cloud)**: A private network sandbox inside AWS dedicated solely to your resources, separated from other AWS users.
- **Public Subnets**: Subnets connected to the Internet Gateway. Any server launched here gets a public IP address and can be accessed directly from the web.
- **Private Subnets**: Isolated subnets with no direct route from the internet. They host critical servers (like database engines) so hackers cannot attempt connection.
- **NAT Gateways**: One-way valves located in public subnets. They allow private databases to securely fetch updates from the internet without allowing external users to initiate inbound connections to them.
- **S3 & DynamoDB Backend**: When you run Terraform, it saves the current layout of your AWS resources in a state file (`.tfstate`). To prevent multiple engineers from modifying the same resources at the same time (which corrupts the state), the file is saved in an S3 bucket and locked in a DynamoDB table while an operation runs.

### 3. Interviewer Q&As for Project 2

* **Q1: Why did you deploy two NAT Gateways in different Availability Zones instead of using just one to save cost?**
  * **Answer**: *"Deploying a single NAT Gateway creates a Single Point of Failure (SPOF). If the Availability Zone containing that single NAT Gateway experiences a network outage, all private subnets across the entire region lose outbound connectivity. Deploying redundant NAT Gateways ensures that each Availability Zone maintains its own independent path to the internet."*
* **Q2: Why is Terraform Remote State locking with S3 and DynamoDB critical when working in a DevOps team?**
  * **Answer**: *"By default, Terraform stores state locally on the engineer's laptop, which prevents team collaboration. By storing the state file in S3, the entire team shares a single source of truth. DynamoDB provides State Locking; when I run `terraform apply`, it creates a lock key in DynamoDB. If another engineer attempts an apply at the same time, Terraform blocks them until my apply finishes, preventing state corruption and resource duplications."*
* **Q3: What is the difference between a Security Group and a Network Access Control List (NACL) in AWS networking?**
  * **Answer**: *"Security Groups act at the instance level (like a host firewall) and are stateful—meaning if you allow inbound port 80, outbound traffic is automatically allowed. NACLs act at the subnet boundary level and are stateless—meaning you must explicitly configure both inbound and outbound traffic rules. Security groups support allow rules only, whereas NACLs support both allow and deny rules."*
* **Q4: How did you calculate subnet CIDR blocks dynamically in your Terraform code?**
  * **Answer**: *"Instead of hardcoding CIDR blocks, I passed a single base VPC CIDR (like `10.0.0.0/16`) and used the built-in `cidrsubnet()` function alongside `count` loops. This automatically divides the base range into equal subnets (like `10.0.1.0/24`) across availability zones, ensuring no IP address ranges overlap."*

---

## 💡 Pro-Tips for the Interview

1. **Use the STAR Method**:
   - **S**ituation: *"We needed to deploy a containerized application to AWS safely and automate verification."*
   - **T**ask: *"My task was to build the VPC network, containerize the application, and configure CI pipelines."*
   - **A**ction: *"I wrote Terraform configurations to provision VPC, Dockerfiles to build light images, and GitHub Actions to automate runs."*
   - **R**esult: *"This reduced manual deployment verification time to zero and standardized environments across local and cloud environments."*
2. **Be Honest About Failures**: If asked about a challenge, tell them about a troubleshooting error you solved (like a container crash loop due to a missing environment variable, or a VPC routing error you fixed by modifying the NAT Gateway association). This proves you have hands-on experience!
