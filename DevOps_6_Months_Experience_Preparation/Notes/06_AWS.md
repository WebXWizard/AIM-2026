# ☁️ Module 06: AWS Cloud Services & Virtual Networks

---

## 1. Concept
AWS (Amazon Web Services) is a global cloud platform offering on-demand compute, storage, networking, database hosting, and identity management services. Instead of owning and maintaining physical datacenters, companies lease these virtualized resources on a pay-as-you-go basis.

---

## 2. Why Companies Use It
* **Elasticity & Scalability:** Resources can be automatically provisioned or scaled down in minutes to match application traffic.
* **Low Initial Capital (OpEx vs CapEx):** No upfront costs to buy servers; companies pay only for the compute hours or gigabytes they consume.
* **Security & Compliance:** AWS handles physical security and provides robust tools to configure network isolation, firewalls, and access rules.
* **Global Distribution:** Enables launching resources across multiple geographic Regions and Availability Zones to ensure low latency and high availability.

---

## 3. Real-world Examples
* **Database Storage:** Storing user file uploads in S3 buckets, and using an EC2 instance to run the main web application backend server.
* **Network Segregation:** Restricting database server access to an isolated private subnet, allowing connections *only* from backend servers in a public subnet.

---

## 4. Key Services & CLI Commands
### Core Services
* **EC2 (Elastic Compute Cloud):** Resizable virtual machines.
* **S3 (Simple Storage Service):** Highly durable, scale-out object storage.
* **EBS (Elastic Block Store):** High-performance block storage volumes attached directly to EC2 instances.
* **IAM (Identity and Access Management):** Controls who can access which AWS resources.
* **VPC (Virtual Private Cloud):** An isolated virtual network environment.
* **CloudWatch:** Monitoring and log aggregation service.

### CLI Commands
* `aws configure`: Set up local CLI credentials, region, and format.
* `aws ec2 describe-instances`: Query list of EC2 servers and their states.
* `aws s3 ls`: List S3 buckets or objects.
* `aws s3 cp`: Copy files to or from S3 buckets.

---

## 5. Common Interview Questions
### Q1: EBS vs S3?
* **EBS (Elastic Block Store):** Block storage. It functions like a local hard drive. It can only be mounted to a single EC2 instance at a time (within the same Availability Zone). Ideal for OS boot drives and databases.
* **S3 (Simple Storage Service):** Object storage. Accessible globally via REST APIs or HTTP URLs. It is not attached to an OS directly. It is infinitely scalable and cheaper. Ideal for static files, media assets, and backups.

### Q2: Security Group vs NACL (Network ACL)?
* **Security Group:** Operates at the **instance** level. It is **stateful** (if inbound traffic is allowed on a port, return outbound traffic is automatically allowed). Supports only "allow" rules.
* **NACL:** Operates at the **subnet** level. It is **stateless** (both inbound and outbound traffic must be explicitly configured). Supports both "allow" and "deny" rules, processed in numerical order.

### Q3: Public vs Private Subnet?
* **Public Subnet:** A subnet configured with a route table entry pointing to an **Internet Gateway (IGW)**. Instances inside are assigned public IPs and can communicate directly with the internet.
* **Private Subnet:** A subnet with no route to an Internet Gateway. Instances have only private IPs and cannot be reached directly from the internet. They can access the internet outbound via a **NAT Gateway** located in a public subnet.

### Q4: IAM Role vs IAM User?
* **IAM User:** An identity representing a single user or application with permanent login credentials (passwords or access keys).
* **IAM Role:** An identity with no permanent credentials. It is assumed temporarily by services (such as an EC2 instance running code) to gain permissions to execute specific tasks securely.

---

## 6. Scenario-based Questions
### Scenario 1: Website hosted on EC2 is inaccessible. How do you troubleshoot?
1. **Verify EC2 Status:** Go to AWS console, verify the instance state is "Running" and has passed both Status Checks.
2. **Audit Security Group:** Verify the instance has an inbound security group rule allowing traffic on port 80/443 from `0.0.0.0/0`.
3. **Verify Routing:** Ensure the instance subnet has a route table mapping `0.0.0.0/0` to an attached Internet Gateway.
4. **App Level check:** SSH into the instance. Run `sudo ss -tulpn` to ensure the web server (Nginx/Apache) is running and binding to the correct port.

### Scenario 2: Application on EC2 cannot connect to RDS Database.
1. **Audit RDS Security Group:** Ensure the RDS database Security Group has an inbound rule permitting the EC2 instance's private IP (or its Security Group ID) on the database port (e.g. 5432).
2. **VPC Check:** Ensure both the EC2 instance and RDS are inside the same VPC or have a routing link established (VPC Peering/Transit Gateway).
3. **Subnet check:** Ensure the database is not in a subnet blocking internal traffic from the application subnet.

---

## 7. Troubleshooting Steps
1. **Connection Timeout:** Point your investigation to Network configurations (Security Groups, NACLs, Route Tables, Internet Gateways).
2. **Access Denied (403):** Point your investigation to permissions (IAM policies, S3 bucket policies).
3. **Instance unreachable after system update:** Review Serial logs using "Get System Log" in the AWS EC2 console to check for boot errors.

---

## 8. Hands-on Project: Simple VPC Setup
Create a simple VPC structure:
1. Create a **VPC** with CIDR block `10.0.0.0/16`.
2. Create two **Subnets**:
   * Public Subnet: `10.0.1.0/24`
   * Private Subnet: `10.0.2.0/24`
3. Create an **Internet Gateway (IGW)** and attach it to the VPC.
4. Create a **Route Table** for the Public Subnet, adding a route `0.0.0.0/0` pointing to the IGW. Associate it with the Public Subnet.
5. Launch an EC2 instance inside the Public Subnet to verify connectivity.

---

## 9. Resume Points
* "Provisioned secure and isolated AWS VPC networks featuring public and private subnets, security firewalls, and route tables."
* "Designed secure access controls utilizing IAM roles and policies to enforce the principle of least privilege across services."

---

## 10. Common Mistakes
* **Exposing AWS Access Keys in Git:** Committing credentials files to code repositories. Always run applications using **IAM Roles** attached to EC2 instances to avoid static credentials storage.
* **Putting Database in Public Subnets:** Storing secure database engines in subnets with public IP assignments, exposing them to direct scan attacks. Always place database instances in private subnets.
