# 📋 AWS Cloud Services Revision Notes & Cheat Sheet

A concise quick-reference resource containing AWS global infrastructure, CLI profiles, and core service mappings.

---

## 1. Quick Revision Notes

* **Availability Zones (AZ)**: One or more discrete data centers with redundant power, networking, and connectivity in an AWS Region.
* **Shared Responsibility**: AWS secures hardware and hypervisors ("of" the cloud); customers secure data, IAM, and systems ("in" the cloud).
* **IAM Roles**: Standard identity assumed temporarily by EC2/Lambda to acquire short-lived credentials via STS.
* **NAT Gateway**: Allows private instances outbound internet access while blocking inbound connection initiations.
* **Instance Metadata**: Accessible inside EC2 VMs at `http://169.254.169.254/latest/meta-data/`.

---

## 2. Service Quick Mappings

| Service | Category | Description | Common Use Case |
| :--- | :--- | :--- | :--- |
| **IAM** | Security | Identity Access Management | Managing API keys, roles, and user rights |
| **EC2** | Compute | Elastic Compute Cloud | Provisioning virtual Linux server instances |
| **VPC** | Network | Virtual Private Cloud | Creating isolated private subnet boundaries |
| **S3** | Storage | Simple Storage Service | Storing static web assets, logs, and backups |
| **ELB** | Traffic | Elastic Load Balancer | Distributing user requests to backend servers |
| **RDS** | Database | Relational Database Service | Managed MySQL, Postgres, or Aurora engines |
| **Route 53** | DNS | Domain Name System | Resolving domain hostnames globally |
| **ECR** | Container | Elastic Container Registry | Private registry storing Docker images |

---

## 3. CLI Command Cheatsheet

### IAM Configuration
* `aws configure` - Configure keys, default region, and formats.
* `aws sts get-caller-identity` - Check active credentials identity details.

### Compute (EC2)
* `aws ec2 describe-instances --filters "Name=instance-state-name,Values=running"` - List active VMs.
* `aws ec2 run-instances --image-id <ami> --instance-type t3.micro` - Start a VM.

### Storage (S3)
* `aws s3 ls` - List all buckets in the account.
* `aws s3 cp file.txt s3://my-bucket/` - Copy file to S3 bucket.
* `aws s3 sync local_folder s3://my-bucket/` - Sync directories.

### Container Registry (ECR)
* `aws ecr create-repository --repository-name my-app` - Create registry repository.
* `aws ecr get-login-password --region us-east-1` - Retrieve docker auth token.

---

## 4. Summary

AWS is the leading public cloud provider, virtualizing hardware infrastructure into programmatic APIs. DevOps engineers utilize AWS to design scalable, highly available networks (VPCs), configure compute auto-scaling clusters, and automate secure container storage (ECR).
```
