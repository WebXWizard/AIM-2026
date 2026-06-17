# ☁️ Module 06: AWS Cloud Services (1-Year Mastery)

---

## 1. Concept Explanation
AWS (Amazon Web Services) is a global cloud platform offering on-demand compute, storage, networking, database hosting, and security services on a pay-as-you-go basis.

---

## 2. Architecture
A standard multi-tier high availability architecture on AWS:

```
                          [Route 53 DNS]
                                |
                                v
                    [Application Load Balancer]
                                |
        +-----------------------+-----------------------+
        | Public Subnet (AZ A)  | Public Subnet (AZ B)  |
        v                       v                       v
  [NAT Gateway]           [NAT Gateway]           [Bastion Host]
        |                       |
        +-----------+-----------+-----------------------+
        | Private Subnet (AZ A) | Private Subnet (AZ B) |
        v                       v                       v
  [App Node 1]            [App Node 2]            [RDS Primary DB]
```

---

## 3. Hands-on Practical
### Key Commands
```bash
aws configure                  # Configure AWS CLI credentials and defaults
aws s3 ls                      # List S3 buckets
aws s3 cp file.txt s3://bucket # Copy file to S3 bucket
aws ec2 describe-instances     # Query running virtual servers
```

---

## 4. Production Scenario
### Incident: "Website hosted on EC2 is down. Users receive Connection Timeout."
* **Investigation:**
  1. Check the EC2 instance status in the AWS Console. Ensure it is "Running" and has passed both Status Checks.
  2. Inspect the **Security Group** associated with the instance. Ensure inbound rules allow traffic on port 80 and 443 from `0.0.0.0/0`.
  3. Inspect the VPC **Route Table** for the instance's subnet. Verify that traffic to `0.0.0.0/0` is routed to the **Internet Gateway (IGW)**.
  4. Ensure the instance is inside a subnet that has a public IP address allocated.

---

## 5. Interview Preparation
### Q1: Difference between Security Group and NACL?
* **Security Group:** Operates at the **instance** level. It is **stateful** (if inbound traffic is allowed, outbound response is automatically allowed). Supports only "allow" rules.
* **NACL (Network Access Control List):** Operates at the **subnet** level. It is **stateless** (both inbound and outbound traffic must be explicitly allowed). Supports both "allow" and "deny" rules, processed in order.

### Q2: What is Auto Scaling?
* Auto Scaling monitors your applications and automatically adjusts capacity (adding or removing EC2 instances) to maintain steady, predictable performance at the lowest possible cost based on metrics (like CPU load).

---

## 6. Resume Preparation
* **Resume Point:** "Provisioned highly available multi-AZ cloud infrastructure on AWS utilizing Auto Scaling groups, Application Load Balancers, and RDS databases."
* **Project Idea:** Deploy a static website on AWS S3 with CloudFront CDN distribution and custom SSL certificates.

---

## 7. Common Mistakes
* **Exposing Access Keys:** Committing AWS access credentials to public Git repositories. Always use **IAM Roles** attached to EC2 instances instead of static access keys.
* **Placing DBs in Public Subnets:** Storing secure databases in public subnets with public IP assignments, exposing them to direct scan attacks. Place databases in private subnets.

---

## 8. DevOps Engineer Perspective
* **Monitoring:** Use AWS CloudWatch to monitor resource metrics (CPU, disk, network) and CloudTrail to audit API call logs.
* **Security:** Enforce the principle of least privilege using fine-grained IAM policies and S3 bucket protection policies.
* **Scalability & HA:** Build stateless EC2 configurations to allow Auto Scaling groups to add or remove instances dynamically without impact.

---

## 9. Mini Project: AWS Static Site S3 Deploy
Deploy a static HTML site to AWS S3:
1. Create a bucket:
   ```bash
   aws s3 mb s3://my-devops-master-bucket-site
   ```
2. Enable website configuration:
   ```bash
   aws s3 website s3://my-devops-master-bucket-site --index-document index.html
   ```
3. Upload `index.html`:
   ```bash
   echo "<h1>DevOps Master static hosted site</h1>" > index.html
   aws s3 cp index.html s3://my-devops-master-bucket-site/index.html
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
         "Resource": "arn:aws:s3:::my-devops-master-bucket-site/*"
       }
     ]
   }
   ```
   Apply:
   ```bash
   aws s3api put-bucket-policy --bucket my-devops-master-bucket-site --policy file://policy.json
   ```

---

## 10. Cheat Sheet
* `EBS`: High-performance block storage attached to EC2.
* `EFS`: Shared file storage accessible from multiple EC2 instances concurrently.
* `S3`: Object storage accessible globally via web URLs.
