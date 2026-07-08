# ☁️ Phase 6: AWS Cloud Administration (Days 21–27)

This phase covers Amazon Web Services (AWS) identity access management, cloud networking, storage volumes, compute clustering, and container container registers.

---

## 🏗️ AWS Network Architecture (VPC)

A Virtual Private Cloud (VPC) is a logically isolated virtual network that you define within the AWS cloud.

### Custom VPC Architecture
```mermaid
graph TD
    Internet["Public Internet"] <--> IGW["Internet Gateway (IGW)"]
    subgraph VPC ["AWS VPC (10.0.0.0/16)"]
        IGW <--> RT_Pub["Public Route Table"]
        
        subgraph Sub_Pub ["Public Subnet (10.0.1.0/24)"]
            RT_Pub <--> EC2_Pub["EC2 Web Instance (Public IP)"]
            EC2_Pub <--> NAT["NAT Gateway"]
        end

        subgraph Sub_Priv ["Private Subnet (10.0.2.0/24)"]
            NAT <--> RT_Priv["Private Route Table"]
            RT_Priv <--> EC2_Priv["EC2 App Instance (No Public IP)"]
        end
    end
    
    style Internet fill:#aec7e8,stroke:#333,stroke-width:2px
    style IGW fill:#ffbb78,stroke:#333,stroke-width:2px
    style Sub_Pub fill:#c7c7c7,stroke:#333,stroke-width:1px
    style Sub_Priv fill:#e377c2,stroke:#333,stroke-width:1px
```

* **Internet Gateway (IGW)**: Allows resource communication between the VPC and the public internet.
* **NAT Gateway**: Allows instances in a private subnet to initiate outbound requests (e.g. software updates) while blocking direct inbound connections from the internet.
* **Public Subnet**: Subnet whose route table points to an IGW.
* **Private Subnet**: Subnet whose route table points to a NAT Gateway or has no outbound route.

---

## 🔐 IAM (Identity & Access Management)

IAM governs authentication and authorization of identities requesting AWS resources.

```text
       ┌─────────── [ IAM Principal (User / Role) ] ───────────┐
       │                                                       │
(Explicit Deny?)                                        (Explicit Allow?)
  ├── Yes ──> [ Access Blocked ]                           ├── Yes ──> [ Access Granted ]
  └── No ───> Next Check                                  └── No ───> [ Implicit Deny ]
```

* **IAM Users**: Physical people who access the console or run commands.
* **IAM Groups**: Collections of users. You apply permissions to the group, and all users inside inherit them.
* **IAM Roles**: Identities granted temporary credentials to access resources (e.g., granting an EC2 instance permissions to read from S3 without hardcoding API keys on the server).
* **IAM Policies**: JSON files that define permissions:
  ```json
  {
    "Version": "2012-10-17",
    "Statement": [
      {
        "Effect": "Allow",
        "Action": "s3:GetObject",
        "Resource": "arn:aws:s3:::my-secure-bucket/*"
      }
    ]
  }
  ```

---

## 💾 Storage: EBS vs. S3

| Feature | Elastic Block Store (EBS) | Simple Storage Service (S3) |
| :--- | :--- | :--- |
| **Storage Type** | Block storage (equivalent to a virtual hard drive). | Object storage (flat key-value namespace). |
| **Mounting** | Must be attached to a single EC2 instance (same Availability Zone). | Accessible globally via HTTP/HTTPS API endpoints. |
| **Performance** | Low latency, high IOPS (ideal for active databases). | High throughput, higher latency (ideal for files, backups, assets). |
| **Capacity** | Fixed capacity allocated on creation. | Infinite, pay-per-byte auto-scaling capacity. |

---

## ⚡ Compute: EC2 Auto Scaling & ELB

Auto Scaling Groups (ASG) ensure you have the correct number of EC2 instances running to handle application traffic loads.

```mermaid
graph TD
    ALB["Elastic Load Balancer (ALB)"] -->|Distributes Traffic| EC2_1["EC2 Instance 1"]
    ALB -->|Distributes Traffic| EC2_2["EC2 Instance 2"]
    
    CPU_Metric["CloudWatch: CPU > 80%"] -->|Triggers Alert| ScaleOut["ASG Scale Out"]
    ScaleOut -->|Creates| EC2_3["EC2 Instance 3"]
    EC2_3 -->|Registers with| ALB
```

---

## 🐞 AWS Troubleshooting Guide

### 1. EC2 Instance is Unreachable via SSH
**Symptom**: `ssh: connect to host <ip> port 22: Connection timed out`
```text
Fix Steps:
1. Verify the EC2 instance has a Public IP address.
2. Check the Security Group associated with the instance. Ensure there is an Inbound Rule allowing TCP port 22 from your public IP.
3. Check the VPC Route Table. Ensure there is a default route (0.0.0.0/0) pointing to the Internet Gateway (IGW).
4. Verify the Network ACL (NACL) for the subnet is not blocking inbound port 22 or outbound ephemeral ports (1024-65535).
```

### 2. IAM Access Denied executing AWS CLI
**Symptom**: `An error occurred (AccessDenied) when calling the ListBuckets operation.`
```bash
# 1. Identify which IAM identity is active:
aws sts get-caller-identity

# 2. Verify that the IAM User/Role has the appropriate policy attached (e.g. S3:ListAllMyBuckets).
# 3. Check for Service Control Policies (SCPs) in AWS Organizations that might override permissions.
```
