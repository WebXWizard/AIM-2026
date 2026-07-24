# 🚀 Project 02: Infrastructure Automation Using Terraform

Welcome! This is your complete, working hands-on project for **Project No. 02**.

---

## 📂 Project Structure

| File | Purpose |
| :--- | :--- |
| [`provider.tf`](file:///c:/Users/hp/Desktop/AIM-2026/terraform-aws-project2/provider.tf) | Connects Terraform to your AWS account |
| [`variables.tf`](file:///c:/Users/hp/Desktop/AIM-2026/terraform-aws-project2/variables.tf) | Configurable settings (Region, CIDRs, Instance Type) |
| [`vpc.tf`](file:///c:/Users/hp/Desktop/AIM-2026/terraform-aws-project2/vpc.tf) | Builds VPC, Subnet, Internet Gateway & Route Tables |
| [`security_groups.tf`](file:///c:/Users/hp/Desktop/AIM-2026/terraform-aws-project2/security_groups.tf) | Firewall rules (Ports 80 HTTP, 443 HTTPS, 22 SSH) |
| [`iam.tf`](file:///c:/Users/hp/Desktop/AIM-2026/terraform-aws-project2/iam.tf) | Security IAM Role & S3 Read-Only Policy |
| [`ec2.tf`](file:///c:/Users/hp/Desktop/AIM-2026/terraform-aws-project2/ec2.tf) | Boots Ubuntu Server & automatically starts Nginx Web Server |
| [`outputs.tf`](file:///c:/Users/hp/Desktop/AIM-2026/terraform-aws-project2/outputs.tf) | Prints your Server Public IP and Website Link |

---

## ⚡ How to Run This Project Step-by-Step

### Prerequisites
1. Ensure **Terraform** is installed on your machine (`terraform -v`).
2. Ensure **AWS CLI** is configured with your credentials (`aws configure`).

---

### Step 1: Open Terminal in this Folder
```bash
cd c:/Users/hp/Desktop/AIM-2026/terraform-aws-project2
```

### Step 2: Initialize Terraform
```bash
terraform init
```
*This downloads the AWS plugin.*

### Step 3: Validate Code
```bash
terraform validate
```
*Ensures there are no syntax errors in the code.*

### Step 4: Preview What Will Be Built
```bash
terraform plan
```
*Shows a list of resources about to be created.*

### Step 5: Build Everything on AWS!
```bash
terraform apply -auto-approve
```
*Wait ~1-2 minutes! Terraform will output your website URL like `http://54.204.xxx.xxx`.*

### Step 6: Destroy Infrastructure (When Done)
To avoid any unexpected charges on your AWS account after testing:
```bash
terraform destroy -auto-approve
```
