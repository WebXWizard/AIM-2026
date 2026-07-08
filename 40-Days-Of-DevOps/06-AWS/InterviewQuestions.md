# ❓ Phase 6 Interview Questions: AWS Cloud (100+ Questions)

This compilation contains 100+ AWS cloud infrastructure interview questions and answers, covering networking, identity access, scaling, and container hosting.

---

## 📂 Section 1: IAM & Security (1–25)

#### 1. What is AWS IAM?
Identity and Access Management (IAM) is a web service that helps you securely control access to AWS resources. You use IAM to control who is authenticated (signed in) and authorized (has permissions) to use resources.

#### 2. What is the difference between an IAM User and an IAM Role?
* **IAM User**: Represents a specific person or application with long-term credentials (password, access keys) and persistent permissions.
* **IAM Role**: An identity with permission policies that determine what the role can do. It does not have long-term credentials; instead, it is assumed dynamically by users, applications, or AWS services (like EC2) to obtain temporary credentials.

#### 3. What is an IAM Group?
A collection of IAM users. It allows you to specify permissions for multiple users at once, making it easier to manage user permissions.

#### 4. Explain the difference between AWS-managed, Customer-managed, and Inline Policies.
* **AWS-managed Policy**: Created and administered by AWS. They cannot be modified by the customer (e.g., `AdministratorAccess`).
* **Customer-managed Policy**: Custom policies created by the user within their AWS account, offering fine-grained control and reusability.
* **Inline Policy**: A policy embedded directly within a single user, group, or role. It has a strict 1-to-1 relationship with that identity and cannot be shared.

#### 5. What is the Principle of Least Privilege?
A security best practice where users and applications are granted only the minimum permissions necessary to perform their required tasks, minimizing security risks.

#### 6. What is a Trust Policy in IAM?
A JSON policy associated with an IAM Role that defines *who* (which principal, such as an EC2 service, account, or federated user) is allowed to assume the role.

#### 7. How does AWS evaluate IAM Policies?
AWS evaluates policies using these rules:
1. By default, all requests are implicitly denied.
2. An explicit allow overrides default implicit denies.
3. An explicit deny in any policy overrides any allows.

#### 8. What is Multi-Factor Authentication (MFA)?
An access control security feature that requires a user to present two or more credentials (e.g., password + dynamic code from a hardware or software token) to authenticate.

#### 9. What are Access Keys and Secret Access Keys?
Long-term credentials used to authenticate programmatic requests to the AWS CLI, SDKs, or APIs.

#### 10. Why should you never write AWS Access Keys directly in source code or Dockerfiles?
If the code is pushed to public repositories (like GitHub), attackers can scan for keys and use them to spin up resources, causing security breaches and high bills.

#### 11. What is AWS STS?
Security Token Service (STS) is a web service that enables you to request temporary, limited-privilege credentials for IAM users or federated users.

#### 12. What is an IAM Instance Profile?
A container for an IAM role that you use to pass role permissions to an EC2 instance during launch, allowing application code on the instance to make secure API requests.

#### 13. How do you rotate AWS Access Keys?
1. Create a second active key.
2. Update all client configurations to use the new key.
3. Deactivate the old key and verify applications still work.
4. Delete the old key.

#### 14. What is a Service Control Policy (SCP)?
A policy used in AWS Organizations to specify the maximum available permissions for member accounts, acting as a guardrail. SCPs cannot grant permissions but can restrict them, overriding local IAM configurations.

#### 15. What is AWS KMS?
Key Management Service (KMS) is a managed service that makes it easy for you to create and control the cryptographic keys used to encrypt your data across AWS services.

#### 16. Explain the difference between Symmetric and Asymmetric KMS keys.
* **Symmetric Key**: Uses a single 256-bit key for both encryption and decryption.
* **Asymmetric Key**: Consists of a public key (used to encrypt) and a private key (held by KMS, used to decrypt).

#### 17. What is AWS CloudTrail?
A service that provides a history of AWS API calls made within your account, enabling security analysis, resource change tracking, and compliance auditing.

#### 18. What is the difference between AWS CloudTrail and AWS Config?
* **CloudTrail** records *who* did what (API call log history).
* **AWS Config** records *what* the configuration state of a resource looks like over time (compliance and inventory tracking).

#### 19. What is AWS Organizations?
An account management service that enables you to consolidate multiple AWS accounts into an organization that you create and centrally manage.

#### 20. What is a Cross-Account Role?
An IAM role that allows users from one AWS account to assume permissions and perform actions inside a completely different AWS account.

#### 21. How do you restrict access to an S3 bucket to a specific IP address range?
Add a condition block (`NotIpAddress` or `IpAddress`) within the S3 Bucket Policy JSON:
```json
"Condition": {
    "NotIpAddress": {"aws:SourceIp": "203.0.113.0/24"}
}
```

#### 22. What is a Resource-based Policy?
A policy attached directly to a resource (like an S3 bucket or KMS key) defining who has access to it, rather than attaching permissions to an IAM identity.

#### 23. What is AWS WAF?
Web Application Firewall (WAF) is a web application firewall that helps protect your web applications or APIs against common web exploits and bots.

#### 24. What is AWS Shield?
A managed Distributed Denial of Service (DDoS) protection service that safeguards applications running on AWS. (Shield Standard is free; Shield Advanced provides dedicated protection).

#### 25. What is AWS Secrets Manager?
A service that helps you protect secrets needed to access your applications, services, and IT resources. It supports automatic secret rotation.

---

## 🌐 Section 2: VPC & Cloud Networking (26–50)

#### 26. What is an AWS VPC?
Virtual Private Cloud (VPC) is a logically isolated section of the AWS Cloud where you can launch AWS resources in a virtual network that you define.

#### 27. What is a subnet?
A segment or range of IP addresses within a VPC. Subnets are tied to a specific Availability Zone.

#### 28. What is the difference between a Public Subnet and a Private Subnet?
* **Public Subnet**: Has a route in its route table pointing to an Internet Gateway (IGW), allowing resources to communicate directly with the internet.
* **Private Subnet**: Does not have a route pointing to an IGW. Resources cannot be accessed directly from the public internet.

#### 29. What is an Internet Gateway (IGW)?
A horizontally scaled, redundant, and highly available VPC component that allows communication between instances in your VPC and the internet.

#### 30. What is a NAT Gateway?
Network Address Translation (NAT) Gateway allows instances in a private subnet to connect to the internet or other AWS services, but prevents the internet from initiating connections with those instances.

#### 31. Why should you place a NAT Gateway in a Public Subnet instead of a Private Subnet?
A NAT Gateway requires a public IP address (Elastic IP) and must route traffic out to the internet through an Internet Gateway. It cannot perform this function if placed in a private subnet.

#### 32. What is a Route Table?
A set of routing rules used to determine where network traffic from your subnet or gateway is directed.

#### 33. Explain the difference between Security Groups and Network ACLs (NACLs).
* **Security Group**: Operates at the instance level (hypervisor). It is **stateful** (return traffic is automatically allowed). It supports "allow" rules only.
* **Network ACL**: Operates at the subnet level. It is **stateless** (you must write explicit rules for inbound and outbound traffic). It supports both "allow" and "deny" rules, evaluated in numerical order.

#### 34. Can you block a specific IP address using a Security Group?
No. Security Groups only support "allow" rules. To block a specific IP address, you must use a Network ACL (NACL) deny rule.

#### 35. What is VPC Peering?
A networking connection that allows you to route traffic between two VPCs privately using private IP addresses. The VPCs can be in different AWS accounts or regions.

#### 36. What is a Transit Gateway?
A network transit hub that connects VPCs and on-premises networks, acting as a cloud router. It simplifies network topologies compared to complex VPC peering meshes.

#### 37. What is a VPC Endpoint?
A private connection that enables you to privately connect your VPC to supported AWS services (like S3 or DynamoDB) without requiring an internet gateway, NAT gateway, or public IP address.

#### 38. Explain the difference between an Interface Endpoint and a Gateway Endpoint.
* **Gateway Endpoint**: A target route table entry used only for S3 and DynamoDB. It is free.
* **Interface Endpoint**: Uses an Elastic Network Interface (ENI) with a private IP address from your subnet range, powered by AWS PrivateLink. It supports most AWS services and is billed hourly.

#### 39. What is VPC Flow Logs?
A feature that enables you to capture information about the IP traffic going to and from network interfaces in your VPC, storing logs in CloudWatch Logs or S3.

#### 40. What is AWS Direct Connect?
A cloud service solution that establishes a dedicated, private network connection from your on-premises data center to AWS, bypassing the public internet.

#### 41. What is a Virtual Private Gateway (VGW)?
The VPN concentrator on the AWS side of a Site-to-Site VPN connection attached to your VPC.

#### 42. Explain Cidr block overlapping.
You cannot peer or connect two VPCs if their IP CIDR blocks overlap (e.g., both are `10.0.0.0/16`), as routers cannot determine where to route packets.

#### 43. How many IP addresses are reserved by AWS in each subnet?
AWS reserves **5** IP addresses in each subnet:
- `.0`: Network address.
- `.1`: VPC router.
- `.2`: DNS server.
- `.3`: Reserved for future use.
- `.255`: Broadcast address.

#### 44. What is Elastic IP (EIP)?
A static, public IPv4 address designed for dynamic cloud computing, associated with your AWS account.

#### 45. What is an Elastic Network Interface (ENI)?
A logical networking component in a VPC that represents a virtual network card, having MAC and IP addresses.

#### 46. What is Route 53?
AWS's highly available and scalable cloud Domain Name System (DNS) web service.

#### 47. Explain Route 53 Latency-based Routing vs. Geolocation Routing.
* **Latency-based Routing**: Routes users to the AWS region that provides the lowest network latency.
* **Geolocation Routing**: Routes users based on their physical geographic location (e.g., routing European users to a European server).

#### 48. What is a Route 53 Alias Record?
An AWS-specific extension to DNS that acts like a CNAME record but can be used at the zone apex (root domain, e.g., `example.com`) without performance penalties, resolving directly to AWS resources (like ALBs).

#### 49. What is a Route 53 Hosted Zone?
A container for DNS records that defines how traffic is routed for a domain name (e.g., public hosted zone for internet routing).

#### 50. Explain DNS Split-Horizon using Route 53.
Having a public hosted zone and a private hosted zone for the same domain name, resolving queries to public IPs for external users and private IPs for internal VPC resources.

---

## 💻 Section 3: Compute, Storage & Scalability (51–75)

#### 51. What is an EC2 Instance?
Elastic Compute Cloud (EC2) provides resizable, virtual compute servers (VMs) in the AWS Cloud.

#### 52. What is an AMI (Amazon Machine Image)?
A pre-configured template containing the OS, application server, and configurations needed to launch an EC2 instance.

#### 53. Explain the difference between On-Demand, Reserved, and Spot Instances.
* **On-Demand**: Pay for compute capacity by the second/hour with no long-term commitment.
* **Reserved**: Commit to a 1 or 3-year term for a specific instance type, receiving up to a 72% discount.
* **Spot**: Bid on unused EC2 capacity at discounts up to 90%. However, AWS can terminate Spot instances with a 2-minute warning if they need the capacity back.

#### 54. What is the difference between EBS and Instance Store?
* **EBS**: Persistent, network-attached block storage. Data survives instance stops/terminations.
* **Instance Store**: Ephemeral physical storage directly attached to the host server. Data is lost if the instance stops or terminates.

#### 55. What is an Application Load Balancer (ALB)?
A Layer 7 load balancer that routes traffic to target groups based on HTTP/HTTPS request parameters (e.g., URL paths, headers).

#### 56. What is a Network Load Balancer (NLB)?
A Layer 4 load balancer that routes TCP/UDP traffic based on IP protocol details. It is ultra-high performance, capable of handling millions of requests per second with ultra-low latency.

#### 57. What is target group health check?
An automated ping sent by the load balancer to target EC2 instances to verify they are active. If an instance fails checks, the load balancer stops routing traffic to it.

#### 58. What is Sticky Sessions (Session Affinity)?
An ALB feature that binds a user's session to a specific target EC2 instance, routing all subsequent requests from that user to the same instance.

#### 59. What is Auto Scaling?
A service that automatically adjusts compute capacity (scaling EC2 instances up or down) to maintain steady, predictable performance at the lowest possible cost.

#### 60. Explain Scaling Out vs. Scaling In.
* **Scaling Out**: Adding more instances to handle increased load.
* **Scaling In**: Terminating instances when traffic decreases to save costs.

#### 61. Explain Scaling Up (Vertical) vs. Scaling Out (Horizontal).
* **Vertical (Scale Up)**: Upgrading an existing instance to a larger size (more CPU/RAM).
* **Horizontal (Scale Out)**: Adding more instances of the same size.

#### 62. What is an Auto Scaling Launch Template?
A configuration template containing EC2 parameters (AMI ID, instance type, key pair, security groups) that the Auto Scaling Group uses to spin up new instances.

#### 63. What is an S3 bucket?
A container for objects (files) stored in Amazon S3. Bucket names must be globally unique across all AWS accounts.

#### 64. Explain S3 Storage Classes.
* **S3 Standard**: High durability, availability, and active access.
* **S3 Standard-IA (Infrequent Access)**: Lower storage cost, but retrieval charges apply.
* **S3 Glacier Flexible/Deep Archive**: Low-cost archiving. Retrieval times range from minutes to hours.

#### 65. What is S3 Object Versioning?
A feature that allows you to keep multiple versions of an object in the same bucket, protecting against accidental deletions or overwrites.

#### 66. How does S3 Lifecycle Management work?
Rules that automate the movement of objects to lower-cost storage classes (e.g., Standard to Glacier) or permanently delete them after a set number of days.

#### 67. What is CloudWatch?
A monitoring and management service that collects system metrics, logs, and events, allowing you to set alarms and visualize resource utilization.

#### 68. What is the difference between CloudWatch Metrics and CloudWatch Logs?
* **Metrics**: Numerical data points representing resource performance (e.g., CPU Utilization %, Disk Writes).
* **Logs**: Text-based log streams collected from applications, OS, or AWS services.

#### 69. What is CloudWatch Alarms?
A feature that monitors a single metric over a specified time period and performs actions (like sending SNS alerts or trigger Auto Scaling) if the metric crosses a threshold.

#### 70. What is AWS CloudFormation?
An Infrastructure as Code (IaC) service that allows you to define and provision AWS resources declaratively using JSON or YAML templates.

#### 71. What is Elastic Container Registry (ECR)?
A fully managed Docker container registry that makes it easy for developers to store, manage, and deploy Docker container images.

#### 72. Explain the difference between ECS and EKS.
* **ECS (Elastic Container Service)**: AWS's highly opinionated, proprietary container orchestration service. It is deeply integrated with AWS resources.
* **EKS (Elastic Kubernetes Service)**: AWS's managed Kubernetes service, providing standard Kubernetes API compatibility.

#### 73. What is AWS Fargate?
A serverless compute engine for containers that works with both ECS and EKS, eliminating the need to provision or manage EC2 server nodes.

#### 74. What is Elastic File System (EFS)?
A fully managed, shareable file system that can be mounted simultaneously by hundreds of EC2 instances across multiple AZs (POSIX compliant, equivalent to NFS).

#### 75. Explain AWS Lambda.
A serverless, event-driven compute service that lets you run code for virtually any type of application or backend service without provisioning or managing servers.

---

## 🏗️ Section 4: Advanced Systems Architecture (76–100+)

#### 76. How do you design a highly available application on AWS?
Deploy the application across multiple Availability Zones (AZs) behind an Application Load Balancer, using an Auto Scaling Group, and using multi-AZ database configurations.

#### 77. What is an Availability Zone (AZ)?
One or more discrete data centers with redundant power, networking, and connectivity in an AWS Region.

#### 78. What is an AWS Region?
A physical geographic location in the world where AWS clusters data centers (containing multiple AZs).

#### 79. Explain S3 Transfer Acceleration.
An S3 feature that enables fast, easy, and secure transfers of files over long distances by routing traffic through AWS Edge Locations using Amazon CloudFront's globally optimized network.

#### 80. What is Amazon CloudFront?
A fast Content Delivery Network (CDN) service that securely delivers data, videos, applications, and APIs to customers globally with low latency using Edge Locations.

#### 81. What is an Edge Location?
A site that CloudFront uses to cache copies of your content closer to your users for fast delivery.

#### 82. Explain the difference between RDS and DynamoDB.
* **RDS**: A managed relational database service supporting SQL engines (MySQL, PostgreSQL).
* **DynamoDB**: A fully managed, serverless, single-digit millisecond latency NoSQL key-value database.

#### 83. What is RDS Multi-AZ deployment?
Creates a synchronous standby replica database in a different Availability Zone. In case of primary failure, AWS automatically fails over to the standby instance to prevent downtime.

#### 84. What is an RDS Read Replica?
An asynchronous copy of the primary database used to offload read traffic, improving application performance. It can be promoted to a primary database if needed.

#### 85. What is AWS Systems Manager (SSM) Session Manager?
A capability that lets you manage EC2 instances securely through an interactive one-click browser-based shell or AWS CLI, without needing an inbound port 22 or SSH keys.

#### 86. How does SSM Session Manager connect without SSH port 22?
An SSM Agent installed on the EC2 instance initiates an outbound connection to the Systems Manager API endpoint, establishing a secure tunnel.

#### 87. What is AWS Elastic Beanstalk?
An easy-to-use Platform as a Service (PaaS) that automates deployment, provisioning, load balancing, scaling, and health monitoring of applications.

#### 88. What is the AWS Shared Responsibility Model?
A framework defining security obligations:
- **AWS** is responsible for security *of* the cloud (physical infrastructure, virtualization layer).
- **The Customer** is responsible for security *in* the cloud (data encryption, OS patching, IAM policies, firewall rules).

#### 89. How do you patch the OS of a fleet of EC2 instances automatically?
Use AWS Systems Manager (SSM) Patch Manager to define patch baselines and schedule maintenance windows.

#### 90. Explain S3 Object Lock.
A feature that stores objects using a write-once-read-many (WORM) model, preventing objects from being deleted or overwritten for a fixed retention period, useful for compliance.

#### 91. What is AWS Transit Gateway?
A network transit hub used to interconnect VPCs and on-premises networks, simplifying routing.

#### 92. What is AWS Backup?
A fully managed backup service that makes it easy to centralize and automate the backup of data across AWS services.

#### 93. Explain S3 CORS (Cross-Origin Resource Sharing).
A configuration that defines web applications loaded in one domain to interact with resources in an S3 bucket (e.g. loading web fonts).

#### 94. What is Amazon Aurora?
A MySQL and PostgreSQL-compatible relational database built for the cloud, offering up to 5x the throughput of standard MySQL.

#### 95. What is Aurora Serverless?
An on-demand, auto-scaling configuration for Amazon Aurora where the database automatically starts up, shuts down, and scales capacity up or down based on application load.

#### 96. What is a Placement Group in EC2?
A logical grouping of instances within a single AZ to achieve low-latency network performance (Cluster), or spread across hardware to reduce correlation failures (Spread).

#### 97. Explain the difference between S3 Presigned URLs and CloudFront Signed URLs.
* **S3 Presigned URL**: Grants temporary access to specific S3 objects using the permissions of the IAM user who generated it.
* **CloudFront Signed URL**: Grants temporary access to files distributed through CloudFront, regardless of the origin, using a key pair.

#### 98. What is Amazon ElastiCache?
A fully managed in-memory data store and cache service, supporting Memcached and Redis, used to speed up database queries.

#### 99. Explain AWS CloudMap.
A cloud resource discovery service that lets you define custom names for application resources (like microservices) and automatically tracks their locations and health.

#### 100. What is AWS Budget?
A tool that lets you set custom budgets that alert you when your costs or usage exceed (or are forecasted to exceed) your budgeted amount.

#### 101. What is the AWS Price Calculator?
A web tool used to estimate the monthly costs of running planned AWS architectures.
