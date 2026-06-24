# 🚀 Automated MERN Build Workflow

A full-fledged, production-ready DevOps portfolio project implementing a multi-tier containerized MERN application served behind an Nginx reverse proxy on AWS infrastructure provisioned via Terraform IaC, with continuous integration automated by GitHub Actions.

---

## 📐 Architecture Overview

Here is the application routing and infrastructure hosting layout:

```text
  DEVELOPER PUSH
         │
         ▼ (GitHub Actions CI Run)
  [ GitHub Repository ]
         │
         ▼ (Provision via Terraform)
  AWS VPC (10.0.0.0/16)
  +---------------------------------------------------------------------+
  |  Public Subnet (10.0.1.0/24)                                        |
  |                                                                     |
  |  +---------------------------------------------------------------+  |
  |  | Elastic Public IP                                             |  |
  |  |                                                               |  |
  |  |  +--------------------+                                       |  |
  |  |  |  [ Nginx Proxy ]   | (Port 80 Inbound)                     |  |
  |  |  +---------┬----------+                                       |  |
  |  |            │                                                  |  |
  |  |            ├───────────────────────┐                          |  |
  |  |            ▼ (Proxy requests)      ▼ (Proxy /api)             |  |
  |  |  +--------------------+  +--------------------+               |  |
  |  |  | [ React Frontend ] |  | [ Node Backend ]   |               |  |
  |  |  | (Static serving)   |  | (Express Server)   |               |  |
  |  |  +--------------------+  +---------┬----------+               |  |
  |  |                                    │                          |  |
  |  |                                    ▼                          |  |
  |  |                          +--------------------+               |  |
  |  |                          | [ MongoDB Database]|               |  |
  |  |                          | (Persistent Volume)|               |  |
  |  |                          +--------------------+               |  |
  |  +---------------------------------------------------------------+  |
  +---------------------------------------------------------------------+
```

---

## 🛠️ Tech Stack & Components

1. **Frontend**: React (Vite-based) SPA dashboard with a custom glassmorphic theme and connection health alerts.
2. **Backend**: Node.js Express server connecting to MongoDB exposing CRUD API routes.
3. **Database**: MongoDB container instance with persistent volume mounts.
4. **Proxy**: Nginx reverse proxy routing root `/` traffic to frontend container and `/api/*` traffic to backend container.
5. **Infrastructure**: AWS VPC, Internet Gateway, Public Subnets, Security Groups, and EC2 instance provisioned dynamically via Terraform.
6. **Automation**: GitHub Actions workflow validating code compilation and testing Docker builds.

---

## 💻 Local Development Setup

Run the entire stack locally with a single command using Docker Compose:

```bash
# 1. Clone your repository
git clone <your-repo-url>
cd automated-mern-build-workflow

# 2. Build and run containers
docker compose up --build
```
Once initialized:
* Access the task dashboard at: `http://localhost`
* Test backend API health check directly at: `http://localhost/api/health`

---

## 🏗️ Terraform Infrastructure Commands

All Terraform infrastructure configurations are located inside the `terraform/` directory.

### Prerequisites:
1. Install [Terraform CLI](https://developer.hashicorp.com/terraform/downloads).
2. Configure AWS CLI credentials (`aws configure`).

### Workflow Steps:

#### 1. Initialize Working Directory:
Downloads the required AWS provider plugin and configures backend locks.
```bash
cd terraform
terraform init
```

#### 2. Plan Infrastructure (Dry Run):
Inspects configurations and lists the AWS resources that will be created without making changes.
```bash
terraform plan
```

#### 3. Apply changes (Deploy):
Provisions the VPC, security groups, subnets, and EC2 instance in your AWS account.
```bash
terraform apply -auto-approve
```
*Take note of the output `public_ip` showing your live EC2 endpoint.*

#### 4. Destroy Infrastructure (Clean up):
Deletes all created resources in AWS to prevent unwanted charges.
```bash
terraform destroy -auto-approve
```

---

## 🔄 CI/CD Pipeline

The GitHub Actions pipeline is declared in `.github/workflows/ci.yml`. It triggers automatically on any `push` or `pull_request` to:
1. Checkout target codebase.
2. Setup Node environment caching package locks.
3. Install dependencies and run validations on frontend and backend projects.
4. Test-build frontend and backend Dockerfiles inside virtual runner shells to guarantee deployment packages compile cleanly.
