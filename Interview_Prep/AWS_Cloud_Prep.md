# DevOps Interview Prep: AWS Cloud Services

This module covers core AWS infrastructure components, network isolation, database designs, compute types, container orchestration, and name server resolution.

---

## 🐧 LEVEL 1: BEGINNER QUESTIONS (0-6 MONTHS)

### Q1: What is the difference between a Public Subnet and a Private Subnet?
- **Answer**: 
  - A **Public Subnet** has an active route entry in its Route Table pointing internet traffic (`0.0.0.0/0`) to an Internet Gateway (IGW). Instances launched here get public IPs.
  - A **Private Subnet** has no direct route to the Internet Gateway. Instances launched here get private IPs only and require a NAT Gateway to fetch updates from the internet.

### Q2: What is the purpose of AWS IAM Roles?
- **Answer**: An IAM Role is an identity that does not have permanent credentials (passwords/keys). Instead, it is assumed dynamically by services (like an EC2 instance or Lambda function) using temporary security credentials to grant permissions to interact with other AWS resources (like S3).

### Q3: What is the difference between EBS and S3?
- **Answer**: 
  - **EBS (Elastic Block Store)** is block-level storage. It behaves like a virtual hard drive that must be formatted and mounted to a single EC2 instance for OS/database files.
  - **S3 (Simple Storage Service)** is object-level storage. It behaves like a serverless storage repository accessible from anywhere via HTTP web APIs, offering 11 9s durability.

---

## 🚀 LEVEL 2: JUNIOR QUESTIONS (6-12 MONTHS)

### Q4: Explain the difference between Multi-AZ and Read Replicas in Amazon RDS.
- **Answer**:
  - **Multi-AZ**: Synchronous replication to a standby instance in a second Availability Zone. It is used for **High Availability and Disaster Recovery**. AWS automatically manages CNAME failovers.
  - **Read Replicas**: Asynchronous replication to one or more active replica instances. It is used for **Scalability** to offload read-heavy query workloads (`SELECT` operations).

### Q5: What is the difference between CNAME and Alias records in Route 53?
- **Answer**:
  - **CNAME**: Maps one domain name to another domain name. It cannot be used at the zone apex (e.g. `example.com`).
  - **Alias**: An AWS-specific record that maps a domain name directly to AWS resources (like an ALB or S3 bucket). It is allowed at the zone apex and does not charge DNS query fees.

### Q6: What is the difference between Security Groups and Network ACLs (NACLs)?
- **Answer**:
  - **Security Group**: Statefull, operates at the instance level (NIC), supports only allow rules, and traffic return passes automatically.
  - **NACL**: Stateless, operates at the subnet boundary level, supports both allow and deny rules, and requires explicit rules for both inbound and outbound traffic.

---

## 🛠️ LEVEL 3: SCENARIO-BASED QUESTIONS

### Scenario 1: A web application on EC2 cannot connect to an RDS database. How do you troubleshoot this connection?
- **Answer**:
  1. **Check DB endpoint**: Ensure the app is querying the RDS private DNS endpoint, not localhost.
  2. **Security Group configuration**: Check the RDS Security Group inbound rules. Ensure it allows port 5432/3306 with the source set to the security group ID of the EC2 instance.
  3. **VPC Subnet routing**: Verify that both the EC2 instance and RDS instance are in the same VPC. If they are in different subnets, ensure route tables are correctly mapped.
  4. **Test port directly**: SSH into the EC2 instance and run `nc -zv <rds-dns-endpoint> 5432` to confirm TCP handshake connectivity.

### Scenario 2: You need to deploy a Docker container task in ECS Fargate. The container needs to download environment configurations from S3 on startup. What IAM roles are required?
- **Answer**:
  1. **Task Execution Role**: Used by the ECS Agent itself. It requires permissions to pull the container image from ECR and send logs to CloudWatch.
  2. **Task Role**: Used by the application code *inside* the container. It must have an IAM policy attached allowing `s3:GetObject` on the target S3 bucket config paths.
