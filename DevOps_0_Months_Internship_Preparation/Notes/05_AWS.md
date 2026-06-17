# ☁️ Module 05: AWS Cloud Infrastructure

---

## 1. What is it?
Amazon Web Services (AWS) is a secure cloud computing platform providing on-demand infrastructure resources, including computation power (EC2), scalable object storage (S3), network management (VPC), access controls (IAM), and database instances (RDS).

---

## 2. Why is it used?
* **Elasticity:** Scales servers and resources dynamically in response to spikes in user traffic.
* **Cost Efficiency:** Utilizes a pay-as-you-go model, eliminating the large capital expenses of physical datacenters.
* **Global Footprint:** Allows running applications across regions globally to minimize latency.
* **Security Compliance:** Out-of-the-box infrastructure compliance with ISO, PCI, and SOC standards.

---

## 3. Real-world Examples
* **Static Hosting:** Storing static single-page React frontend assets on an S3 Bucket enabled for website hosting.
* **Scalable Web API:** Hosting backend microservices inside Docker containers running on an autoscaling group of EC2 instances.
* **Secret Protection:** Using AWS Systems Manager Parameter Store or Secrets Manager to inject environment credentials securely into workloads.

---

## 4. Important AWS CLI Commands
| Command | Class | Description | Example |
| :--- | :--- | :--- | :--- |
| `aws configure` | Setup | Initialize CLI credentials, region, and formats | `aws configure` |
| `aws s3 ls` | Storage | List local S3 buckets or remote assets | `aws s3 ls s3://company-logs/` |
| `aws s3 cp` | Storage | Copy local files to S3 bucket paths | `aws s3 cp backup.sql s3://my-bucket/` |
| `aws s3 sync` | Storage | Sync local directory tree recursively with S3 | `aws s3 sync ./dist s3://web-bucket` |
| `aws ec2 describe-instances` | Compute | Query info about launched EC2 servers | `aws ec2 describe-instances --output table` |
| `aws ec2 start-instances` | Compute | Power on a specific EC2 server | `aws ec2 start-instances --instance-ids i-1234` |
| `aws iam list-users` | Identity | List all users defined in the IAM directory | `aws iam list-users` |

---

## 5. Interview Questions
### Q1: What is the difference between IAM User, IAM Group, and IAM Role?
* **IAM User**: An entity created in AWS representing a specific person or application client. It has permanent login credentials (password or access/secret keys).
* **IAM Group**: A collection of IAM Users. You assign permissions to the Group, and all users inside it inherit them.
* **IAM Role**: An identity that has no permanent credentials. It is assumed temporarily by services (e.g., an EC2 instance or Lambda) or federated users to perform actions securely under temporary credentials.

### Q2: What is the difference between an AWS Security Group and a Network ACL (NACL)?
* **Security Group**: Operates at the **instance** level (virtual firewall). It is **stateful** (if inbound traffic is allowed on port 22, outbound response is automatically allowed). You can only specify "allow" rules.
* **NACL**: Operates at the **subnet** level. It is **stateless** (both inbound and outbound traffic must be explicitly allowed). Supports both "allow" and "deny" rules, processed in numerical order.

### Q3: What is the purpose of an Internet Gateway (IGW) in a VPC?
* It is a horizontally scaled, redundant, and highly available VPC component that allows communication between instances in your VPC and the internet, enabling public routing.

---

## 6. Hands-on Lab: Launching a Web Server on EC2
1. Launch an Ubuntu 22.04 EC2 instance using the console or CLI.
2. In the Instance **Security Group**, configure:
   * Allow Port 22 (SSH) from "My IP" *only*.
   * Allow Port 80 (HTTP) from "Anywhere" (`0.0.0.0/0`).
3. SSH into the instance:
   ```bash
   chmod 400 key.pem
   ssh -i key.pem ubuntu@<ec2-public-ip>
   ```
4. Install and start Nginx:
   ```bash
   sudo apt-get update
   sudo apt-get install -y nginx
   sudo systemctl start nginx
   ```
5. Navigate to `http://<ec2-public-ip>` in your browser. Verify the "Welcome to nginx!" page loads.

---

## 7. Common Mistakes
* **Exposing Credentials in Code:** Committing access keys to Git. Cloud-sweeping bots actively scan GitHub to find keys and spin up massive crypto-mining EC2 servers.
* **Opening SSH (Port 22) to `0.0.0.0/0`:** Allowing global access to SSH, exposing your instance to malicious brute-force attacks.

---

## 8. Troubleshooting: Unable to connect via SSH (Timeout)
1. Check the EC2 Console to verify the instance state is "Running" and passed both status checks.
2. Check the Inbound Security Group Rules. Verify port 22 is open, and your current local IP has not changed.
3. Check the VPC route table. Ensure there is a route directing `0.0.0.0/0` traffic to the Internet Gateway (`igw-xxxx`).
4. Ensure the instance is inside a **public subnet** (has a public IP address allocated).

---

## 9. Mini Project: AWS Static Site S3 Deploy
Deploy a static HTML site to AWS S3:
1. Create a bucket:
   ```bash
   aws s3 mb s3://my-devops-intern-bucket-site
   ```
2. Enable website configuration:
   ```bash
   aws s3 website s3://my-devops-intern-bucket-site --index-document index.html
   ```
3. Upload `index.html`:
   ```bash
   echo "<h1>DevOps Intern static hosted site</h1>" > index.html
   aws s3 cp index.html s3://my-devops-intern-bucket-site/index.html
   ```
4. Set Bucket Policy for public access (`policy.json`):
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Sid": "PublicRead",
         "Effect": "Allow",
         "Principal": "*",
         "Action": "s3:GetObject",
         "Resource": "arn:aws:s3:::my-devops-intern-bucket-site/*"
       }
     ]
   }
   ```
   Apply:
   ```bash
   aws s3api put-bucket-policy --bucket my-devops-intern-bucket-site --policy file://policy.json
   ```

---

## 10. Resume Points
* "Provisioned secure, scalable AWS infrastructure (EC2, S3, IAM) utilizing least privilege access control groups."
* "Designed and maintained VPC networks featuring segregated public subnets and internet gateways for hosting web applications."
