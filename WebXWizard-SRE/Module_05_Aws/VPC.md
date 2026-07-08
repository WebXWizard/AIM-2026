# AWS Core Services: VPC (Virtual Private Cloud)

This module covers AWS virtual networking, CIDR design, subnets, route tables, gateways, firewalls, and private service connections.

---

## STEP 1: THEORY

### 1. What is a VPC?
A Virtual Private Cloud (VPC) is a private, isolated virtual network space in AWS. It gives you complete control over your networking environment, including selecting IP address ranges, creating subnets, and configuring route tables and gateways.

### 2. Why Was It Created?
In the early days of AWS, all EC2 instances were launched on a shared flat network (EC2-Classic). Any instance could attempt to communicate with any other instance in the cloud if port security was weak. VPC was created to provide isolated logical boundaries.

### 3. What Problem Does It Solve?
VPC secures your cloud servers by isolating them. You can place your database servers in a private subnet with no public IP address, blocking all direct access from the public internet.

### 4. Real-World Example
An online store hosts its user interface in a **public subnet** (so customers can access it) and hosts its payment processing API and database in a **private subnet** (so only the UI servers can talk to them).

### 5. Interview Explanation
> *"AWS VPC allows us to partition the cloud into isolated virtual networks. We configure them by defining CIDR ranges, splitting them into public subnets (which have routes to an Internet Gateway) and private subnets (which route outbound traffic through a NAT Gateway). SGs and NACLs enforce firewall rules at the host and subnet layers."*

---

## STEP 2: ARCHITECTURE

Here is the network routing structure inside a custom VPC:

```text
  CUSTOM VPC (10.0.0.0/16)
  +-----------------------------------------------------------------------+
  |                                                                       |
  |                       [ Internet Gateway (IGW) ]                      |
  |                                   ▲                                   |
  |                                   │                                   |
  |  +--------------------------------│--------------------------------+  |
  |  | Public Subnet (10.0.1.0/24)    │                                |  |
  |  |                                ▼                                |  |
  |  |  [ Nginx Proxy Server ] <──────────────> [ NAT Gateway ]        |  |
  |  |  * Has Public IP                               │                |  |
  |  +------------------------------------------------│----------------+  |
  |                                                   │                   |
  |  +------------------------------------------------│----------------+  |
  |  | Private Subnet (10.0.2.0/24)                   ▼                |  |
  |  |                                                                 |  |
  |  |  [ Backend API Server ] <────────────────────────────────────── |  |
  |  |  * No Public IP                                                 |  |
  |  +-----------------------------------------------------------------+  |
  +-----------------------------------------------------------------------+
```

---

## STEP 3: HANDS-ON LAB

### 1. Provision a Custom VPC via AWS CLI

#### 1. Create a VPC:
```bash
aws ec2 create-vpc --cidr-block 10.0.0.0/16 --query 'Vpc.VpcId' --output text
```
* **create-vpc**: Provisions a private network boundaries.
* **--cidr-block 10.0.0.0/16**: Allocates a pool of 65,536 IP addresses.
* *Expected Output*: Prints the VPC ID (e.g. `vpc-03ab28ea12`).

#### 2. Create a Subnet:
```bash
aws ec2 create-subnet --vpc-id vpc-03ab28ea12 --cidr-block 10.0.1.0/24 --query 'Subnet.SubnetId' --output text
```
* **create-subnet**: Sub-partitions the VPC IP range.
* **--cidr-block 10.0.1.0/24**: Allocates 256 IPs to this subnet.

#### 3. Create and Attach an Internet Gateway (IGW):
```bash
aws ec2 create-internet-gateway --query 'InternetGateway.InternetGatewayId' --output text
# Attach it to the VPC
aws ec2 attach-internet-gateway --vpc-id vpc-03ab28ea12 --internet-gateway-id igw-03ab28da1
```
* **create-internet-gateway**: Creates the routing gate.
* **attach-internet-gateway**: Links the gateway to your VPC network.

---

## STEP 4: DEEP DIVE

### 1. AWS Reserved IP Addresses
For every subnet you create, AWS reserves the first 4 and the last 1 IP addresses (total of 5 IPs). For a `/24` subnet (256 theoretical IPs), only **251 IPs** are usable.
- `10.0.0.0`: Network address.
- `10.0.0.1`: VPC router address.
- `10.0.0.2`: DNS mapping resolver.
- `10.0.0.3`: Future capacity reservation.
- `10.0.0.255`: Network broadcast address.

### 2. VPC Endpoints: Gateway vs. Interface
- **Gateway Endpoints**: Free endpoints that route traffic to S3 or DynamoDB directly through internal AWS routing tables without using NAT gateways.
- **Interface Endpoints (PrivateLink)**: Provisions a private Elastic Network Interface (ENI) inside your subnet to route traffic to AWS services using private IPs (costs per hour).

---

## STEP 5: TROUBLESHOOTING

### 1. Internet Traffic Blocked in Private Subnet
- **Problem**: Private instance cannot run `apt update` or connect to external APIs.
- **Cause**: The NAT Gateway is offline, or the private subnet's route table does not point outbound traffic `0.0.0.0/0` to the NAT Gateway ENI.
- **Fix**: Verify the NAT Gateway is active in a public subnet, and check that the private route table has a route mapping `0.0.0.0/0` to the NAT Gateway ID (`nat-xxxx`).

### 2. Subnet IP Exhaustion
- **Problem**: Launching a container or instance fails: `Subnet has insufficient free addresses`.
- **Cause**: Too many container ENIs or nodes have consumed the entire IP subnet pool.
- **Fix**: Calculate larger subnet CIDRs (e.g. `/20` instead of `/24`) when designing networks. You cannot resize a subnet; you must create a new subnet with a larger range and migrate workloads.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is the difference between a Public and a Private Subnet?
  - **A**: A public subnet has a route table entry pointing traffic to an Internet Gateway (`igw-xxxx`). A private subnet does not have a route to the IGW.
- **Q**: What does CIDR stand for?
  - **A**: Classless Inter-Domain Routing.

### 2. Intermediate Questions
- **Q**: How does a NAT Instance differ from a NAT Gateway?
  - **A**: A NAT Gateway is a fully managed AWS service that scales automatically to handle traffic. A NAT Instance is a single EC2 instance running NAT software that you must configure, patch, and scale manually.
- **Q**: What is the purpose of an Elastic IP?
  - **A**: A static, public IPv4 address allocated to your AWS account that you can dynamically associate and disassociate from instances, preventing public IP changes on reboot.

### 3. Advanced Questions
- **Q**: Explain how a VPC Transit Gateway simplifies network routing compared to VPC Peering.
  - **A**: VPC Peering requires a mesh layout (if you have 5 VPCs, you need 10 peering connections). Transit Gateway acts as a central hub router, allowing you to connect multiple VPCs and on-premise networks to a single hub.

### 4. Scenario-Based Questions
- **Q**: *"We have two peered VPCs. Instance A in VPC A can ping Instance B in VPC B. However, Instance B cannot ping Instance A back. What is the cause?"*
  - **A**: The peering routing tables are likely configured correctly since traffic flows one-way. The issue is a stateful firewall block. Check the Security Group or NACL rules of VPC A; it must allow inbound ICMP (ping) traffic from VPC B's CIDR range.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Zomato (Network Isolation Architecture)
Zomato hosts payment processing APIs inside secure private subnets. Only Nginx load balancers inside public subnets can communicate with them, protecting sensitive credit card processing from public exploits.

---

## STEP 8: PROJECT

Let's write a script to display all VPC IDs and their associated CIDR ranges in your default AWS region:

```bash
#!/bin/bash
# list_vpc.sh - Describe active VPC blocks

echo "=== ACTIVE VPC NETWORKS ==="
aws ec2 describe-vpcs --query 'Vpcs[*].[VpcId, CidrBlock, IsDefault]' --output table
echo "==========================="
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Create a VPC with CIDR `10.10.0.0/16`.
2. Add a subnet inside that VPC with range `10.10.1.0/24`.
3. Create a custom route table for the new VPC.
4. Associate the subnet to the new route table.
5. Setup a Gateway Endpoint for S3 access.

### Debugging Tasks (5)
1. **Scenario**: You attach an Internet Gateway, but the subnet remains private. *Fix*: You must add a route entry pointing `0.0.0.0/0` to the Internet Gateway ID in the subnet's route table.
2. **Scenario**: You get `VpcLimitExceeded` when creating a VPC. *Fix*: You have reached the default limit of 5 VPCs per region. Request a quota increase.
3. **Scenario**: NAT Gateway creation is stuck in pending. *Fix*: Ensure you have allocated and attached an Elastic IP (EIP) during NAT creation.
4. **Scenario**: Instances in the same subnet cannot talk to each other. *Fix*: Check the Security Group rules; ensure it allows inbound traffic from the subnet's own security group ID or local CIDR range.
5. **Scenario**: You cannot delete a VPC. *Fix*: Ensure all resources inside the VPC (EC2 instances, security groups, subnets, route tables) are deleted first.

---

## STEP 10: REVISION NOTES

### Core VPC Routing Table Template
- **Local Route**: Allows all resources inside the VPC CIDR block (e.g. `10.0.0.0/16`) to talk to each other.
- **Internet Route (Public Subnet)**: `0.0.0.0/0` -> `igw-xxxx` (Internet Gateway).
- **Internet Route (Private Subnet)**: `0.0.0.0/0` -> `nat-xxxx` (NAT Gateway).
