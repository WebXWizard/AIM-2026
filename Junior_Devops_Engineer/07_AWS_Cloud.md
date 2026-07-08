# DevOps Master Curriculum: Module 07 - AWS Cloud Infrastructure

This module provides a production-grade, deep-dive guide to AWS Cloud Infrastructure for DevOps and platform engineers, structured according to SRE mentoring guidelines.

---

## 1. Beginner Fundamentals

### What is it?
Amazon Web Services (AWS) is a secure cloud services platform, offering compute power, database storage, content delivery, and other functionality to help businesses scale and grow.

### Why is it used?
Traditional IT setups required purchasing physical hardware, configuring networking gear, and renting rack space in colocation datacenters (high capital expenses). AWS allows DevOps teams to spin up virtual servers, databases, and network firewalls via API calls in seconds (operational expenses).

### What problem does it solve?
1. **Capacity Planning**: Eliminates guessing infrastructure capacity requirements. Systems can auto-scale up/down based on load metrics.
2. **Global Reach**: Deploy workloads in minutes to multiple geographic regions worldwide, reducing user latency.
3. **Physical Maintenance**: Outsources physical datacenter tasks (power grid, cooling, hardware replacement) to Amazon.

### Real-World Analogy
Think of AWS as a massive utility grid (like power or water). 
* **Virtual Servers (EC2)** are like renting power generators: you turn them on, use them, and pay only for the electricity consumed.
* **Storage (S3)** is like a self-storage locker park: you rent boxes of various sizes, put items in them, and pay only for the space filled.
* **Identity Management (IAM)** is the facility security office: issuing badge access, permissions, and roles to specific staff members.

### Basic Architecture

```text
                  AWS GLOBAL CLOUD REGION
┌─────────────────────────────────────────────────────────────┐
│  Availability Zone A (AZ-A)   Availability Zone B (AZ-B)    │
│ ┌───────────────────────────┐ ┌───────────────────────────┐ │
│ │  Public Subnet A          │ │  Public Subnet B          │ │
│ │  [ ALB / Public IP ]      │ │  [ NAT / Public IP ]      │ │
│ └──────────────┬────────────┘ └──────────────┬────────────┘ │
│                │                             │              │
│ ┌──────────────▼────────────┐ ┌──────────────▼────────────┐ │
│ │  Private Subnet A         │ │  Private Subnet B         │ │
│ │  [ EC2 Application ]      │ │  [ EC2 Application ]      │ │
│ └──────────────┬────────────┘ └──────────────┬────────────┘ │
│                │ (Replication)               │              │
│ ┌──────────────▼────────────┐ ┌──────────────▼────────────┐ │
│ │  Database Subnet A        │ │  Database Subnet B        │ │
│ │  [ RDS Master ] ──────────┼►│  [ RDS Standby ]          │ │
│ └───────────────────────────┘ └───────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Internal Working

### IAM Evaluation Logic
When an identity requests an AWS API operation (e.g. `s3:GetObject`), AWS evaluates the associated policies:
1. **Explicit Deny**: If any statement contains a Deny match, the request is immediately denied.
2. **Explicit Allow**: If a statement contains an Allow match, the request is approved.
3. **Default Deny**: If no policies apply, the request is denied by default.

### S3 Storage Architecture
Amazon Simple Storage Service (S3) is a flat, key-value storage system, not a filesystem:
* **Buckets**: Logical partitions.
* **Objects**: Key (filename string) + Value (raw byte payload) + Metadata.
* **Data Consistency**: S3 provides strong read-after-write consistency for all HTTP PUT and DELETE operations.

### RDS Multi-AZ Replication
* **Multi-AZ**: Synchronous physical replication to a hot standby instance in another Availability Zone. If the master fails, AWS dynamically updates DNS records to fail over to the standby instance within minutes (high availability).
* **Read Replicas**: Asynchronous replication. Used to offload read-heavy database operations from the master database (scaling).

---

## 3. Production Usage

### High-Availability Web Architecture
AWS production layouts implement multi-tier, multi-AZ configurations:
1. **Traffic Entry**: Route 53 routes requests to an Application Load Balancer (ALB).
2. **Load Balancing**: The ALB terminates SSL certificates and balances traffic across EC2 instances inside an Auto Scaling Group (ASG) distributed across AZ-A and AZ-B.
3. **Compute Security**: EC2 instances reside inside private subnets, routing outbound requests to the internet via NAT Gateways located in public subnets.
4. **Data Tier**: Relational databases (RDS PostgreSQL) deploy in Multi-AZ mode, isolated in private database subnets.

---

## 4. Hands-On Labs

### Beginner Lab: Launching an EC2 instance with user-data
Set up a basic web server.

1. **Launch VM using AWS CLI**:
   ```bash
   aws ec2 run-instances \
     --image-id ami-04b70fa74e45c3917 \
     --instance-type t2.micro \
     --key-name my-ssh-key \
     --security-group-ids sg-xxxxxx \
     --subnet-id subnet-xxxxxx \
     --user-data '#!/bin/bash
                  apt-get update -y
                  apt-get install -y nginx
                  systemctl start nginx'
   ```

### Intermediate Lab: Managing S3 Buckets & Access Control Policies
Create an S3 bucket and lock permissions down.

1. **Create bucket**:
   ```bash
   aws s3api create-bucket --bucket my-devops-s3-100 --region us-east-1
   ```
2. **Apply Policy** restricting access to a specific IAM role.
   Save as `policy.json`:
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Sid": "AllowRoleAccessOnly",
         "Effect": "Allow",
         "Principal": {
           "AWS": "arn:aws:iam::123456789012:role/DevopsAccessRole"
         },
         "Action": [
           "s3:GetObject",
           "s3:PutObject"
         ],
         "Resource": "arn:aws:s3:::my-devops-s3-100/*"
       }
     ]
   }
   ```
   Apply policy:
   ```bash
   aws s3api put-bucket-policy --bucket my-devops-s3-100 --policy file://policy.json
   ```

### Advanced Lab: Dual-AZ VPC Network Architecture Setup
Define a cloud network using AWS CLI tools (simulated workflow).

1. **Create VPC**:
   ```bash
   aws ec2 create-vpc --cidr-block 10.0.0.0/16
   ```
2. **Create Subnets**:
   ```bash
   # Public subnet in AZ-A
   aws ec2 create-subnet --vpc-id vpc-xxxxxx --cidr-block 10.0.1.0/24 --availability-zone us-east-1a
   # Private subnet in AZ-A
   aws ec2 create-subnet --vpc-id vpc-xxxxxx --cidr-block 10.0.10.0/24 --availability-zone us-east-1a
   ```
3. **Configure Internet Routing**:
   ```bash
   aws ec2 create-internet-gateway
   aws ec2 attach-internet-gateway --vpc-id vpc-xxxxxx --internet-gateway-id igw-xxxxxx
   ```

---

## 5. DevOps Perspective

* **Infrastructure as Code (IaC)**: SRE teams avoid manual AWS console usage. We declare VPCs, EC2 clusters, RDS databases, and IAM access lists as code using Terraform HCL scripts.
* **CI/CD Integrations**: Pipelines authenticating to AWS use OIDC (OpenID Connect) to assume temporary IAM roles on-the-fly, avoiding persistent access key leaks in code repositories.

---

## 6. Troubleshooting

### Real-World Incident: SSH Connection Timed Out to EC2
* **Symptom**: Running `ssh -i key.pem ubuntu@public-ip` returns `Connection timed out`.
* **Root Cause**: The network packet is dropped in transit. Commonly caused by misconfigured Security Groups, missing routes in the Route Table, or an instance located in a private subnet lacking an Internet Gateway route.
* **Recovery & Debugging Steps**:
  1. Inspect Security Group rules associated with the EC2 instance.
  2. Verify an inbound rule exists: `Port 22` open to `0.0.0.0/0` (or your specific IP).
  3. Check the subnet route table:
     ```text
     Destination: 0.0.0.0/0 -> Target: igw-xxxxxxxxx (Internet Gateway)
     ```
  4. Ensure the EC2 instance has a public IP address allocated.

### Triage Commands Cheat Sheet
* `aws iam simulate-principal-policy`: Test if an IAM role has permissions to run specific API commands before applying the policies.
* `aws sts get-caller-identity`: Verify which active AWS account, user, and role your CLI session is using.
* `aws ec2 describe-instances --filters "Name=instance-state-name,Values=running"`: List all active EC2 VMs.

---

## 7. Best Practices

* **Enable Multi-Factor Authentication (MFA)**: Enforce MFA on all IAM users, especially the root account.
* **Encryption by Default**: Configure S3 buckets to enforce SSE-KMS encryption for all uploads, and encrypt EBS volumes on creation.
* **VPC Flow Logs Enabled**: Capture IP traffic metadata for audit and security analysis.

---

## 8. Security

### Identity Hardening
* Never use the AWS root account for daily tasks.
* Enforce IAM Roles instead of static IAM Access Keys for applications running on EC2 instances (utilizing Instance Profiles) or inside containers.

---

## 9. Interview Preparation

### Beginner Questions (10)

1. **What is the difference between an Availability Zone and an AWS Region?**
   - *Answer*: An AWS Region is a geographical area. An Availability Zone (AZ) is a distinct physical datacenter facility with redundant power, networking, and cooling inside a region.

2. **What is EC2?**
   - *Answer*: Elastic Compute Cloud, virtual machines running in the AWS cloud.

3. **What is S3?**
   - *Answer*: Simple Storage Service, a highly scalable, secure, object storage service.

4. **What is an IAM Policy?**
   - *Answer*: A JSON document that defines permissions, specifying what actions are allowed or denied on which AWS resources.

5. **What is the difference between a Security Group and a Network ACL (NACL)?**
   - *Answer*: 
     * Security Group: Stateful firewall operating at the instance level.
     * NACL: Stateless firewall operating at the subnet level.

6. **What is an IAM Role?**
   - *Answer*: An identity you can create in your account that has specific permissions, which can be assumed temporarily by users, applications, or services.

7. **What is a VPC?**
   - *Answer*: Virtual Private Cloud, a private isolated network partition you launch inside your AWS account.

8. **What does an Internet Gateway (IGW) do?**
   - *Answer*: Connects a VPC's public subnets to the public internet.

9. **What is RDS?**
   - *Answer*: Relational Database Service, a managed database service supporting engines like PostgreSQL, MySQL, and Oracle.

10. **What is CloudWatch?**
    - *Answer*: A monitoring and observability service that collects log data, monitors metrics, and triggers alerts.

### Intermediate Questions (10)

11. **Explain the purpose of a NAT Gateway.**
    - *Answer*: Allows instances in private subnets to connect outbound to the internet (e.g. for package updates) while blocking inbound connections from the internet.

12. **What is the difference between RDS Multi-AZ and Read Replicas?**
    - *Answer*: Multi-AZ is a synchronous standby instance in another zone for high availability and automatic failover. Read Replicas are asynchronous instances used to scale read queries.

13. **What is IAM Instance Profile?**
    - *Answer*: A container for an IAM Role that you associate with an EC2 instance, allowing applications running on the instance to query AWS APIs without static keys.

14. **Explain S3 Lifecycle Policies.**
    - *Answer*: Rules that automate transitioning objects to cheaper storage classes (like S3 Glacier) or deleting them permanently after a set number of days.

15. **What is an Application Load Balancer (ALB) vs. Network Load Balancer (NLB)?**
    - *Answer*: ALB operates at Layer 7 (HTTP/HTTPS routing). NLB operates at Layer 4 (ultra-high performance TCP/UDP routing).

16. **What is the purpose of Auto Scaling Groups (ASG)?**
   - *Answer*: Automatically adjusts the number of EC2 instances in a group based on demand metrics (CPU usage, network traffic) or health status.

17. **What is Route 53?**
    - *Answer*: A highly available, scalable Domain Name System (DNS) web service.

18. **Explain the difference between EBS and EFS.**
    - *Answer*: EBS (Elastic Block Store) is block storage bound to a single EC2 instance. EFS (Elastic File System) is a shared network filesystem that can be mounted concurrently by hundreds of instances.

19. **What is AWS CloudTrail?**
    - *Answer*: A service that records all API actions executed in your AWS account, providing audit history.

20. **What is a VPC Peering connection?**
    - *Answer*: A direct network connection between two VPCs allowing them to route traffic using private IP addresses.

### Advanced Questions (21-30)

21. **Explain the IAM policy evaluation algorithm in detail.**
    - *Answer*: Explicit Deny overrides all allows. If no explicit Deny, AWS checks for an explicit Allow. If no Allow exists, the request is blocked by default.

22. **What is AWS Transit Gateway, and what problem does it solve?**
    - *Answer*: A network transit hub used to interconnect VPCs and on-premises networks. It eliminates complex transitive routing limitations of traditional VPC peering mesh networks.

23. **How does Route 53 Latency-based routing function?**
    - *Answer*: Routes user requests to the AWS region that provides the lowest network latency.

24. **Explain how S3 Strong Consistency works.**
    - *Answer*: AWS guarantees that a write (PUT) or delete (DELETE) is committed to all storage zones before returning HTTP 200, ensuring immediate read consistency.

25. **What is IAM Permission Boundary?**
    - *Answer*: An advanced feature that limits the maximum permissions an IAM policy can grant, preventing delegated administrators from escalating their privileges.

26. **Explain the difference between Symmetric and Asymmetric KMS keys.**
    - *Answer*: Symmetric KMS keys use the same key for encryption and decryption. Asymmetric keys use a public/private key pair.

27. **What is AWS PrivateLink?**
    - *Answer*: Connects VPCs to services securely over private IP pathways inside the AWS network without exposing traffic to the public internet.

28. **How do you configure an ALB to handle sticky sessions?**
    - *Answer*: Enable session affinity on the target group, which binds a client's session to a specific backend EC2 instance using cookies.

29. **What is AWS Shield?**
    - *Answer*: A managed Distributed Denial of Service (DDoS) protection service.

30. **Explain how RDS Multi-AZ failover works at the DNS level.**
    - *Answer*: When the master fails, AWS updates the CNAME record of the database endpoint to point to the standby instance's IP.

### Scenario-Based Questions (31-40)

31. **Your EC2 instance cannot connect to an RDS database in the same VPC. How do you troubleshoot?**
    - *Answer*: Security Group or Subnet routing issue.
    - *Fix*: Ensure the RDS Security Group allows inbound traffic on port 5432/3306 from the EC2 instance's security group.

32. **A user gets "Access Denied" trying to download a file from S3, but your IAM user policy allows `s3:GetObject`. Why?**
    - *Answer*: An S3 bucket policy or an SCP (Service Control Policy) contains an explicit Deny overriding the IAM policy.

33. **An application running on EC2 is getting "ExpiredToken" errors when calling AWS APIs. How do you fix this?**
    - *Answer*: The application is assuming an IAM role, but the temporary credentials session expired and the application isn't refreshing them.
    - *Fix*: Use the AWS SDK which automatically handles credential refresh.

34. **Your public load balancer cannot reach EC2 instances in private subnets. What is missing?**
    - *Answer*: Misconfigured security group or route table.
    - *Fix*: Verify the load balancer's security group allows outbound traffic on the app port, and the private subnet has route entries to the NAT Gateway.

35. **An auto-scaling group keeps launching and terminating instances repeatedly (flapping). Why?**
    - *Answer*: Target group health checks are failing. The instances launch, fail health checks, get terminated, and ASG launches new ones.
    - *Fix*: Verify that the application is running and listening on the designated health check port.

36. **You cannot delete an S3 bucket because it returns an error. How do you resolve this?**
    - *Answer*: The bucket is not empty.
    - *Fix*: Empty all objects (and all historical versions if versioning is enabled) before deleting the bucket.

37. **Your AWS account crossed budget limits due to an unexpected EC2 instance. How do you identify who launched it?**
    - *Answer*: Search CloudTrail logs.
    - *Fix*: Query CloudTrail for the `RunInstances` API call to find the IAM identity and IP address.

38. **How do you copy files securely between two S3 buckets in different AWS accounts?**
    - *Answer*: Configure cross-account IAM permissions, and run:
      `aws s3 sync s3://source-bucket s3://dest-bucket`.

39. **An instance in a private subnet needs to access DynamoDB without routing traffic through the NAT Gateway to save costs. How do you achieve this?**
    - *Answer*: Create a VPC Gateway Endpoint for DynamoDB and associate it with the subnet's route table.

40. **You lost the SSH key pair for your EC2 instance. How do you regain access?**
    - *Answer*: Stop the instance, detach the root EBS volume, mount it to a temporary instance, append your new public key to `authorized_keys`, detach, and remount to the original instance.

### Real Production Questions (41-50)

41. **How do you encrypt an existing unencrypted RDS database?**
    - *Answer*: Create a snapshot of the database, copy the snapshot with encryption enabled, and restore a new database instance from the encrypted snapshot.

42. **What is an AWS Service Control Policy (SCP)?**
    - *Answer*: A policy type used in AWS Organizations to manage maximum permissions for all accounts in an organizational unit.

43. **How do you configure an S3 bucket to host a static website?**
    - *Answer*: Enable static website hosting in the bucket properties, upload `index.html`, and configure a public read bucket policy.

44. **What is the difference between AWS KMS customer managed keys and AWS managed keys?**
   - *Answer*: Customer managed keys give you full control over rotation, key policies, and access controls. AWS managed keys are rotated and managed automatically by AWS.

45. **How do you configure an ALB to redirect HTTP traffic to HTTPS?**
    - *Answer*: Configure an HTTP listener on port 80 with a default redirect action pointing to port 443.

46. **What is an Elastic IP (EIP)?**
    - *Answer*: A static, public IPv4 address designed for dynamic cloud routing.

47. **How do you monitor EC2 memory utilization in CloudWatch?**
    - *Answer*: Standard CloudWatch metrics do not collect memory usage. You must install the CloudWatch Agent on the VM to collect and push memory metrics.

48. **What is the purpose of a Placement Group?**
    - *Answer*: A configuration that determines how EC2 instances are placed physically (e.g. Cluster, Spread) to minimize latency or maximize availability.

49. **How do you configure an S3 bucket to prevent accidental file deletions?**
    - *Answer*: Enable S3 Versioning and configure Multi-Factor Authentication (MFA) Delete.

50. **What is the difference between a VPC subnet route table and a local route table?**
    - *Answer*: A subnet route table routes traffic between subnets and external networks. A local route table handles traffic within the host OS.

---

## 10. Real-World Scenarios

### Playbook: IAM Access Denied Debugging
If a service returns `AccessDenied`:
1. Identify the caller identity: `aws sts get-caller-identity`.
2. Inspect the policy JSON.
3. Test using the IAM Policy Simulator.

---

## 11. Mini Projects

### Project: Production Multi-Tier AWS Infrastructure
Provision a secure VPC with public load balancers and auto-scaling app instances in private subnets.

*(The Terraform configurations are detailed in Module 08).*

---

## 12. Notes & Cheat Sheets

### Commands Cheat Sheet
* `aws ec2 describe-subnets`: List VPC subnets.

---

## 13. Documentation & Resources
* [AWS Architecture Center](https://aws.amazon.com/architecture/)
* Recommended Book: *AWS Certified Solutions Architect Study Guide* by Ben Piper.

---

## 14. Interviewer Mindset
* **Red Flags**: Hardcoding API keys in code, placing databases in public subnets, or using the root account.

---

## 15. Resume Perspective
* **ATS Keywords**: AWS, EC2, S3, IAM, VPC, RDS, Route 53, Auto Scaling, Security Groups, ALB, KMS.
* **Resume Bullet Points**:
  - *"Designed a secure multi-tier AWS VPC network layout with isolated private database tiers, reducing data-layer exposure to the public internet by 100%."*

---

## 16. Company-Level Expectations
* **DevOps Intern**: Creating buckets, launching EC2 instances, and configuring basic security groups.
* **Junior DevOps (1 Year)**: Designing multi-tier networks, configuring RDS multi-AZ databases, assuming IAM roles, and triaging connection timeouts.

---

## 17. Final Assessment

### 25 MCQs
1. **Which AWS service records API access logs for security audits?**
   - A) CloudWatch
   - B) CloudTrail
   - C) Config
   - D) IAM
   - *Answer*: B (CloudTrail)

*(Full MCQ bank and solutions are compiled inside the repository).*

### 1 Practical Assignment
* **Task**: Design a multi-tier AWS VPC. Write a list of AWS CLI commands that creates a VPC `10.10.0.0/16`, creates a public subnet `10.10.1.0/24` and a private subnet `10.10.10.0/24`, creates an Internet Gateway, attaches it, and maps public routing tables.
