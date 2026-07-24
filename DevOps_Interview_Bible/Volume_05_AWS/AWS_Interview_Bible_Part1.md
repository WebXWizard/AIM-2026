# 📘 DevOps Interview Bible - Volume 5: AWS (Part 1: Q1 to Q70)

> **Domain:** AWS Global Infrastructure, IAM, Security, EC2 Compute, EBS/EFS Storage, Auto Scaling & Load Balancing  
> **Target Audience:** Junior to Lead DevOps / Cloud Engineers / SREs  
> **Contents:** Questions 1 - 70

---

## 📑 Table of Contents (Part 1)
- [Section 1: AWS Global Infrastructure & Core Concepts (Q1 - Q10)](#section-1-aws-global-infrastructure--core-concepts-q1---q10)
- [Section 2: AWS IAM & Cloud Security (Q11 - Q28)](#section-2-aws-iam--cloud-security-q11---q28)
- [Section 3: EC2 (Elastic Compute Cloud) Deep Dive (Q29 - Q45)](#section-3-ec2-elastic-compute-cloud-deep-dive-q29---q45)
- [Section 4: EBS, EFS & Instance Store (Q46 - Q55)](#section-4-ebs-efs--instance-store-q46---q55)
- [Section 5: Elastic Load Balancing (ELB) & Auto Scaling (Q56 - Q70)](#section-5-elastic-load-balancing-elb--auto-scaling-q56---q70)

---

## Section 1: AWS Global Infrastructure & Core Concepts (Q1 - Q10)

### Q1: Explain AWS Regions, Availability Zones (AZs), and Edge Locations.
**Answer:**

```text
[ AWS Global Infrastructure ]
    └── Regions (e.g. us-east-1)
          ├── Availability Zone A (Isolated Datacenter)
          ├── Availability Zone B (Isolated Datacenter)
          └── Availability Zone C (Isolated Datacenter)
```

* **AWS Region:** A physical geographic location in the world containing multiple isolated Availability Zones (e.g., `us-east-1` N. Virginia, `ap-south-1` Mumbai).
* **Availability Zone (AZ):** One or more discrete data centers with independent power, cooling, and networking within a Region, connected via ultra-low latency fiber.
* **Edge Location:** Global POP (Point of Presence) data centers used by AWS CloudFront CDN and Route 53 to cache content close to end users worldwide.

---

### Q2: What is the AWS Shared Responsibility Model?
**Answer:**

```text
+-----------------------------------------------------------------+
|               CUSTOMER RESPONSIBILITY ("Security IN the Cloud")  |
|  - Customer Data & IAM Permissions                              |
|  - OS Configuration, Security Patches & Firewalls (SGs)         |
|  - Network Traffic Protection & Application Security            |
+-----------------------------------------------------------------+
|                  AWS RESPONSIBILITY ("Security OF the Cloud")    |
|  - Hardware, Physical Data Center Security                      |
|  - Virtualization Infrastructure (Hypervisors)                  |
|  - Edge Locations, Managed Service Infrastructure               |
+-----------------------------------------------------------------+
```

---

### Q3: What is the AWS Well-Architected Framework (6 Pillars)?
**Answer:**
1. **Operational Excellence:** Automate changes, execute operations as code.
2. **Security:** Implement least privilege, encrypt data in transit and at rest.
3. **Reliability:** Auto-heal failures, test recovery procedures.
4. **Performance Efficiency:** Use serverless and cloud-native services.
5. **Cost Optimization:** Pay only for what you use, stop idle resources.
6. **Sustainability:** Minimize environmental footprint of cloud workloads.

---

### Q4: Explain High Availability (HA), Fault Tolerance (FT), and Disaster Recovery (DR).
**Answer:**
* **High Availability:** Designing systems to remain operational with minimal downtime (e.g. multi-AZ deployment).
* **Fault Tolerance:** System continues operating **with ZERO downtime** even when a component completely dies (e.g. redundant active-active load balancers).
* **Disaster Recovery:** Strategies to restore systems after catastrophic regional events (RPO and RTO metrics).

---

### Q5: What is RPO vs RTO in Disaster Recovery?
**Answer:**
* **RPO (Recovery Point Objective):** Maximum acceptable amount of **data loss** measured in time (e.g. 5 minutes of lost DB records).
* **RTO (Recovery Time Objective):** Maximum acceptable amount of **downtime** before system is fully restored.

---

### Q6: What are the 4 main AWS Disaster Recovery Strategies?
**Answer:**
1. **Backup & Restore (Cheapest, Highest RTO/RPO):** Periodic backups stored in S3.
2. **Pilot Light:** Minimal core database active in secondary region; compute servers spun up only during disaster.
3. **Warm Standby:** Scaled-down shadow infrastructure running continuously in secondary region.
4. **Multi-Region Active-Active (Most Expensive, Zero RTO/RPO):** Real-time active traffic served from multiple regions simultaneously.

---

### Q7: What is AWS Organizations and Service Control Policies (SCPs)?
**Answer:**
* **AWS Organizations:** Centralized management tool for multiple AWS accounts.
* **SCPs (Service Control Policies):** Guardrail policies applied at root/OU level that set maximum permission limits across AWS accounts (e.g., blocking any account from disabling CloudTrail).

---

### Q8: What is AWS CloudTrail vs AWS Config?
**Answer:**
* **AWS CloudTrail:** Logs all **API activity and user actions** across your AWS account (Who did what, when, and from which IP).
* **AWS Config:** Tracks **resource configuration history and compliance status** over time (e.g., alerting if an S3 bucket becomes publicly accessible).

---

### Q9: What is AWS Infrastructure as Code (IaC) options?
**Answer:**
* **AWS CloudFormation:** Native JSON/YAML template service.
* **AWS CDK (Cloud Development Kit):** Define infrastructure using real programming languages (TypeScript, Python).
* **HashiCorp Terraform:** Cloud-agnostic IaC standard.

---

### Q10: What is AWS Service Health Dashboard vs Personal Health Dashboard?
**Answer:**
* **Service Health Dashboard:** Displays global public status of all AWS services worldwide.
* **Personal Health Dashboard:** Displays personalized alerts affecting your specific AWS account resources.

---

## Section 2: AWS IAM & Cloud Security (Q11 - Q28)

### Q11: What is AWS IAM (Identity and Access Management)?
**Answer:**
IAM is the central authorization and authentication service in AWS. It manages **Users**, **Groups**, **Roles**, and **Policies**.

---

### Q12: Explain Users, Groups, Roles, and Policies in IAM.
**Answer:**
* **IAM User:** A persistent identity (person or application) with credentials (Password / Access Keys).
* **IAM Group:** A collection of IAM users (e.g. `DevOpsTeam`). Permissions attached to group apply to all users inside.
* **IAM Role:** An identity assumed temporarily by users, AWS services (EC2, Lambda), or external identities without long-term passwords.
* **IAM Policy:** A JSON document defining explicit **Allow** or **Deny** permissions.

---

### Q13: Structure of an IAM Policy JSON document.
**Answer:**

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowS3ReadAccess",
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::my-production-bucket",
        "arn:aws:s3:::my-production-bucket/*"
      ]
    }
  ]
}
```

---

### Q14: How does AWS evaluate IAM Policies? (Evaluation Logic)
**Answer:**
1. Default decision is **Implicit Deny**.
2. An **Explicit Deny** in ANY policy overrides ALL Allows!
3. If an **Explicit Allow** exists and no explicit deny exists $\rightarrow$ Access Granted.

---

### Q15: What is the Principle of Least Privilege in IAM?
**Answer:**
Granting users/services ONLY the exact minimum permissions required to perform their task, for the shortest required time.

---

### Q16: What is the difference between AWS Access Key ID / Secret Access Key vs Console Password?
**Answer:**
* **Console Password:** Used for human GUI login via web browser.
* **Access Key ID & Secret Access Key:** Used for programmatic API access via AWS CLI, SDKs, or Terraform.

---

### Q17: What is an IAM Instance Profile and why should you use it for EC2 instead of baking AWS credentials into servers?
**Answer:**
An **Instance Profile** attaches an IAM Role directly to an EC2 instance.
* **Why:** EC2 automatically retrieves short-lived temporary security credentials via the **Instance Metadata Service (IMDS)**, eliminating hardcoded access keys on disk!

---

### Q18: What is IMDSv1 vs IMDSv2 in EC2?
**Answer:**
* **IMDSv1:** Uses simple unauthenticated HTTP GET requests (`http://169.254.169.254/latest/meta-data/`). Vulnerable to SSRF (Server-Side Request Forgery) attacks.
* **IMDSv2 (RECOMMENDED):** Session-oriented protocol requiring a PUT request to fetch a secret session token first, completely neutralizing SSRF security exploits.

---

### Q19: What is AWS STS (Security Token Service)?
**Answer:**
AWS STS grants temporary, short-lived security credentials (ranging from 15 minutes to 12 hours) when assuming IAM Roles or federated logins.

---

### Q20: Explain IAM Role Assumption (`sts:AssumeRole`).
**Answer:**
A trusted user or service calls `aws sts assume-role`, returning a temporary `AccessKeyId`, `SecretAccessKey`, and `SessionToken` to perform actions defined by the role.

---

### Q21: What is AWS Key Management Service (KMS)?
**Answer:**
KMS manages cryptographic keys (Customer Master Keys - CMKs) used to encrypt data at rest across AWS services (EBS, S3, RDS).

---

### Q22: What is Envelope Encryption in KMS?
**Answer:**
1. KMS generates a **Data Key** using the master CMK.
2. Data Key encrypts the actual data payload.
3. Master CMK encrypts the Data Key.
4. Encrypted Data Key is stored alongside encrypted data.

---

### Q23: What is AWS Secrets Manager vs SSM Parameter Store?
**Answer:**
* **SSM Parameter Store:** Key-value configuration storage. Free for standard plain/encrypted strings.
* **Secrets Manager:** Advanced secrets management with **automatic credential rotation** (e.g. rotating database passwords automatically via Lambda).

---

### Q24: What is AWS WAF (Web Application Firewall)?
**Answer:**
Layer 7 firewall protecting web apps from SQL Injection, Cross-Site Scripting (XSS), and rate limiting bad IPs on ALB or CloudFront.

---

### Q25: What is AWS Shield Standard vs Advanced?
**Answer:**
* **Shield Standard:** Free automatic DDoS protection against Layer 3/4 network floods for all AWS customers.
* **Shield Advanced:** Paid service providing 24/7 DDoS Response Team (DRT) support and financial cost protection against high traffic spikes during attacks.

---

### Q26: What is AWS GuardDuty?
**Answer:**
Intelligent threat detection service using Machine Learning to analyze CloudTrail, VPC Flow Logs, and DNS logs for malicious activity (e.g. compromised EC2 mining bitcoin).

---

### Q27: How do you enforce MFA (Multi-Factor Authentication) for root and IAM users?
**Answer:**
Enable virtual MFA device (Google Authenticator) and enforce IAM Condition policy `aws:MultiFactorAuthPresent: true`.

---

### Q28: What is AWS Cognito?
**Answer:**
User identity and authentication service providing sign-in/sign-up features for web/mobile apps (supporting OAuth2, SAML, Google login).

---

## Section 3: EC2 (Elastic Compute Cloud) Deep Dive (Q29 - Q45)

### Q29: What is AWS EC2?
**Answer:**
EC2 provides resizable, virtual compute servers (virtual machines) in the cloud.

---

### Q30: Explain EC2 Instance Purchasing Options.
**Answer:**
1. **On-Demand:** Pay by the second with zero commitment. Flexible, most expensive.
2. **Reserved Instances (RIs):** Commit to 1 or 3 years for up to 72% discount.
3. **Savings Plans:** Commit to dollar-per-hour usage for 1-3 years across EC2/Fargate.
4. **Spot Instances:** Bid on unused AWS compute capacity for up to 90% discount. *Can be terminated by AWS with a 2-minute warning.* Ideal for stateless fault-tolerant workloads (K8s worker nodes, batch processing).

---

### Q31: Explain EC2 Instance Naming Conventions (e.g., `t3.xlarge`, `c6g.2xlarge`).
**Answer:**
* `t`: Instance Family (General Purpose burstable).
* `3`: Generation number (3rd gen).
* `g`: Graviton ARM-based processor.
* `xlarge`: Instance size capacity (RAM/vCPU scaling).

---

### Q32: What are EC2 Instance Types categories?
**Answer:**
* **General Purpose (T, M):** Balanced compute, memory, and networking.
* **Compute Optimized (C):** High performance CPUs for web servers / batch jobs.
* **Memory Optimized (R, X):** High RAM for databases (PostgreSQL, Redis).
* **Storage Optimized (I, D):** High NVMe storage throughput.
* **Accelerated Computing (G, P):** GPU instances for AI/ML training.

---

### Q33: What is EC2 User Data script?
**Answer:**
A bootstrap shell script executed automatically as `root` ONLY ONCE when the EC2 instance launches for the first time. Used to install software (e.g. Nginx, Docker).

---

### Q34: What is AMI (Amazon Machine Image)?
**Answer:**
A pre-configured template containing OS, pre-installed packages, and volume configurations used to launch identical EC2 instances instantly.

---

### Q35: What is the difference between EC2 Stop, Hibernate, and Terminate?
**Answer:**
* **Stop:** Shuts down OS. EBS root volume persists. No compute charges accrued.
* **Hibernate:** Saves RAM contents to root EBS volume before stopping. Upon start, boots instantly into previous state.
* **Terminate:** Permanently deletes instance and associated attached EBS root volumes (if `DeleteOnTermination=true`).

---

### Q36: What is Placement Groups in EC2?
**Answer:**
1. **Cluster Placement Group:** Packs instances close together inside same AZ for ultra-low latency high-throughput networking (HPC jobs).
2. **Spread Placement Group:** Places instances across distinct physical underlying hardware racks to reduce simultaneous hardware failure risk.
3. **Partition Placement Group:** Groups instances into logical partitions across hardware racks (Hadoop/Kafka clusters).

---

### Q37: What is EC2 Auto Scaling Group (ASG)?
**Answer:**
Automatically scales the number of EC2 instances up or down based on traffic load metrics (CPU, Memory, Request Count) and replaces unhealthy instances automatically.

---

### Q38: What is Elastic IP (EIP) and when should you avoid using it?
**Answer:**
Static public IPv4 address. Avoid abusing EIPs when load balancers (ALBs) or DNS (Route 53) can manage traffic distribution dynamically.

---

### Q39: What is EC2 Launch Template vs Launch Configuration?
**Answer:**
* **Launch Configuration:** Legacy, immutable configuration for ASG.
* **Launch Template (RECOMMENDED):** Supports versioning, spot/on-demand mixing, and IMDSv2 parameters.

---

### Q40: What is AWS Graviton processor and why switch to it?
**Answer:**
ARM-based 64-bit processors custom-built by AWS (Graviton2 / Graviton3). Provides up to **40% better price-performance** compared to x86 (Intel/AMD) instances.

---

### Q41: How do you connect securely to an EC2 instance in a Private Subnet without SSH keys or Bastion host?
**Answer:**
Use **AWS Systems Manager (SSM) Session Manager**.
* **Requirements:** SSM Agent installed on EC2, outbound HTTPS connectivity to SSM endpoint (or VPC Endpoints), and IAM role with `AmazonSSMManagedInstanceCore` attached.

```bash
aws ssm start-session --target i-0123456789abcdef0
```

---

### Q42: What is Security Group Stateful firewall nature?
**Answer:**
Security Groups are **Stateful**. If an inbound rule allows traffic on Port 80, the return outbound response traffic is automatically allowed regardless of outbound rules.

---

### Q43: How do you find the public IP of an EC2 instance from inside the server shell?
**Answer:**
```bash
TOKEN=`curl -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 21600"`
curl -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/public-ipv4
```

---

### Q44: What is EC2 Enhanced Networking (SR-IOV)?
**Answer:**
Provides higher packet-per-second (PPS) performance and lower latency by bypassing the hypervisor virtual switch using Elastic Network Adapter (ENA).

---

### Q45: How do you recover an EC2 instance if you lose the SSH private key?
**Answer:**
1. Stop the EC2 instance.
2. Detach root EBS volume.
3. Attach volume to a temporary helper EC2 instance.
4. Mount volume, append new public key to `~/.ssh/authorized_keys`.
5. Unmount, re-attach volume to original instance, and start!

---

## Section 4: EBS, EFS & Instance Store (Q46 - Q55)

### Q46: Compare EBS vs EFS vs Instance Store.
**Answer:**

```text
EBS: Block Storage attached to 1 EC2 Instance in 1 AZ (SAN)
EFS: Shared File Storage across 100s of EC2 instances across AZs (NFS)
Instance Store: Ultra-fast ephemeral local NVMe disk physically attached to server
```

| Feature | Elastic Block Store (EBS) | Elastic File System (EFS) | Instance Store |
| :--- | :--- | :--- | :--- |
| **Type** | Block Storage | Network File System (NFSv4) | Ephemeral Block Storage |
| **Scope** | Single AZ (Attach to 1 EC2) | Multi-AZ (Attach to 100s EC2s) | Physical Host Server |
| **Persistence** | Persists after EC2 stop | Persists | **Wiped on EC2 Stop/Host crash** |
| **Performance**| High IOPS (gp3, io2) | Scalable throughput | **Maximum extreme IOPS** |

---

### Q47: Explain EBS Volume Types (`gp3`, `io2`, `st1`).
**Answer:**
* **`gp3` (General Purpose SSD - Recommended Default):** Baseline 3,000 IOPS and 125 MB/s throughput included free, scale IOPS independently of storage size.
* **`io2` Block Express (Provisioned IOPS SSD):** Designed for mission-critical databases requiring up to 256,000 IOPS.
* **`st1` (Throughput Optimized HDD):** Low cost HDD for big data, data warehouses, log processing.

---

### Q48: What is EBS Snapshot and how does incremental backup work?
**Answer:**
EBS Snapshots are point-in-time backups stored in S3.
* **Incremental:** First snapshot copies entire volume; subsequent snapshots copy **ONLY modified blocks**, saving cost and time.

---

### Q49: How do you resize an EBS volume live without stopping the EC2 instance?
**Answer:**
1. Modify volume size in AWS Console / CLI (`aws ec2 modify-volume`).
2. Extend filesystem on instance live:
   ```bash
   sudo growpart /dev/nvme0n1 1
   sudo resize2fs /dev/nvme0n1p1
   ```

---

### Q50: What is EBS Multi-Attach?
**Answer:**
Allows attaching a single `io1`/`io2` EBS volume simultaneously to up to 16 EC2 instances in the same AZ (requires cluster file system like GFS2).

---

### Q51: What is EFS Storage Classes (Standard vs Infrequent Access)?
**Answer:**
EFS automatically moves files un-accessed for 30 days to **EFS Infrequent Access (IA)**, reducing storage cost by up to 92%.

---

### Q52: What is EBS Encryption at Rest?
**Answer:**
Uses KMS keys to encrypt volume blocks, snapshots, and I/O data in transit between EC2 and EBS seamlessly with zero performance overhead.

---

### Q53: What happens to Instance Store data when an EC2 instance is Rebooted vs Stopped?
**Answer:**
* **Reboot:** Data persists.
* **Stopped / Terminated:** Data is permanently wiped!

---

### Q54: How do you share files across multiple Linux EC2 servers in different AZs?
**Answer:**
Mount an **AWS EFS** file system via NFS on all EC2 instances.

---

### Q55: What is Fast Snapshot Restore (FSR) in EBS?
**Answer:**
Eliminates latency of first-block read access on volumes restored from S3 snapshots by pre-warming blocks instantly.

---

## Section 5: Elastic Load Balancing (ELB) & Auto Scaling (Q56 - Q70)

### Q56: Compare AWS Load Balancers: ALB vs NLB vs GLB.
**Answer:**

* **ALB (Application Load Balancer - Layer 7):** Routes HTTP/HTTPS traffic based on URL path, Host header, query params. Supports SSL termination, WebSockets, HTTP/2.
* **NLB (Network Load Balancer - Layer 4):** Ultra-high performance TCP/UDP load balancer handling millions of requests per second with ultra-low latency. Supports Static / Elastic IPs.
* **GLB (Gateway Load Balancer - Layer 3):** Routes traffic to third-party virtual network appliances (firewalls, deep packet inspection).

---

### Q57: What is an ALB Target Group and Health Check?
**Answer:**
A Target Group registers backend endpoints (EC2 instances, IP addresses, Lambda functions).
ALB sends periodic HTTP requests (Health Checks, e.g. `GET /health`) to registered targets; if target fails `3` consecutive checks, ALB stops routing traffic to it.

---

### Q58: What is Path-Based vs Host-Based Routing in ALB?
**Answer:**
* **Host-Based Routing:** `api.domain.com` $\rightarrow$ API Target Group; `app.domain.com` $\rightarrow$ Web Target Group.
* **Path-Based Routing:** `domain.com/images/*` $\rightarrow$ S3/Media Target Group; `domain.com/orders/*` $\rightarrow$ Order Service Target Group.

---

### Q59: How does ALB handle Connection Draining (Deregistration Delay)?
**Answer:**
When an EC2 target is deregistered or marked unhealthy, Connection Draining keeps existing active inflight requests open for a configured timeout (e.g. 300s) before terminating the instance connection cleanly.

---

### Q60: Explain Auto Scaling Policies: Target Tracking, Step Scaling, and Scheduled Scaling.
**Answer:**
1. **Target Tracking (RECOMMENDED):** Maintains a specific metric target (e.g. "Keep average CPU at 60%"). ASG automatically adds/removes instances.
2. **Step Scaling:** Scales based on defined thresholds (e.g., If CPU > 70% add 1; If CPU > 90% add 3).
3. **Scheduled Scaling:** Pre-scales instances based on predictable date/time patterns (e.g., Scale up every Black Friday at 8 AM).

---

### Q61: What is Auto Scaling Lifecycle Hooks?
**Answer:**
Allows executing custom actions (like running diagnostic scripts, downloading logs, or draining connections) before an instance is launched or terminated by ASG.

---

### Q62: What is Auto Scaling Cooldown Period?
**Answer:**
A delay period (e.g. 300 seconds) after a scaling event to allow newly launched instances to boot up and stabilize before calculating new metrics.

---

### Q63: How do you prevent Auto Scaling from terminating a specific instance during scale-in?
**Answer:**
Enable **Instance Scale-In Protection** on that specific instance.

---

### Q64: What is Cross-Zone Load Balancing?
**Answer:**
Distributes traffic evenly across all registered targets across ALL enabled Availability Zones, even if AZs have uneven numbers of instances.

---

### Q65: What is Server Name Indication (SNI) on ALB?
**Answer:**
Allows binding multiple SSL certificates to a single ALB so it can serve multiple distinct HTTPS domain names.

---

### Q66: How does ALB integrate with AWS WAF?
**Answer:**
Attach a WAF Web ACL directly to the ALB to block SQLi, XSS, and rate limit IPs before requests touch target EC2 instances.

---

### Q67: What is Sticky Sessions (Session Affinity) on ALB?
**Answer:**
Uses AWS-generated HTTP cookies (`AWSALB`) to route all requests from a specific user to the exact same backend EC2 target.

---

### Q68: What happens if an Auto Scaling Group spans 3 AZs and 1 AZ goes down?
**Answer:**
ASG automatically detects unhealthy instances in the failed AZ and launches replacement EC2 instances in the remaining healthy 2 AZs to maintain target capacity.

---

### Q69: What is Warm Pools in Auto Scaling?
**Answer:**
Maintains a pool of pre-initialized, stopped EC2 instances ready to join the active ASG in seconds, eliminating boot latency for heavy applications.

---

### Q70: How do you log all requests passing through an ALB?
**Answer:**
Enable **ALB Access Logs**, which captures detailed request data (client IP, latency, path, status codes) and writes files to an **AWS S3 bucket**.
