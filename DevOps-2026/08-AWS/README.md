# ☁️ Chapter 8: AWS Cloud Architecture & Infrastructure Services

Welcome to Chapter 8 of the **DevOps Master Handbook**. This chapter introduces Amazon Web Services (AWS), detailing public cloud resource models, foundational infrastructure (Compute, Storage, Network), Identity Access Management (IAM), and the AWS Command Line Interface (CLI).

---

## 1. Introduction

**Amazon Web Services (AWS)** is the world's leading cloud computing platform, offering over 200 fully featured services from global data centers. In DevOps, AWS provides the virtualized infrastructure (Virtual Machines, private networks, databases, serverless runtimes) where our applications execute.

---

## 2. Why do we need this?

Rather than provisioning physical servers:
1. **On-Demand Elasticity**: Spin up virtual machines (EC2) or databases in seconds, and terminate them when no longer needed.
2. **Global Reach**: Deploy resources across multiple geographic **Regions** and **Availability Zones (AZs)** to achieve low latency and high availability.
3. **Pay-as-you-go Pricing**: Stop buying expensive physical servers upfront; pay only for the seconds of computing power or gigabytes of storage consumed.
4. **Managed Security**: Outsource physical security and foundational hypervisor maintenance to AWS, allowing engineers to focus on application security.

---

## 3. Problem it solves

Before cloud providers like AWS:
* **High Capital Expense (CapEx)**: Startups and enterprises had to purchase expensive racks, servers, switches, and backup power generators before writing code.
* **Lead Time Bottlenecks**: Procuring, shipping, racking, and configuring server hardware took weeks or months.
* **Over-Provisioning waste**: Companies had to purchase hardware based on peak traffic estimates, leaving servers idle 90% of the time.

AWS solved this by virtualizing hardware resources, turning infrastructure into an **Operational Expense (OpEx)** that can be provisioned programmatically in seconds using APIs.

---

## 4. Real-World Analogy

Think of AWS as the **Metropolitan Power Grid**:
* In the 1800s, factories had to build their own steam engines or coal dynamos to generate electricity (**On-Premises Data Centers**). This required dedicated engineering staff and capital.
* Today, we plug machines into standard wall outlets (**Cloud Computing**):
  * You do not care which power plant generated the electricity, or what turbines they maintain.
  * You pay only for the Kilowatt-hours consumed.
  * If you need more power to run a heavy machine, you plug it in; the grid handles the scale automatically.
* **Compute (EC2)** is like renting electric motors.
* **Storage (S3)** is like renting space in a public warehouse storage locker.
* **Security (IAM)** is like assigning specific keycards to workers, granting access only to certain rooms.

---

## 5. AWS Global Infrastructure Diagrams

### Regions and Availability Zones (AZ)
AWS infrastructure is structured around Regions (geographic locations) containing multiple, isolated Availability Zones (physical data center clusters connected via low-latency fiber).

```text
 AWS Global Infrastructure
 └── US-East-1 Region (N. Virginia)
     ├── Availability Zone A (US-East-1a)
     │   └── Data Center Cluster 01 & 02 (Isolated power, cooling, network)
     ├── Availability Zone B (US-East-1b)
     │   └── Data Center Cluster 03 (Isolated power, cooling, network)
     └── Availability Zone C (US-East-1c)
         └── Data Center Cluster 04 (Isolated power, cooling, network)
```

### Flow Diagram: Three-Tier Secure VPC Architecture
```mermaid
graph TD
    Internet([Public Internet]) --> IGW[Internet Gateway]
    
    subgraph VPC ["AWS Virtual Private Cloud (VPC) - 10.0.0.0/16"]
        IGW --> PublicSubnet["Public Subnet (10.0.1.0/24)"]
        
        subgraph PublicSubnet
            ALB["Application Load Balancer (ALB)"]
            NAT["NAT Gateway"]
        end
        
        ALB --> PrivateSubnet["Private Subnet (10.0.2.0/24)"]
        NAT -.-> PrivateSubnet
        
        subgraph PrivateSubnet
            EC2["App Instance (EC2)"]
        end
        
        EC2 --> DBSubnet["Database Subnet (10.0.3.0/24)"]
        
        subgraph DBSubnet
            RDS["PostgreSQL Cluster (RDS)"]
        end
    end
    
    style VPC fill:#ececff,stroke:#333,stroke-width:2px
    style PublicSubnet fill:#cce5ff,stroke:#333,stroke-width:1px
    style PrivateSubnet fill:#d4edda,stroke:#333,stroke-width:1px
    style DBSubnet fill:#f8d7da,stroke:#333,stroke-width:1px
```

---

## 6. Internal Working

1. **API-Driven Control Plane**: Every action in AWS (spinning up an EC2 instance, creating an S3 bucket, or modifying an IAM user) is fundamentally an **API Request**. When you click a button in the console or run an AWS CLI command, it sends a signed HTTPS request to AWS API Gateway endpoints (e.g. `ec2.us-east-1.amazonaws.com`).
2. **Hypervisor Virtualization**: AWS partitions physical bare-metal servers using high-performance hypervisors (Nitro or Xen). This compiles physical CPU and RAM into virtual slices (vCPUs and vRAM) that are allocated to EC2 instances.
3. **IAM Evaluation Engine**: Before executing any API request, the IAM engine evaluates user policies, resource policies, permission boundaries, and organization SCPs to determine if the requester is authorized.

---

## 7. Core Components & Subsystems

1. **IAM (Identity & Access Management)**: Controls who (users, roles) can access what resources.
2. **EC2 (Elastic Compute Cloud)**: Virtual server instances running various operating systems.
3. **VPC (Virtual Private Cloud)**: Logically isolated virtual network sections inside AWS.
4. **S3 (Simple Storage Service)**: Scalable object storage service, ideal for backups, logs, and static web assets.

---

## 8. Installation & Setup: AWS CLI Bootstrap

To manage AWS resources from your terminal, install the AWS CLI and configure access keys:

1. **Install AWS CLI v2**:
   ```bash
   curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
   sudo apt-get install -y unzip
   unzip awscliv2.zip
   sudo ./aws/install
   ```
2. **Verify Installation**:
   ```bash
   aws --version
   ```
3. **Configure AWS Credentials**:
   Run the interactive configuration setup, pasting your IAM Access Keys and defining default region preferences:
   ```bash
   aws configure
   # Prompts:
   # AWS Access Key ID [None]: AKIAIOSFODNN7EXAMPLE
   # AWS Secret Access Key [None]: wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
   # Default region name [None]: us-east-1
   # Default output format [None]: json
   ```
4. **Verify connection**:
   ```bash
   aws sts get-caller-identity
   # Returns JSON confirming active IAM User, Account ID, and ARN
   ```
