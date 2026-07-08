# ❓ Chapter 8 Interview Questions: AWS Cloud

This document compiles interview preparation assets, including mock interview QA, multiple-choice questions, theoretical questions, hands-on terminal tasks, and scenario-based troubleshooting questions.

---

## 1. Professional Interview Questions & Answers

### A. Basic Level

#### Q1. What is the difference between an IAM User, Group, and Role?
**Answer**:
* **IAM User**: A persistent identity created for a specific person or application (configured with login credentials or CLI keys).
* **IAM Group**: A collection of users. Applying a policy to a group assigns those permissions to all users in the group.
* **IAM Role**: An identity with no credentials. Instead, it is **assumed** temporarily by authorized entities (like an EC2 instance or a container) to acquire short-lived security tokens.

#### Q2. Explain the difference between S3 Standard and S3 Glacier storage classes.
**Answer**:
* **S3 Standard**: High-durability, low-latency storage for active, frequently accessed data. Fast access (milliseconds), but higher storage costs.
* **S3 Glacier**: Low-cost archive storage class for cold data (backups). Retrieval times range from minutes to hours, but storage costs are extremely low.

---

### B. Intermediate Level

#### Q3. What is an Elastic Load Balancer (ELB) and what are its types?
**Answer**: An ELB routes incoming application traffic across multiple target instances (EC2, ECS, or Lambda) in different Availability Zones:
1. **Application Load Balancer (ALB)**: Operates at Layer 7 (Application). Evaluates HTTP headers, paths (`/api`), hostnames, and cookies.
2. **Network Load Balancer (NLB)**: Operates at Layer 4 (Transport). Routes high-throughput, low-latency raw TCP/UDP/TLS sockets.
3. **Gateway Load Balancer (GWLB)**: Routes traffic to third-party virtual appliances (e.g. firewalls, IDS/IPS).

#### Q4. Explain the difference between an Internet Gateway (IGW) and a NAT Gateway.
**Answer**:
* **Internet Gateway (IGW)**: A redundant, highly available VPC component that enables direct, bi-directional internet access for public instances.
* **NAT Gateway**: Translates private IP addresses to a public Elastic IP, permitting private instances to connect out to the internet (for patches) while blocking the public internet from initiating connections to those private instances.

---

### C. Advanced Level

#### Q5. How does Auto Scaling evaluate when to scale out (launch instances) or scale in (terminate instances)?
**Answer**: Auto Scaling Groups (ASG) use **Scaling Policies**:
1. **Target Tracking**: Maintains a target metric (e.g., keeping average CPU usage at 70%). ASG scales dynamically to maintain this target.
2. **Step Scaling**: Scales in steps based on CloudWatch alarm thresholds (e.g., add 1 instance if CPU is at 70%, add 3 if at 85%).
3. **Scheduled Scaling**: Launches instances at specific times (e.g. scaling up before a marketing campaign launch).
4. **Lifecycle Hooks**: Pauses instances during startup or shutdown to run configuration scripts or clean up resources before termination.

#### Q6. What is the AWS Shared Responsibility Model?
**Answer**: It divides security responsibilities:
* **AWS is responsible for security "OF" the Cloud**: Managing physical security of data centers, server hardware, power generators, network cabling, virtualization hypervisors, and core managed service code.
* **The Customer is responsible for security "IN" the Cloud**: Configuring guest operating systems (patches, firewall rules), IAM user permissions, database configurations, application code, data encryption, and network access controls.

---

### D. HR & Scenario Level

#### Q7. A database instance (RDS) resides in a private subnet, but you cannot connect to it from an app server in the public subnet. How do you troubleshoot?
**Answer**: I follow a structured network check:
1. **Verify Security Group Rules**: Ensure the RDS Security Group has an ingress rule permitting traffic on port 5432 (PostgreSQL) or 3306 (MySQL) originating from the app server's specific Security Group ID.
2. **Check Subnet Routes**: Confirm the public and private subnets share the same VPC or have peered routes if in separate VPCs.
3. **Check Network ACLs**: Ensure NACLs allow traffic to pass on the database port.
4. **Verify RDS Status**: Check the AWS Console to ensure the database instance is in an "Available" state.

---

## 2. Self-Assessment Questions

### A. 10 Multiple-Choice Questions (MCQs)
1. Which AWS service manages users, groups, and permissions?
   * A) EC2
   * B) S3
   * C) IAM (Correct)
   * D) CloudWatch
2. What VPC component allows private subnets to access the internet?
   * A) Internet Gateway
   * B) NAT Gateway (Correct)
   * C) Route Table
   * D) Virtual Private Gateway
3. Which storage class offers the lowest storage cost for long-term archiving?
   * A) S3 Standard
   * B) S3 Intelligent-Tiering
   * C) S3 Glacier Flexible Retrieval (Correct)
   * D) S3 Standard-IA
4. What load balancer operates at Layer 7 of the OSI model?
   * A) Network Load Balancer
   * B) Classic Load Balancer
   * C) Application Load Balancer (Correct)
   * D) Gateway Load Balancer
5. Which tool verifies caller identity credentials from the command line?
   * A) `aws iam create-user`
   * B) `aws sts get-caller-identity` (Correct)
   * C) `aws ec2 describe-instances`
   * D) `aws configure`
6. Where does the AWS CLI store local access keys on Linux?
   * A) `/etc/aws/`
   * B) `~/.aws/` (Correct)
   * C) `/var/lib/aws/`
   * D) `.aws/config`
7. Which Auto Scaling policy scales resources to maintain a target metric like 70% CPU?
   * A) Step Scaling
   * B) Target Tracking (Correct)
   * C) Scheduled Scaling
   * D) Simple Scaling
8. Under the Shared Responsibility Model, who patches guest operating systems?
   * A) AWS
   * B) The Customer (Correct)
   * C) Third-party vendors
   * D) Managed services
9. Which CloudWatch component triggers alerts when CPU limits are breached?
   * A) Metrics
   * B) Logs
   * C) Alarms (Correct)
   * D) Dashboards
10. What is a logically isolated virtual network inside AWS called?
    * A) subnet
    * B) Route 53
    * C) VPC (Correct)
    * D) IAM

### B. 10 Theory Questions
1. Describe the difference between AWS Regions and Availability Zones.
2. Explain the purpose of IAM Roles and why they are preferred over IAM Users for EC2 instances.
3. What are S3 bucket policies and how do they differ from IAM policies?
4. Explain how Security Groups evaluate ingress and egress traffic rules.
5. Describe the purpose of Route Tables in a VPC.
6. What is the role of an AMI (Amazon Machine Image) in launching EC2 instances?
7. Explain what AWS CloudWatch manages.
8. Describe how the EC2 Auto Scaling cooldown period prevents rapid scaling cycles.
9. What is a VPC Peering connection and how does it connect different networks?
10. Explain what DNS resolution latency routing does in Route 53.

### C. 10 Practical Terminal Tasks
1. Install the AWS CLI v2 on a Linux host.
2. Configure a new AWS profile named `prod-admin`.
3. Verify your active AWS identity details.
4. List all S3 buckets in your account.
5. Upload a local file `backup.zip` to an S3 bucket.
6. Describe all EC2 instances currently running in region `us-east-1`.
7. Synchronize a local directory `/var/www/` with an S3 bucket.
8. Create an IAM user named `app-agent` using the CLI.
9. Launch a t3.micro EC2 instance using a specific AMI and security group.
10. Delete an empty S3 bucket using the AWS CLI.

### D. 5 Scenario Questions
1. **Scenario**: You launch an EC2 instance in a public subnet, but cannot connect to it via SSH. What VPC components and route table entries do you audit?
2. **Scenario**: A developer hardcoded IAM Access Keys inside an application deployed on EC2, and the keys leaked. How do you rewrite this authentication path using IAM roles?
3. **Scenario**: You want to host a static website on AWS with minimum management overhead. How do you configure S3 to serve index.html directly?
4. **Scenario**: An application's response time spikes during flash sales. How do you configure an Auto Scaling Group and CloudWatch Alarms to scale out instances when average CPU exceeds 80%?
5. **Scenario**: An audit shows a database port (3306) is exposed to the public internet (`0.0.0.0/0`) in a Security Group. How do you modify it to restrict access to app servers only?
