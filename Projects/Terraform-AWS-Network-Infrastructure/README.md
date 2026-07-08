# 🏗️ Terraform AWS Network Infrastructure

A production-grade, highly available multi-AZ network infrastructure provisioned on AWS using Infrastructure as Code (IaC) via Terraform, incorporating state management and locking.

---

## 📐 Network Architecture

This codebase provisions the following topology across two Availability Zones (AZs):

```text
  AWS Region (us-east-1)
  +-----------------------------------------------------------------------------------+
  |  VPC (10.0.0.0/16)                                                                |
  |                                                                                   |
  |  +-------------------------------------+   +-------------------------------------+  |
  |  | Availability Zone A (us-east-1a)    |   | Availability Zone B (us-east-1b)    |  |
  |  |                                     |   |                                     |  |
  |  |  [ Public Subnet 1 ] (10.0.1.0/24)  |   |  [ Public Subnet 2 ] (10.0.2.0/24)  |  |
  |  |  * NAT Gateway 1   (Elastic IP)     |   |  * NAT Gateway 2   (Elastic IP)     |  |
  |  |          │                          |   |          │                          |  |
  |  |          ▼                          |   |          ▼                          |  |
  |  |  [ Private Subnet 1 ] (10.0.10.0/24)|   |  [ Private Subnet 2 ] (10.0.11.0/24)|  |
  |  |  * (App / DB tier hosts)            |   |  * (App / DB tier hosts)            |  |
  |  +-------------------------------------+   +-------------------------------------+  |
  |                                                                                   |
  |  [ Internet Gateway (IGW) ] <──> Connects public subnets to internet egress       |
  +-----------------------------------------------------------------------------------+
```

---

## ⚙️ Resources Provisioned

1. **Virtual Private Cloud (VPC)**: Custom block `10.0.0.0/16` with DNS support and DNS hostnames enabled.
2. **Subnets**:
   - 2x Public Subnets (assigned to `us-east-1a` and `us-east-1b`) mapping public IPs automatically for web-facing load balancers.
   - 2x Private Subnets (assigned to `us-east-1a` and `us-east-1b`) for secure API hosts and databases.
3. **Internet Gateway (IGW)**: Binds the custom VPC to the internet gateway.
4. **NAT Gateways**: Two separate NAT gateways (one per public subnet) providing redundant outbound internet routes for private subnets.
5. **Route Tables**:
   - Public Route Table directing default `0.0.0.0/0` outbound traffic to the Internet Gateway.
   - Two separate Private Route Tables directing outbound traffic to the NAT Gateway in their respective availability zone.

---

## 💻 Operations Commands

Navigate to the directory:
```bash
cd Projects/terraform-aws-network-infrastructure
```

### 1. Initialization
Downloads the required provider plugins and links the remote backend configuration:
```bash
terraform init
```

### 2. Configuration Validation
Performs syntax check on HCL files:
```bash
terraform validate
```

### 3. Resource Execution Dry-run
Review the execution plan showing all resources that will be added, changed, or destroyed:
```bash
terraform plan
```

### 4. Apply Infrastructure Deploy
Provisions the VPC and networking resources live inside your AWS account:
```bash
terraform apply -auto-approve
```

### 5. Destroy Infrastructure Clean up
Tear down the VPC, gateways, and elastic IPs to prevent ongoing AWS billing:
```bash
terraform destroy -auto-approve
```
