# 🏭 Production Operations & Best Practices: Computer Networking

This document details how companies configure scalable networks in production, enforce cloud perimeter security, optimize throughput, and avoid common design mistakes.

---

## 1. Production Example: Cloud VPC Subnetting Layout

In production AWS environments, we split our virtual private networks (VPCs) across **three tiers** of subnets to maximize security and isolate compute layers:

```text
               [ Public Internet ]
                       │
                       ▼
          [ Application Load Balancer ]  <─── Public Subnets (Public IPs, IGW route)
                       │
                       ▼
          [ Web App Containers / EC2 ]  <─── Private Subnets (No public IPs, NAT route)
                       │
                       ▼
          [ Database Clusters (RDS) ]   <─── Database Subnets (No internet routes)
```

1. **Public Subnet Tier**: Hosts resource entry points (Application Load Balancers, NAT Gateways, Bastion Hosts). Route tables point to the Internet Gateway (IGW).
2. **Private Subnet Tier**: Hosts core business applications (e.g. EC2 instances, ECS containers, Kubernetes pods). These instances have no public IPs. Outbound internet connection goes through the NAT Gateway.
3. **Database Subnet Tier**: Houses sensitive database clusters (e.g., RDS PostgreSQL, DynamoDB endpoints). This tier has no routes to the internet, NAT, or IGW, allowing connections *only* from the private application subnets.

---

## 2. Real DevOps Scenario: VPC peering Route conflicts

### Problem
A team peered two VPCs (`VPC-A` and `VPC-B`) to allow application servers in `VPC-A` to connect to a database in `VPC-B`. However, after establishing the peering connection, traffic failed to route, and connection requests timed out.

### Root Cause
1. **Missing Routes**: Establishing a peering connection only creates the network link. You must manually add route table entries pointing to the peering connection ID (`pcx-xxxx`).
2. **Overlapping CIDRs**: `VPC-A` was configured with `10.0.0.0/16` and `VPC-B` was configured with `10.0.0.0/16`. Because the IP ranges overlapped, the routers could not resolve cross-VPC destinations.

### Resolution
1. Destroyed and recreated `VPC-B` using a non-overlapping CIDR block: `172.16.0.0/16`.
2. Re-established the peering connection.
3. Added routes in the `VPC-A` route table:
   * Target: `172.16.0.0/16` -> Gateway: `pcx-123456789`
4. Added routes in the `VPC-B` route table:
   * Target: `10.0.0.0/16` -> Gateway: `pcx-123456789`

---

## 3. Security Best Practices

1. **Restrict SSH via Bastion Hosts**: Never expose port 22 to the public internet (`0.0.0.0/0`). Force administrators to connect to a public Bastion Host (or use Systems Manager Session Manager) and tunnel into private subnets from there.
2. **Adopt Principle of Least Privilege in Security Groups**: Restrict database ingress rules so they only accept connections coming from the specific Security Group ID of the app servers, rather than broad IP ranges.
3. **Implement Transit Encryption**: Ensure all internal microservices communicate using HTTPS with TLS certificates (MTLS), preventing packet-sniffing exploits.

---

## 4. Performance Optimization

1. **Optimize TCP Buffer Sizes**: Adjust TCP window parameters in `/etc/sysctl.conf` to handle high-bandwidth latency networks:
   ```ini
   net.ipv4.tcp_rmem = 4096 87380 16777216
   net.ipv4.tcp_wmem = 4096 65536 16777216
   ```
2. **Use Keep-Alive Connections**: Enable HTTP Keep-Alive in Nginx configurations to reuse existing TCP connections for subsequent client requests, cutting down RTT handshake delays.
3. **Increase MTU for Internal VPC Traffic**: Enable Jumbo Frames (MTU of 9000 bytes) on internal cloud network interfaces to reduce packet processing overhead.

---

## 5. Common Design Mistakes

* **Hardcoding Host IPs**: Designing applications to connect using raw IP addresses instead of DNS domains. If an instance restarts and gets a new IP, the application crashes.
* **Overlapping VPC CIDRs**: Creating VPC networks in different regions using the same `10.0.0.0/16` block, making future peering or hybrid VPN connections impossible.
* **Stateless NACL Misconfigurations**: Forgetting to write outbound return rules on ephemeral ports in Network ACLs, blocking response packet returns.
