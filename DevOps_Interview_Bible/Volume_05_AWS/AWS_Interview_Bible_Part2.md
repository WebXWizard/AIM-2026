# 📘 DevOps Interview Bible - Volume 5: AWS (Part 2: Q71 to Q140)

> **Domain:** AWS VPC Networking, S3 Object Storage, CloudFront CDN, Route 53 & Managed Databases (RDS, Aurora, DynamoDB)  
> **Target Audience:** Junior to Lead DevOps / Cloud Engineers / SREs  
> **Contents:** Questions 71 - 140

---

## 📑 Table of Contents (Part 2)
- [Section 6: AWS VPC Networking Architecture (Q71 - Q90)](#section-6-aws-vpc-networking-architecture-q71---q90)
- [Section 7: AWS S3 (Simple Storage Service) Deep Dive (Q91 - Q110)](#section-7-aws-s3-simple-storage-service-deep-dive-q91---q110)
- [Section 8: AWS CloudFront CDN & Route 53 DNS (Q111 - Q125)](#section-8-aws-cloudfront-cdn--route-53-dns-q111---q125)
- [Section 9: AWS Managed Databases (RDS, Aurora, DynamoDB, ElastiCache) (Q126 - Q140)](#section-9-aws-managed-databases-rds-aurora-dynamodb-elasticache-q126---q140)

---

## Section 6: AWS VPC Networking Architecture (Q71 - Q90)

### Q71: What is an AWS VPC (Virtual Private Cloud)?
**Answer:**
A VPC is a logically isolated virtual network dedicated to your AWS account within an AWS Region. You complete control over IP ranges, subnets, routing, internet gateways, and security firewalls.

---

### Q72: What is the maximum recommended CIDR block size for a VPC?
**Answer:**
Block sizes between `/16` (65,536 IPs) and `/28` (16 IPs). Standard production VPC uses **`10.0.0.0/16`**.

---

### Q73: Explain Public Subnet vs Private Subnet vs Database Subnet.
**Answer:**

```text
[ VPC: 10.0.0.0/16 ]
   ├── Public Subnet (10.0.1.0/24)  ---> Has Route to Internet Gateway (IGW) [ALBs, Bastion]
   ├── Private Subnet (10.0.2.0/24) ---> Has Route to NAT Gateway [App Web Servers]
   └── DB Subnet (10.0.3.0/24)      ---> NO Internet Route [RDS PostgreSQL / Aurora]
```

---

### Q74: What is Internet Gateway (IGW)?
**Answer:**
A horizontally scalable, redundant VPC component that allows communication between public subnet instances and the public internet.

---

### Q75: What is NAT Gateway vs NAT Instance?
**Answer:**
* **NAT Gateway (Managed):** Redundant managed AWS service providing up to 100 Gbps bandwidth. No maintenance.
* **NAT Instance (EC2):** Self-managed EC2 instance running NAT software. Requires manual patching and scaling.

---

### Q76: What is a VPC Route Table?
**Answer:**
A set of rules (routes) used to determine where network traffic from your subnet is directed.
* Example Route: `0.0.0.0/0 -> igw-xxxx` (Public Internet).

---

### Q77: Explain Security Group vs Network ACL (NACL) in VPC.
**Answer:**

| Feature | Security Group (SG) | Network ACL (NACL) |
| :--- | :--- | :--- |
| **Bound To** | Instance / Network Interface (ENI) | Subnet Boundary |
| **State** | **Stateful** (Return traffic auto-allowed) | **Stateless** (Must allow return traffic explicitly) |
| **Rules** | Supports **ALLOW** rules only | Supports **ALLOW** and **DENY** rules |
| **Evaluation** | Evaluates all rules before allowing | Evaluates rules in strict numerical order (100, 200) |

---

### Q78: What is VPC Endpoints (Interface Endpoint vs Gateway Endpoint)?
**Answer:**
VPC Endpoints allow private subnet instances to access AWS services (S3, DynamoDB, KMS) privately **without traversing the public internet or using a NAT Gateway**!

* **Gateway Endpoint (Free):** Supports **S3** and **DynamoDB**. Uses target route table entry.
* **Interface Endpoint (AWS PrivateLink - Paid):** Uses Private IP Elastic Network Interface (ENI) powered by AWS PrivateLink for services like SQS, ECR, KMS.

---

### Q79: What is VPC Peering and what are its limitations?
**Answer:**
Connects two VPCs using AWS private network infrastructure.
* **Limitations:**
  1. **No Overlapping CIDRs:** VPC CIDRs must not overlap.
  2. **Non-Transitive:** If VPC A is peered with B, and B with C, A CANNOT talk to C unless a direct A-to-C peering is created!

---

### Q80: What is AWS Transit Gateway?
**Answer:**
A regional network transit hub that connects hundreds of VPCs, AWS accounts, and on-premises VPN networks via a simplified hub-and-spoke model.

---

### Q81: What is AWS VPN (Site-to-Site VPN vs Client VPN)?
**Answer:**
* **Site-to-Site VPN:** IPsec VPN tunnel connecting corporate Data Center router to AWS VPC.
* **Client VPN:** OpenVPN-based client software allowing remote employees to securely access private VPC resources.

---

### Q82: What is AWS Direct Connect (DX)?
**Answer:**
Dedicated private physical fiber connection (1 Gbps to 100 Gbps) directly from corporate Data Center to AWS, bypassing the public internet for consistent high throughput.

---

### Q83: What is VPC Flow Logs and how do you analyze them?
**Answer:**
Captures IP traffic flow metadata (Accepted/Rejected packets, Source IP, Destination IP, Port) passing through VPC network interfaces. Streamed to **CloudWatch Logs** or **S3 (analyzed via Athena)**.

---

### Q84: How do you troubleshoot a private EC2 instance unable to run `apt update`?
**Answer:**
1. Check if subnets are private and have a Route Table entry `0.0.0.0/0 -> nat-gateway-id`.
2. Check if NAT Gateway is located in a **Public Subnet** with an assigned Elastic IP.
3. Check Security Group outbound rules (`0.0.0.0/0` allowed).
4. Check NACL outbound and inbound ephemeral port (`1024-65535`) rules.

---

### Q85: What is Egress-Only Internet Gateway?
**Answer:**
Stateful gateway allowing **IPv6** traffic originating from private subnet instances out to internet, while blocking incoming IPv6 connections.

---

### Q86: What is VPC Bastion Host (Jump Box)?
**Answer:**
A hardened EC2 instance located in a Public Subnet used as an entry point for administrators to SSH into EC2 instances residing in Private Subnets.

---

### Q87: What is AWS PrivateLink?
**Answer:**
Provides private connectivity between VPCs, AWS services, and on-prem networks without exposing traffic to the public internet using private IP ENIs.

---

### Q88: How do you prevent overlapping IP addresses in enterprise VPC designs?
**Answer:**
Assign unique IP blocks per region/environment (e.g. `10.1.0.0/16` for Dev, `10.2.0.0/16` for Prod, `10.3.0.0/16` for On-Prem).

---

### Q89: What is AWS IPAM (IP Address Manager)?
**Answer:**
Automated planning, tracking, and monitoring of IP address space across multi-account AWS Organizations.

---

### Q90: How do you block a specific malicious IP address trying to attack your AWS server?
**Answer:**
Add a **DENY rule** in the subnet's **Network ACL (NACL)** for that specific IP (Security Groups do NOT support Deny rules!).

---

## Section 7: AWS S3 (Simple Storage Service) Deep Dive (Q91 - Q110)

### Q91: What is AWS S3?
**Answer:**
S3 is an object storage service providing industry-leading durability (**99.999999999% - 11 9s**) and scale for storing files (objects) up to 5TB each.

---

### Q92: Explain S3 Storage Classes.
**Answer:**

```text
Frequent Access ---> S3 Standard
Infrequent Access -> S3 Standard-IA (Lower storage cost, retrieval fee)
Archive Data ------> S3 Glacier Flexible / Deep Archive (Lowest cost, hours retrieval)
Dynamic Workloads -> S3 Intelligent-Tiering (Auto-moves files based on access)
```

---

### Q93: What is S3 Intelligent-Tiering?
**Answer:**
Automatically moves objects between 4 access tiers based on changing access patterns without operational overhead or retrieval fees.

---

### Q94: What is S3 Bucket Policy vs IAM Policy vs Object ACL?
**Answer:**
* **IAM Policy:** Attached to IAM User/Role defining what AWS services/buckets they can access.
* **S3 Bucket Policy:** Resource-based policy attached directly to an S3 bucket (e.g., enforcing HTTPS or blocking unencrypted uploads).
* **S3 ACL:** Legacy fine-grained permission mechanism (Deprecated - Use Bucket Policies instead).

---

### Q95: How do you enforce S3 Bucket Encryption at Rest?
**Answer:**
S3 enables Server-Side Encryption (SSE-S3) automatically by default. You can enforce KMS key encryption (`SSE-KMS`) via bucket policy.

---

### Q96: What is S3 Versioning?
**Answer:**
Keeps multiple versions of an object in the same bucket. Protects against accidental deletion or overwriting (deleting an object creates a Delete Marker; reverting restores previous version).

---

### Q97: What is S3 Lifecycle Rules?
**Answer:**
Automated transition of objects to lower-cost storage classes (e.g., move to Glacier after 30 days) and automatic deletion after expiration period (e.g., delete logs after 90 days).

---

### Q98: How do you block all public access to S3 buckets?
**Answer:**
Enable **S3 Block Public Access** setting at account level or bucket level.

---

### Q99: What is S3 Presigned URL?
**Answer:**
A temporary cryptographically signed URL generated by an IAM user allowing unauthorized users to upload or download a specific object for a limited time (e.g. 15 mins).

---

### Q100: What is S3 Multipart Upload?
**Answer:**
Uploads large files (recommended for files $>100$MB, mandatory for $>5$GB) in parallel chunks, improving speed and resilience to network failures.

---

### Q101: What is S3 Cross-Region Replication (CRR) vs Same-Region Replication (SRR)?
**Answer:**
* **CRR:** Automatically replicates objects asynchronously to a bucket in a different AWS region (for Disaster Recovery / Compliance). Requires Versioning enabled.
* **SRR:** Replicates objects within the same region (for log aggregation).

---

### Q102: What is S3 Object Lock (WORM - Write Once Read Many)?
**Answer:**
Prevents object deletion or alteration for a fixed retention period. Used for strict regulatory compliance.

---

### Q103: What is S3 Select & Glacier Select?
**Answer:**
Allows executing SQL queries directly on S3 objects (CSV, JSON, Parquet) to retrieve ONLY required subset data, saving bandwidth and query time.

---

### Q104: How do you host a Static Website on S3?
**Answer:**
1. Enable **Static Website Hosting** in bucket properties.
2. Configure `index.html` and `error.html`.
3. Add public read bucket policy.
4. *Best Practice:* Serve via **CloudFront CDN** with Origin Access Control (OAC) to keep S3 bucket private!

---

### Q105: What is S3 Event Notifications?
**Answer:**
Triggers an event notification to **AWS Lambda**, **SQS**, or **SNS** whenever an object is created, deleted, or restored.

---

### Q106: What is S3 Transfer Acceleration?
**Answer:**
Accelerates uploads over long distances by leveraging AWS CloudFront Edge Locations to route traffic over AWS optimized backbone fiber network.

---

### Q107: What is S3 Storage Lens?
**Answer:**
Analytics tool providing organization-wide visibility into object storage usage, cost optimization opportunities, and security protection metrics.

---

### Q108: What is consistency model of S3?
**Answer:**
S3 provides **Strong Read-After-Write Consistency** for PUTs and DELETEs of objects in all AWS regions.

---

### Q109: How do you host private media on S3 accessible ONLY via CloudFront?
**Answer:**
Configure **CloudFront Origin Access Control (OAC)** and restrict S3 Bucket Policy to allow access ONLY from the CloudFront Service Principal (`cloudfront.amazonaws.com`).

---

### Q110: How do you optimize cost for an S3 bucket storing petabytes of raw log data?
**Answer:**
1. Enable S3 Lifecycle Rules: Transition logs to S3 Standard-IA after 30 days, Glacier Deep Archive after 90 days, and expire/delete after 365 days.
2. Enable S3 Storage Class Analysis.
3. Compress log files (`.gz` or Parquet format) before uploading.

---

## Section 8: AWS CloudFront CDN & Route 53 DNS (Q111 - Q125)

### Q111: What is AWS CloudFront?
**Answer:**
A global Content Delivery Network (CDN) service that caches static and dynamic web content at Edge Locations worldwide to decrease latency for end users.

---

### Q112: What is CloudFront Origin vs Distribution?
**Answer:**
* **Origin:** The source server containing original web assets (S3 Bucket, ALB, EC2, custom HTTP server).
* **Distribution:** The CDN configuration deployed globally across Edge Locations.

---

### Q113: How do you invalidate CloudFront cache when deploying new frontend code?
**Answer:**
Create a **CloudFront Invalidation** for paths (e.g. `/*` or `/index.html`).
* *Cost Optimization:* Use file versioning/hashing (`app.a1b2c3.js`) instead of invalidating entire bucket cache!

---

### Q114: What is Lambda@Edge vs CloudFront Functions?
**Answer:**
* **CloudFront Functions:** Ultra-fast, lightweight JavaScript functions running at 225+ Edge locations for simple header manipulation, URL redirects, and request rewriting ($<1$ms execution).
* **Lambda@Edge:** Full Node.js/Python Lambda functions running at regional edge locations for heavy computational logic, authorization, and network calls.

---

### Q115: What is AWS Route 53?
**Answer:**
A highly available, scalable Cloud DNS (Domain Name System) web service operating on Port 53.

---

### Q116: Explain Route 53 Routing Policies.
**Answer:**
1. **Simple Routing:** Standard 1-to-1 IP lookup.
2. **Weighted Routing:** Distribute traffic across resources based on assigned percentages (e.g. 90% to v1, 10% to v2 for Canary deployments).
3. **Latency-Based Routing:** Routes user to the AWS region offering lowest network latency.
4. **Failover Routing:** Primary / Secondary active-passive disaster recovery failover based on Route 53 Health Checks.
5. **Geolocation Routing:** Routes users based on geographic continent/country location.
6. **Geoproximity Routing:** Routes traffic based on geographic location of resources using bias parameters.
7. **Multi-Value Answer:** Returns up to 8 healthy records randomly with health check capabilities.

---

### Q117: What is Route 53 Health Checks?
**Answer:**
Monitors endpoint health (HTTP/HTTPS/TCP). If primary endpoint fails health check, Route 53 automatically redirects DNS traffic to healthy secondary endpoint.

---

### Q118: What is AWS Certificate Manager (ACM)?
**Answer:**
Free managed service to provision, manage, and renew public/private SSL/TLS certificates for AWS services (ALB, CloudFront, API Gateway).

---

### Q119: How do you automate SSL certificate renewal with ACM?
**Answer:**
ACM handles automatic renewal natively using **DNS Validation** (adding a CNAME record to Route 53).

---

### Q120: What is CloudFront Cache Behaviors?
**Answer:**
Rules mapping URL path patterns (e.g., `/api/*` $\rightarrow$ ALB, `/static/*` $\rightarrow$ S3) to specific origins with distinct TTL settings.

---

### Q121: What is CloudFront Signed URLs vs Signed Cookies?
**Answer:**
* **Signed URLs:** Grants access to a **single individual file** (e.g. paid video download).
* **Signed Cookies:** Grants access to **multiple files / entire subscriber directory** without changing URLs.

---

### Q122: What is AWS Global Accelerator?
**Answer:**
Uses AWS global network infrastructure with static Anycast IP addresses to route user traffic over optimal private network paths to application endpoints, reducing latency by up to 60%.

---

### Q123: Compare Route 53 Latency-Based Routing vs Global Accelerator.
**Answer:**
* **Route 53 Latency Routing:** Resolves DNS lookup to nearest region IP. Dependent on DNS caching.
* **Global Accelerator:** Uses static Anycast IPs and instant network failover in $<10$ seconds, bypassing DNS caching limitations.

---

### Q124: What is Route 53 Resolver (Hybrid Cloud DNS)?
**Answer:**
Provides bi-directional DNS query resolution between AWS VPCs and on-premises corporate Active Directory DNS servers.

---

### Q125: How do you achieve 0-downtime deployment using Route 53?
**Answer:**
Use **Weighted Routing** to gradually shift traffic (e.g., 5% $\rightarrow$ 20% $\rightarrow$ 100%) from old production infrastructure to new green environment.

---

## Section 9: AWS Managed Databases (RDS, Aurora, DynamoDB, ElastiCache) (Q126 - Q140)

### Q126: What is AWS RDS (Relational Database Service)?
**Answer:**
Managed relational database service supporting PostgreSQL, MySQL, MariaDB, Oracle, and SQL Server. Handles OS patching, automated backups, and scaling.

---

### Q127: Explain RDS Multi-AZ vs Read Replicas.
**Answer:**

```text
Multi-AZ Deployment (High Availability):
[ Primary DB (AZ-A) ] ===Synchronous Replication===> [ Standby DB (AZ-B) ] (Auto-Failover)

Read Replicas (Scalability):
[ Primary DB (AZ-A) ] ===Asynchronous Replication==> [ Read Replica 1 ] [ Read Replica 2 ]
```

| Feature | Multi-AZ Deployment | Read Replicas |
| :--- | :--- | :--- |
| **Primary Purpose** | High Availability & Disaster Recovery | Read Performance Scaling |
| **Replication** | **Synchronous** | **Asynchronous** |
| **Database Access** | Standby instance is **NOT readable** | Replicas are **READABLE** for queries |
| **Failover** | Automatic DNS failover | Manual promotion to independent DB |

---

### Q128: What is Amazon Aurora?
**Answer:**
AWS cloud-native relational database (MySQL & PostgreSQL compatible). Up to **5x faster than standard MySQL** and **3x faster than PostgreSQL**.
* **Storage:** Decouples compute and storage. Storage automatically scales up to 128TB across 3 AZs with 6-way replication.

---

### Q129: What is Aurora Serverless v2?
**Answer:**
Automatically scales database compute capacity (ACUs - Aurora Capacity Units) up and down instantly in fractions of a second based on application demand.

---

### Q130: What is AWS DynamoDB?
**Answer:**
Fully managed NoSQL key-value and document database offering single-digit millisecond performance at any scale.

---

### Q131: Explain DynamoDB Provisioned Capacity vs On-Demand Capacity.
**Answer:**
* **Provisioned Mode:** Specify expected Read Capacity Units (RCUs) and Write Capacity Units (WCUs). Cheaper for predictable traffic.
* **On-Demand Mode:** Automatically scales RCUs/WCUs instantly for unpredictable workloads. Pay per request.

---

### Q132: What is DynamoDB Partition Key (PK) vs Sort Key (SK)?
**Answer:**
* **Partition Key (Hash):** Attribute used as input to internal hash function to distribute items across physical partitions evenly.
* **Sort Key (Range):** Optional attribute used to sort items sharing the same partition key.

---

### Q133: What is DynamoDB Streams?
**Answer:**
A time-ordered sequence of item-level modification events (INSERT, MODIFY, DELETE) in a DynamoDB table, commonly triggering **Lambda functions** for real-time data processing.

---

### Q134: What is DynamoDB Global Tables?
**Answer:**
Multi-region, multi-active database replication providing local read/write performance for globally distributed applications.

---

### Q135: What is AWS ElastiCache (Redis vs Memcached)?
**Answer:**
In-memory caching service used to offload heavy read queries from relational databases.
* **Redis:** Supports complex data structures (hashes, lists, sets), pub/sub, persistence, and multi-AZ replication.
* **Memcached:** Simple, multi-threaded key-value memory cache.

---

### Q136: What is AWS MemoryDB for Redis?
**Answer:**
Redis-compatible, durable in-memory database providing microsecond reads, low-millisecond writes, and Multi-AZ data persistence.

---

### Q137: What is RDS Proxy?
**Answer:**
A fully managed database proxy that pools and shares database connections, preventing serverless applications (Lambda) from exhausting DB connection limits.

---

### Q138: How do automated backups work in RDS?
**Answer:**
RDS takes daily full storage snapshots and captures transaction logs. Enables **Point-In-Time Restore (PITR)** to any second within retention window (up to 35 days).

---

### Q139: How do you encrypt an existing unencrypted RDS database?
**Answer:**
1. Take a snapshot of the unencrypted RDS database.
2. Copy snapshot and check the **Encrypt Snapshot** option with KMS key.
3. Restore a brand-new RDS instance from the encrypted snapshot!

---

### Q140: Compare Relational DB (RDS) vs NoSQL DB (DynamoDB).
**Answer:**
* **RDS:** Structured data, ACID compliance, complex SQL joins, vertical compute scaling.
* **DynamoDB:** Semi-structured/JSON, key-value lookups, horizontal automatic scaling, microsecond latency at petabyte scale.
