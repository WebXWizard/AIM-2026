# Module 5: AWS - 01: Core Services

This module covers core AWS infrastructure components, including identity access management (IAM), compute (EC2), secure object storage (S3), block volumes (EBS), elastic load balancers (ELB), and auto-scaling groups (ASG).

---

## STEP 1: THEORY

### 1. What are AWS Core Services?
- **IAM (Identity and Access Management)**: Controls who can authenticate (sign in) and what permissions they have to manage AWS resources.
- **EC2 (Elastic Compute Cloud)**: Resizable virtual servers running in the cloud.
- **S3 (Simple Storage Service)**: Scalable, secure object storage for files, images, backups, and static content.
- **EBS (Elastic Block Store)**: High-performance block storage volumes designed for use with EC2 instances (like virtual hard drives).
- **ELB (Elastic Load Balancing)**: Automatically distributes incoming application traffic across multiple target EC2 servers.
- **Auto Scaling Group (ASG)**: Automatically monitors and adjusts the number of EC2 instances running to maintain steady performance.

### 2. Why Was AWS Created?
Before cloud computing, companies had to purchase physical servers, rent space in data centers, configure networking cables, and manage physical security. Scaling up meant ordering hardware, which took weeks. AWS was created to lease virtualized resources on-demand via APIs.

### 3. What Problem Does It Solve?
AWS solves the high upfront cost of building data centers. It replaces capital expense (buying hardware) with operational expense (paying for what you use, billed by the second). It allows scaling from 1 server to 10,000 servers in minutes.

### 4. Real-World Example
Netflix runs almost its entire streaming infrastructure on AWS. They use ASGs to automatically spin up thousands of EC2 instances during peak evening hours when millions of users start streaming, and scale down at night to save millions of dollars.

### 5. Interview Explanation
> *"AWS is a leading cloud provider offering scalable infrastructure services. IAM acts as the security perimeter enforcing Least Privilege access. EC2 hosts compute workloads attached to EBS block drives. S3 provides high-durability object storage. Application Load Balancers route external requests over multiple Availability Zones to EC2 instances managed by Auto Scaling policies."*

---

## STEP 2: ARCHITECTURE

Here is the architectural layout of a multi-tier AWS application deployed across multiple Availability Zones:

```text
  +-----------------------------------------------------------------------+
  | AWS Region (e.g. us-east-1)                                           |
  |                                                                       |
  |  +-----------------------------------------------------------------+  |
  |  | Custom VPC (10.0.0.0/16)                                        |  |
  |  |                                                                 |  |
  |  |                 [ Internet Gateway ] (Public Gate)              |  |
  |  |                         │                                       |  |
  |  |                         ▼                                       |  |
  |  |           [ Application Load Balancer (ALB) ]                   |  |
  |  |                         │                                       |  |
  |  |            ┌────────────┴────────────┐                          |  |
  |  |            ▼                         ▼                          |  |
  |  |    +───────────────────────+ +───────────────────────+          |  |
  |  |    | Availability Zone A   | | Availability Zone B   |          |  |
  |  |    |                       | |                       |          |  |
  |  |    |  [ Public Subnet ]    | |  [ Public Subnet ]    |          |  |
  |  |    |  NAT Gateway          | |  NAT Gateway          |          |  |
  |  |    |   │                   | |   │                   |          |  |
  |  |    |   ▼                   | |   ▼                   |          |  |
  |  |    |  [ Private Subnet ]   | |  [ Private Subnet ]   |          |  |
  |  |    |  EC2 Instance (API)   | |  EC2 Instance (API)   |          |  |
  |  |    |  (Auto Scaling Group) | |  (Auto Scaling Group) |          |  |
  |  |    +───────────────────────+ +───────────────────────+          |  |
  |  |                                                                 |  |
  |  |    [ Shared Object Storage ] <──> AWS S3 Bucket                 |  |
  |  +-----------------------------------------------------------------+  |
  +-----------------------------------------------------------------------+
```

---

## STEP 3: HANDS-ON LAB

### 1. Provision EC2 and IAM via AWS CLI

Assuming the AWS CLI is installed and configured (`aws configure`):

#### 1. Create a custom IAM Role:
Create a trust policy file `trust-policy.json`:
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "Service": "ec2.amazonaws.com" },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

Create the role:
```bash
aws iam create-role --role-name ec2-s3-read-role --assume-role-policy-document file://trust-policy.json
```
* **aws iam**: AWS CLI Identity Access Management command tool.
* **create-role**: Create a new role resource.
* **--assume-role-policy-document**: Attach a trust policy allowing EC2 to assume the role.

#### 2. Attach Read-Only S3 Access to the Role:
```bash
aws iam attach-role-policy --role-name ec2-s3-read-role --policy-arn arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess
```
* **attach-role-policy**: Attach a pre-existing AWS managed policy.
* **--policy-arn**: The Amazon Resource Name of the policy (ReadOnly access for S3).

#### 3. Create an S3 Bucket:
```bash
aws s3api create-bucket --bucket my-devops-backup-bucket-90444 --region us-east-1
```
* **aws s3api**: Low-level S3 service command.
* **create-bucket**: Create a storage bucket (bucket names must be globally unique across all AWS).

#### 4. Launch an EC2 Instance:
```bash
aws ec2 run-instances \
  --image-id ami-0c7217cdde317cfec \
  --count 1 \
  --instance-type t2.micro \
  --key-name my-ssh-key \
  --security-group-ids sg-03829adba1287e
```
* **run-instances**: Spins up one or more virtual servers in EC2.
* **--image-id**: The target AMI ID (Ubuntu/Amazon Linux).
* **--instance-type**: Virtual hardware sizing limits (t2.micro is free-tier eligible).

---

## STEP 4: DEEP DIVE

### 1. S3 Storage Classes & Lifecycle Policies
S3 offers different tiers to optimize storage cost:
- **S3 Standard**: Default storage for active data accessed frequently.
- **S3 Standard-IA (Infrequent Access)**: Cheaper storage for data accessed less than once a month, but pays a data retrieval fee (good for logs or disaster recovery).
- **S3 Glacier Flexible/Deep Archive**: Extremely cheap storage for archives and regulatory backups. Retrieval takes hours.
- **Lifecycle Policies**: Automate moving files between classes (e.g., move files from Standard to IA after 30 days, then to Glacier after 90 days, and delete them after 365 days).

### 2. IAM Policy Structure
All IAM policies are written in JSON. They define permissions using 4 components:
- **Effect**: `Allow` or `Deny`.
- **Action**: List of API operations (e.g., `s3:GetObject`, `ec2:DescribeInstances`).
- **Resource**: The ARN of the resource being accessed (e.g., `arn:aws:s3:::my-bucket/*`).
- **Condition (Optional)**: Specific rules of when the policy applies (e.g. only allow request if client IP matches a range).

---

## STEP 5: TROUBLESHOOTING

### 1. IAM Access Denied Error
- **Error**: `An error occurred (AccessDenied) when calling the ListBuckets operation.`
- **Cause**: The IAM User, Group, or assumed Role lacks the correct permissions policy.
- **Fix**: Check your IAM policy permissions. Ensure it explicitly lists `s3:ListAllMyBuckets`. Remember: explicit `Deny` rules always override `Allow` rules.

### 2. EC2 Instance Unreachable
- **Error**: SSH to EC2 times out, or web request fails to load.
- **Cause**: 
  1. The Security Group inbound rules block port 22/80.
  2. The subnet has no route to the Internet Gateway.
  3. The EC2 instance has no public IP assigned.
- **Fix**: Open target ports (22/80) in the Security Group inbound rules. Check that the public subnet's route table points `0.0.0.0/0` to the Internet Gateway (`igw-xxxx`).

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is the difference between an IAM User and an IAM Role?
  - **A**: An IAM User represents a permanent identity (person or app) with credentials. An IAM Role is an identity that can be assumed temporarily by anyone or any AWS service (like EC2) without using permanent passwords.
- **Q**: What is the SLA durability of AWS S3?
  - **A**: S3 Standard offers **99.999999999% (11 9s)** durability, meaning files are highly protected against data loss by replicating across multiple physical data centers.

### 2. Intermediate Questions
- **Q**: What is the difference between an Application Load Balancer (ALB) and a Network Load Balancer (NLB)?
  - **A**: ALB operates at Layer 7 (Application) and routes traffic based on HTTP fields, paths (`/api`), or query parameters. NLB operates at Layer 4 (Transport) and routes millions of raw TCP/UDP packets with ultra-low latency.
- **Q**: Why would you run an EC2 instance in a private subnet? How does it download software updates?
  - **A**: To protect databases or APIs from direct internet attacks. To download updates, route private subnet egress traffic through a NAT Gateway located in a public subnet.

### 3. Advanced Questions
- **Q**: Explain how Instance Metadata Service version 2 (IMDSv2) protects EC2 from SSRF (Server-Side Request Forgery) attacks.
  - **A**: IMDSv2 requires session-oriented requests. A client must request a token using an HTTP PUT request first before querying metadata (e.g., IAM role credentials). SSRF attackers cannot easily forge PUT headers.
- **Q**: What is the difference between EBS GP2 and GP3 volume types?
  - **A**: GP2 couples storage size with performance (IOPS). To get more performance, you must purchase more disk space. GP3 decouples size and performance, letting you provision storage and IOPS independently to optimize costs.

### 4. Scenario-Based Questions
- **Q**: *"We have an Auto Scaling Group that is continuously scaling out and launching instances, and then immediately terminating them in a loop. What is this, and how do you fix it?"*
  - **A**: This is called **instance flapping** or auto-scaling loop. It typically occurs because new instances are failing their load balancer health checks (due to code crashes, missing configurations, or security group blocks), causing the ASG to think the instance is unhealthy, kill it, and launch a new one. To fix it, suspend the ASG scaling processes, launch a test instance, fix the health check or code issue, and re-enable scaling.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Netflix (Chaos Engineering and S3 Storage)
Netflix utilizes S3 to host its master movie catalogue assets. They run custom algorithms (Chaos Monkey) inside AWS to randomly terminate EC2 instances. This validates that their ASG configuration and ALB routing recover instantly with zero user disruption.

---

## STEP 8: PROJECT

Let's write a script to automatically download backups from S3 and restore a local directory:

```bash
#!/bin/bash
# restore_backup.sh - Restores configuration folder from S3

BUCKET_NAME="my-devops-backup-bucket-90444"
TARGET_DIR="/var/www/html"

echo "=== DOWNLOAD BACKUPS FROM AWS S3 ==="
if aws s3 sync "s3://${BUCKET_NAME}/html-latest" "$TARGET_DIR" --delete; then
    echo "SUCCESS: Sync completed successfully."
else
    echo "CRITICAL: Backup retrieval failed!"
    exit 1
fi
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Create an IAM User using the CLI and download its access credentials.
2. Enable versioning on your S3 bucket.
3. Configure a Security Group rule allowing SSH access only from your machine's public IP address.
4. Mount an EBS volume to a running Ubuntu EC2 instance.
5. Create a target group for an Application Load Balancer.

### Debugging Tasks (5)
1. **Scenario**: You launch an EC2 instance, but it is stuck in the `Pending` state. *Fix*: AWS may have capacity limits in that Availability Zone. Try another subnet zone or change the instance type.
2. **Scenario**: S3 sync fails with `ExpiredToken`. *Fix*: Re-authenticate by refreshing your AWS temporary security token variables.
3. **Scenario**: An application running on EC2 cannot access S3. *Fix*: Attach an IAM Instance Profile containing the IAM role to the EC2 instance.
4. **Scenario**: An ALB returns `503 Service Temporarily Unavailable`. *Fix*: Ensure the backend EC2 instances are registered to the target group and passing health checks.
5. **Scenario**: A private EC2 instance cannot connect to the internet. *Fix*: Check that the private subnet’s route table directs `0.0.0.0/0` to a NAT Gateway located in a public subnet.

---

## STEP 10: REVISION NOTES

### Core AWS CLI Commands
- `aws configure`: Log in to AWS.
- `aws s3 ls`: List S3 buckets.
- `aws s3 sync <src> <dest>`: Synchronize files to/from S3.
- `aws ec2 describe-instances`: List running EC2 servers.
- `aws iam list-users`: List active IAM accounts.
