# 📘 DevOps Interview Bible - Volume 5: AWS (Part 3: Q141 to Q200+)

> **Domain:** AWS Containers (ECS, ECR, EKS), Serverless (Lambda, API Gateway), CloudWatch, EventBridge & Cost Optimization  
> **Target Audience:** Junior to Lead DevOps / Cloud Engineers / SREs  
> **Contents:** Questions 141 - 200+

---

## 📑 Table of Contents (Part 3)
- [Section 10: AWS Containers (ECS, ECR, Fargate, EKS) (Q141 - Q160)](#section-10-aws-containers-ecs-ecr-fargate-eks-q141---q160)
- [Section 11: AWS Serverless (Lambda, API Gateway, Step Functions) (Q161 - Q178)](#section-11-aws-serverless-lambda-api-gateway-step-functions-q161---q178)
- [Section 12: AWS Monitoring, Logging & Observability (CloudWatch, X-Ray) (Q179 - Q190)](#section-12-aws-monitoring-logging--observability-cloudwatch-x-ray-q179---q190)
- [Section 13: AWS Cost Optimization & Security Compliance (Q191 - Q200+)](#section-13-aws-cost-optimization--security-compliance-q191---q200)

---

## Section 10: AWS Containers (ECS, ECR, Fargate, EKS) (Q141 - Q160)

### Q141: What is AWS ECR (Elastic Container Registry)?
**Answer:**
A fully managed private Docker container registry that allows storing, managing, and deploying container images integrated with IAM permissions and vulnerability scanning.

---

### Q142: What is AWS ECS (Elastic Container Service)?
**Answer:**
AWS native container management and orchestration service.

---

### Q143: Explain ECS Launch Types: EC2 Launch Type vs AWS Fargate.
**Answer:**

```text
ECS EC2 Launch Type: You provision and manage underlying EC2 Virtual Machines.
AWS Fargate: Serverless compute engine for containers. Zero EC2 server management!
```

* **EC2 Launch Type:** You manage EC2 instances, OS patching, and scaling. Cheaper for steady-state workloads using Reserved/Spot instances.
* **AWS Fargate:** Serverless. Pay per vCPU and Memory consumed per second per container. Zero server provisioning or maintenance.

---

### Q144: Explain ECS Core Concepts: Cluster, Task Definition, Task, and Service.
**Answer:**
* **Cluster:** Logical grouping of tasks or EC2 capacity.
* **Task Definition:** JSON blueprint defining container images, CPU/RAM, environment variables, ports, and log configuration (similar to `docker-compose.yml`).
* **Task:** A running instance of a Task Definition.
* **Service:** Manages long-running tasks, ensuring specified task count is maintained and registered behind an ALB target group.

---

### Q145: What is AWS EKS (Elastic Kubernetes Service)?
**Answer:**
Managed Kubernetes service. AWS provisions and manages the Kubernetes Control Plane (API Server, etcd) across 3 AZs automatically.

---

### Q146: What is AWS Fargate for EKS?
**Answer:**
Allows running Kubernetes pods on serverless Fargate infrastructure without configuring worker node EC2 instances.

---

### Q147: How does ECS container networking work (awsvpc network mode)?
**Answer:**
Assigns a dedicated **Elastic Network Interface (ENI)** and private IP address directly to each ECS Task, giving containers full VPC security group capabilities.

---

### Q148: What is AWS App Runner?
**Answer:**
Fully managed developer-centric service for building and deploying containerized web applications directly from source code or container images with zero infrastructure setup.

---

### Q149: How do you pass secrets securely into ECS Tasks?
**Answer:**
Reference secret ARN from **AWS Secrets Manager** or **SSM Parameter Store** directly inside the Task Definition `secrets` block. ECS agent fetches values at container boot.

---

### Q150: What is AWS EKS Node Groups vs Karpenter?
**Answer:**
* **Managed Node Groups:** Uses EC2 Auto Scaling Groups to provision worker nodes.
* **Karpenter:** Next-gen open-source K8s cluster autoscaler that launches optimal EC2 instances directly based on pending pod requirements in seconds.

---

### Q151: How do you achieve rolling updates in ECS?
**Answer:**
Configure Service Deployment parameters:
* `MinimumHealthyPercent`: Minimum percentage of running tasks during update (e.g. 100%).
* `MaximumPercent`: Maximum percentage of running tasks during update (e.g. 200%).

---

### Q152: What is AWS Copilot CLI?
**Answer:**
Command-line tool used to build, release, and operate production containerized apps on AWS ECS and Fargate.

---

### Q153: How do you auto-scale ECS tasks?
**Answer:**
Use Service Auto Scaling based on CloudWatch metrics (e.g., target tracking on CPU/Memory utilization or ALB Request Count Per Target).

---

### Q154: What is ECR Image Scanning?
**Answer:**
Automated vulnerability scanning powered by Clair or Amazon Inspector that checks container images for CVE security flaws upon push.

---

### Q155: What is ECR Lifecycle Policies?
**Answer:**
Automated rules that purge old or untagged container images (e.g., keep only last 10 images) to prevent registry storage bloat.

---

### Q156: What is AWS ECS Exec?
**Answer:**
Allows executing interactive shell commands (`exec`) directly inside a running ECS container without needing SSH or public IPs (powered by SSM).

```bash
aws ecs execute-command --cluster my-cluster --task <TASK_ID> --container my-app --interactive --command "/bin/sh"
```

---

### Q157: What is EKS IAM Roles for Service Accounts (IRSA)?
**Answer:**
Allows attaching IAM Roles directly to individual Kubernetes Service Accounts, granting fine-grained AWS permissions to specific pods instead of the entire worker node.

---

### Q158: What is EKS Managed Add-ons?
**Answer:**
Curated software packages (VPC CNI, CoreDNS, kube-proxy, EBS CSI driver) managed and updated directly by AWS.

---

### Q159: What is ECR Public Gallery?
**Answer:**
Public container registry hosted by AWS allowing developers to share container images globally with free bandwidth.

---

### Q160: How do you optimize Docker image pull times in AWS Fargate?
**Answer:**
1. Use lightweight base images (Alpine / Distroless).
2. Store images in **AWS ECR in the same region** as Fargate.
3. Enable ECR VPC Endpoints (`Interface Endpoint`).

---

## Section 11: AWS Serverless (Lambda, API Gateway, Step Functions) (Q161 - Q178)

### Q161: What is AWS Lambda?
**Answer:**
Serverless compute service that runs code in response to events without provisioning or managing servers. Pay ONLY for compute time consumed (measured in milliseconds).

---

### Q162: What is Lambda Execution Environment Lifecycle (Cold Start vs Warm Start)?
**Answer:**

```text
Cold Start: [ Download Code ] -> [ Create Container ] -> [ Init Runtime ] -> [ Execute Code ]
Warm Start:                                                              -> [ Execute Code ]
```

* **Cold Start:** Occurs when a function is invoked for the first time or after idle scale-down. AWS downloads code, initializes container runtime, and executes `init` code.
* **Warm Start:** Reuses an existing pre-warmed execution container for subsequent requests, executing code in milliseconds.

---

### Q163: How do you mitigate Lambda Cold Starts?
**Answer:**
1. Enable **Provisioned Concurrency** (Keeps execution environments pre-warmed 24/7).
2. Use lightweight runtimes (Go, Node.js, Python instead of Java/C#).
3. Minimize package deployment size and dependencies.

---

### Q164: What is Lambda Timeout and Maximum Limits?
**Answer:**
* Maximum Timeout: **15 minutes (900 seconds)** per invocation.
* Maximum Memory: **10,240 MB (10 GB)** (vCPU scales proportionally with memory).
* Temporary Disk Space (`/tmp`): Up to **10,240 MB**.

---

### Q165: What is AWS API Gateway?
**Answer:**
Fully managed service to create, publish, maintain, and secure RESTful, HTTP, and WebSocket APIs at any scale.

---

### Q166: Compare API Gateway HTTP APIs vs REST APIs.
**Answer:**
* **HTTP API:** Modern, lightweight, **70% cheaper**, lower latency. Supports CORS, OIDC, JWT.
* **REST API:** Features legacy client certificates, API keys, usage plans, request validation, and AWS WAF integration.

---

### Q167: What is AWS Step Functions?
**Answer:**
Serverless visual workflow orchestrator used to chain multiple Lambda functions, SQS queues, and ECS tasks into resilient state machines.

---

### Q168: How does Lambda handle asynchronous invocations and failed executions?
**Answer:**
Async events (e.g. S3 event) retry up to 2 times automatically. Unhandled failures are sent to a **Dead Letter Queue (DLQ)** (SQS or SNS) or **Lambda Destinations**.

---

### Q169: What is Lambda Layers?
**Answer:**
ZIP archive containing libraries, custom runtimes, or dependencies shared across multiple Lambda functions to keep deployment package sizes small.

---

### Q170: What is Lambda Environment Variables?
**Answer:**
Key-value pairs stored in function configuration. Can be encrypted using KMS keys.

---

### Q171: How do you connect Lambda to resources inside a private AWS VPC?
**Answer:**
Configure Lambda VPC configuration with private Subnet IDs and Security Group IDs. AWS attaches a **Hyperplane ENI** to enable private access to RDS/ElastiCache.

---

### Q172: What is AWS SAM (Serverless Application Model)?
**Answer:**
Open-source framework extending CloudFormation to simplify building, testing, and deploying serverless applications (`sam build`, `sam deploy`).

---

### Q173: What is Lambda Event Source Mapping?
**Answer:**
Polls stream/queue-based services (SQS, Kinesis, DynamoDB Streams) and synchronously invokes Lambda functions with batches of records.

---

### Q174: What is Reserved Concurrency vs Provisioned Concurrency in Lambda?
**Answer:**
* **Reserved Concurrency:** Guarantees a maximum cap on total concurrent execution instances allocated to a function (prevents 1 function from exhausting account quota).
* **Provisioned Concurrency:** Pre-initializes a specified number of execution environments to eliminate cold starts completely.

---

### Q175: What is AWS EventBridge (formerly CloudWatch Events)?
**Answer:**
Serverless event bus that ingests real-time events from SaaS applications (Datadog, PagerDuty), AWS services, or custom apps and routes them to targets.

---

### Q176: How do you handle database connection pooling in serverless Lambda functions?
**Answer:**
1. Define database pool client **outside the handler function** (global scope) to reuse connections across warm invocations.
2. Use **RDS Proxy** to manage connection limits.

---

### Q177: What is Serverless Framework?
**Answer:**
Popular third-party CLI tool (`serverless.yml`) used to deploy serverless applications across AWS, Azure, and GCP.

---

### Q178: What is Lambda Function URLs?
**Answer:**
Provides a dedicated HTTP(S) endpoint directly for a Lambda function without needing an API Gateway or ALB!

---

## Section 12: AWS Monitoring, Logging & Observability (CloudWatch, X-Ray) (Q179 - Q190)

### Q179: What is AWS CloudWatch?
**Answer:**
Monitoring and observability service that collects metrics, logs, events, and alarms across all AWS resources.

---

### Q180: Explain CloudWatch Metrics vs Logs vs Alarms.
**Answer:**
* **CloudWatch Metrics:** Time-series data points (e.g. CPUUtilization, DiskReadOps).
* **CloudWatch Logs:** Centralized log store collected via CloudWatch Agent.
* **CloudWatch Alarms:** Triggers automated actions (SNS notification, Auto Scaling) when a metric breaches threshold.

---

### Q181: What is CloudWatch Log Groups & Log Streams?
**Answer:**
* **Log Group:** Logical container of log streams sharing retention and access policies (e.g. `/aws/lambda/my-func`).
* **Log Stream:** Sequence of log events originating from a specific instance/container.

---

### Q182: What is AWS X-Ray?
**Answer:**
Distributed tracing service that visualizes request traces across microservices architectures, identifying performance bottlenecks and latency spikes.

---

### Q183: What is CloudWatch Container Insights?
**Answer:**
Fully managed observability for containerized applications on ECS, EKS, and Fargate, collecting memory, CPU, and network metrics automatically.

---

### Q184: What is CloudWatch Synthetics (Canaries)?
**Answer:**
Configurable scripts (Node.js/Python) that run continuously to test your customer-facing endpoints and APIs 24/7.

---

### Q185: What is Amazon Managed Grafana & Managed Prometheus (AMP)?
**Answer:**
AWS managed open-source observability services for querying, visualizing, and alerting on Prometheus metrics at scale.

---

### Q186: How do you stream CloudWatch Logs to an Elasticsearch / OpenSearch cluster?
**Answer:**
Configure a **CloudWatch Logs Subscription Filter** to stream logs via **Kinesis Data Firehose** into Amazon OpenSearch Service.

---

### Q187: What is CloudWatch Metric Math?
**Answer:**
Allows performing mathematical operations (e.g. calculating error percentage: $\text{Errors} / \text{Requests} \times 100$) on multiple metrics to create custom alarms.

---

### Q188: What is Unified CloudWatch Agent?
**Answer:**
An agent installed on EC2 or on-prem servers to collect internal OS-level metrics (RAM usage, Disk Space) and system logs.

---

### Q189: Why is RAM / Memory usage NOT available in default EC2 CloudWatch metrics?
**Answer:**
Hypervisors cannot inspect guest OS memory allocations for security/privacy. You MUST install the **Unified CloudWatch Agent** to report memory metrics.

---

### Q190: What is AWS Audit Manager?
**Answer:**
Automates evidence collection to assess compliance with frameworks (PCI-DSS, SOC2, HIPAA).

---

## Section 13: AWS Cost Optimization & Security Compliance (Q191 - Q200+)

### Q191: Top 10 AWS Cost Optimization Best Practices.
**Answer:**
1. **Right-size EC2 instances:** Downsize over-provisioned compute.
2. **Leverage Spot & Savings Plans:** Up to 90% discount on compute.
3. **Delete Unattached EBS Volumes & Elastic IPs:** Eliminate waste.
4. **Use S3 Lifecycle Policies:** Transition old data to Glacier.
5. **Migrate to Graviton (ARM):** 40% better price-performance.
6. **Use GP3 volumes:** Replace GP2 with GP3 (20% cheaper).
7. **Schedule Non-Production Instances:** Stop Dev/QA EC2s on weekends.
8. **Set Up AWS Budgets & Anomaly Detection:** Real-time billing alerts.
9. **Use Single NAT Gateway in Dev environments.**
10. **Use CloudFront to cache static assets:** Reduce S3 egress fees.

---

### Q192: What is AWS Cost Explorer?
**Answer:**
Visual tool to analyze, visualize, and forecast AWS spending patterns over time.

---

### Q193: What is AWS Budgets vs Cost Anomaly Detection?
**Answer:**
* **AWS Budgets:** Alerts when spending exceeds a defined dollar threshold.
* **Cost Anomaly Detection:** Machine Learning service that detects unexpected sudden cost spikes (e.g. runaway Lambda loop).

---

### Q194: What is AWS Trusted Advisor?
**Answer:**
Automated guidance service analyzing your account against 5 pillars: Cost Optimization, Performance, Security, Fault Tolerance, and Service Limits.

---

### Q195: What is AWS Cost Allocation Tags?
**Answer:**
Tags (`Environment=Prod`, `CostCenter=101`) applied to resources to track cost breakdown by department or project in AWS Billing reports.

---

### Q196: What is AWS KMS Key Rotation?
**Answer:**
Automated annual rotation of backing cryptographic key material managed by AWS KMS without changing Key ID.

---

### Q197: What is AWS Artifact?
**Answer:**
Centralized portal for downloading AWS compliance reports (ISO, PCI-DSS, SOC 1/2/3 reports) for regulatory auditors.

---

### Q198: What is AWS Security Hub?
**Answer:**
Centralized security posture management service that aggregates security alerts across GuardDuty, Inspector, Macie, and IAM Access Analyzer.

---

### Q199: What is AWS Macie?
**Answer:**
Data security service leveraging ML to discover, classify, and protect sensitive Personally Identifiable Information (PII) stored in S3 buckets.

---

### Q200: How do you achieve a 100% automated Cost-Saving Schedule for Dev/Test EC2 instances?
**Answer:**
Use **AWS Instance Scheduler** (or EventBridge rule triggering a Python Lambda function) to execute `ec2.stop_instances()` every Friday at 7 PM and `ec2.start_instances()` every Monday at 7 AM!
