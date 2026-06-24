# AWS Core Services: Load Balancers (ELB)

This module covers AWS Elastic Load Balancing (ELB), Application Load Balancers (ALB), Network Load Balancers (NLB), listener rules, target group routing, and SSL offloading.

---

## STEP 1: THEORY

### 1. What is Elastic Load Balancing (ELB)?
ELB is a fully managed service that automatically distributes incoming application traffic across multiple target servers (such as EC2 instances, containers, or IP addresses).

### 2. Why Was It Created?
Before load balancers, single servers hosted websites. If traffic spiked, the server ran out of resources and crashed. If you launched a second server, you had to manually update DNS or write complex proxy scripts to split traffic. ELB was created to automatically distribute traffic and handle high availability.

### 3. What Problem Does It Solve?
ELB solves the problem of single point of failure (SPOF) and scaling limits. It performs **Health Checks** on registered targets; if an EC2 instance crashes, the load balancer stops routing traffic to it, sending users only to healthy servers.

### 4. Real-World Example
When millions of users access Zomato to order dinner, their requests first hit an Application Load Balancer, which distributes the requests evenly across hundreds of background API container hosts.

### 5. Interview Explanation
> *"AWS Elastic Load Balancing automatically distributes traffic across targets. The Application Load Balancer (ALB) operates at Layer 7 (Application), allowing path-based (`/api`) and host-based routing. The Network Load Balancer (NLB) operates at Layer 4 (Transport), routing millions of raw TCP/UDP requests with ultra-low latency."*

---

## STEP 2: ARCHITECTURE

Here is the traffic distribution flow from an Application Load Balancer to target server nodes:

```text
  [ User HTTPS Request (Port 443) ]
                 │
                 ▼
  +-------------------------------------------------------------+
  |              Application Load Balancer (ALB)                |
  |                                                             |
  |  * Terminates SSL/TLS certificates                          |
  |  * Evaluates Listener Rules (e.g. host or path match)       |
  +--------------┬------------------------------┬---------------+
                 │                              │
                 │ (Routes to Target Group A)    │ (Routes to Target Group B)
                 ▼                              ▼
  +-----------------------------+  +-----------------------------+
  |       Target Group A        |  |       Target Group B        |
  |       (API Servers)         |  |       (Static Assets)       |
  |  [ EC2 Host 1 ] [ EC2 Host 2]  |  [ EC2 Host 3 ] [ EC2 Host 4]  |
  +-----------------------------+  +-----------------------------+
```

---

## STEP 3: HANDS-ON LAB

### 1. Provision a Target Group and ALB via AWS CLI

#### 1. Create a Target Group:
```bash
aws elbv2 create-target-group \
  --name app-targets \
  --protocol HTTP \
  --port 80 \
  --vpc-id vpc-03ab28ea12 \
  --query 'TargetGroups[0].TargetGroupArn' --output text
```
* **create-target-group**: Defines a logical pool of destination servers.
* *Expected Output*: Prints the Target Group ARN.

#### 2. Register an EC2 Instance to the Target Group:
```bash
aws elbv2 register-targets \
  --target-group-arn arn:aws:elasticloadbalancing:us-east-1:123456789012:targetgroup/app-targets/abcdef123 \
  --targets Id=i-01a238da10ba2d1
```
* **register-targets**: Adds target EC2 nodes to the target group pool.

#### 3. Create an Application Load Balancer:
```bash
aws elbv2 create-load-balancer \
  --name app-alb \
  --subnets subnet-0391ab1a2 subnet-049a2cd13 \
  --security-groups sg-03829adba1287e \
  --query 'LoadBalancers[0].DNSName' --output text
```
* **create-load-balancer**: Provisions the load balancer resource.
* **--subnets**: Requires subnets in a minimum of **two Availability Zones** for high availability.
* *Expected Output*: Prints the load balancer DNS endpoint (e.g., `app-alb-12345.us-east-1.elb.amazonaws.com`).

---

## STEP 4: DEEP DIVE

### 1. ALB Layer 7 Routing
ALB inspects the HTTP request package, enabling advanced routing rules:
- **Path-Based Routing**: Route requests to different target groups depending on the URL path (e.g., `/api/*` goes to API servers, `/static/*` goes to S3/EC2 asset servers).
- **Host-Based Routing**: Route requests depending on the domain name (e.g., `app.domain.com` goes to app servers, `admin.domain.com` goes to admin panel).

### 2. NLB Layer 4 Performance
NLB does not look at HTTP contents; it only routes raw TCP/UDP packets.
- It can handle **millions of requests per second** with microsecond latency.
- It provides a **Static IP address** per Availability Zone, which is useful for legacy firewalls that require hardcoded IP whitelisting.

---

## STEP 5: TROUBLESHOOTING

### 1. ALB returns 503 Service Temporarily Unavailable
- **Error**: `HTTP 503` returned to client browser.
- **Cause**: The Target Group has no registered targets, or all registered EC2 instances are failing their health checks.
- **Fix**: Check target health: `aws elbv2 describe-target-health`. Verify Nginx or Apache is running on the EC2 instances, and that the security group allows HTTP traffic from the ALB's security group ID.

### 2. ALB returns 504 Gateway Timeout
- **Error**: `HTTP 504 Gateway Timeout`.
- **Cause**: Nginx or Node API backend took longer to return a response than the load balancer's idle timeout configuration (default is 60 seconds).
- **Fix**: Increase the load balancer idle timeout setting or optimize slow database queries.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is the purpose of a health check?
  - **A**: A periodic request sent by the load balancer to target servers to verify they are running and responsive. If a target fails, it stops routing traffic to it.
- **Q**: What is a Listener?
  - **A**: A process that checks for connection requests on a configured port and protocol (e.g. HTTPS on port 443) using rules to route traffic.

### 2. Intermediate Questions
- **Q**: Explain what Sticky Sessions (Session Stickiness) does.
  - **A**: It binds a user's session to a specific target EC2 instance. Using cookies, the load balancer ensures all subsequent requests from the same user go to the exact same server (useful for apps storing state locally in server memory).

### 3. Advanced Questions
- **Q**: How does Connection Draining (Deregistration Delay) protect users during scale-in events?
  - **A**: When an EC2 instance is being removed or updated, connection draining keeps the target active briefly (typically 300 seconds) to allow active user requests to finish processing while blocking any new connections.

### 4. Scenario-Based Questions
- **Q**: *"We enabled SSL termination at the ALB. However, the backend developer says that their logs show all requests coming from the ALB's IP instead of the customer's real IP. How do you resolve this?"*
  - **A**: When a load balancer proxies traffic, it rewrites the TCP source header. To retrieve the customer's real IP, instruct the developer to read the **`X-Forwarded-For`** and **`X-Forwarded-Proto`** HTTP header fields injected by the ALB.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Swiggy (Path-Based Microservices Routing)
Swiggy uses Application Load Balancers to route API traffic. Requests hitting `api.swiggy.com/order` go to the ordering service targets, and `api.swiggy.com/tracking` go to the delivery mapping targets, decoupling microservice traffic.

---

## STEP 8: PROJECT

Let's write a script to inspect target group health statuses:

```bash
#!/bin/bash
# check_target_health.sh - Diagnose registered nodes

TARGET_GROUP_ARN="arn:aws:elasticloadbalancing:us-east-1:123456789012:targetgroup/app-targets/abcdef123"

echo "=== NODES HEALTH METRICS ==="
aws elbv2 describe-target-health --target-group-arn "$TARGET_GROUP_ARN" \
  --query 'TargetHealthDescriptions[*].[Target.Id, Target.Port, TargetHealth.State, TargetHealth.Description]' \
  --output table
echo "============================="
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Create a target group on port 8080.
2. Associate a health check path `/healthz` to your target group.
3. Configure sticky sessions on your target group.
4. Add a listener rule to an active ALB routing `/api/*` to a target group.
5. Create a Classic Load Balancer (deprecated but good to know) via CLI.

### Debugging Tasks (5)
1. **Scenario**: ALB creation fails: `Subnets must be in different AZs`. *Fix*: Map the load balancer to subnets residing in separate Availability Zones (e.g. `us-east-1a` and `us-east-1b`).
2. **Scenario**: An instance shows status `Unused`. *Fix*: The instance has been registered but the target group is not associated to any active listener rule on the load balancer.
3. **Scenario**: You get `SecurityGroupRuleLimitExceeded`. *Fix*: Clean up unused rules or associate the load balancer to a shared security group.
4. **Scenario**: HTTPS listener rule fails to route traffic. *Fix*: Ensure you have uploaded or associated a valid SSL Certificate from AWS Certificate Manager (ACM) to the listener.
5. **Scenario**: Health checks show `Initial`. *Fix*: The load balancer is bootstrapping health checks on the new targets. Wait 1-2 minutes.

---

## STEP 10: REVISION NOTES

### ALB Configuration Cheat Sheet
- **Target Group**: Logical pool of compute targets.
- **Listener**: Port and protocol check rules.
- **Rules**: Path or host matching conditions mapping to targets.
- **Health Check Path**: Endpoint the balancer queries (e.g., `/api/health`).
- **Connection Draining**: Safe threshold for active transactions before termination.
