# AWS Core Services: Route 53 (Domain Name System)

This module covers Amazon Route 53, detailing Hosted Zones (Public/Private), record types (A, CNAME, Alias, TXT), routing policies (Weighted, Latency, Geolocation, Failover), and DNS validation for SSL certificates.

---

## STEP 1: THEORY

### 1. What is Route 53?
Amazon Route 53 is a highly available and scalable cloud Domain Name System (DNS) web service. It is designed to give developers and businesses an extremely reliable and cost-effective way to route end users to internet applications by translating names like `www.example.com` into numeric IP addresses like `192.0.2.1` that computers use to connect to each other.

### 2. Why Was It Created?
Before Route 53, setting up a domain DNS required managing BIND servers on physical Linux hosts or using domain registrars' default tables. Registrars lacked deep cloud integrations, meaning if an application load balancer changed its IP, the DNS would break. Route 53 was created to resolve DNS queries globally with low latency, integrated directly with AWS resources.

### 3. What Problem Does It Solve?
Route 53 solves the problem of high-availability DNS routing and integration. It integrates natively with AWS resources (ALBs, S3, CloudFront) to automatically handle dynamic IP changes. It also supports smart routing strategies based on latency, server health, and geographic location.

### 4. Real-World Example
A global streaming service has application deployments in Virginia (USA) and Frankfurt (Germany). When a user in Munich types the URL, Route 53 evaluates the network latency and routes the request to the Frankfurt server. If the Frankfurt server crashes, Route 53 health checks detect it and automatically route the user to Virginia.

### 5. Interview Explanation
> *"Amazon Route 53 is AWS's managed DNS service operating at port 53. It supports Public Hosted Zones (for internet domains) and Private Hosted Zones (for internal VPC routing). It offers multiple routing policies including Simple, Weighted, Latency, Geolocation, and Active-Passive Failover. A key feature is the Alias record, which allows pointing the root domain (zone apex) directly to AWS resources (like an ALB) without paying DNS lookup fees."*

---

## STEP 2: ARCHITECTURE

Here is the flow of DNS resolution via Route 53 pointing to an active Application Load Balancer (ALB):

```text
  [ User Client ] (Types: api.devops.com)
         │
         ▼ (DNS Query)
  +-------------------------------------------------------------+
  |                   AWS Route 53 Name Server                  |
  |                                                             |
  |  1. Locates Hosted Zone: devops.com                         |
  |  2. Evaluates Record: api.devops.com (Alias to ALB)         |
  |  3. Evaluates Failover Health Checks                         |
  +-----------------------------┬-------------------------------+
                                │
                                ▼ (Returns ALB DNS CNAME)
  [ User Client ] ──────────────┼───────────────────────────────┐
                                                                ▼
                                                      +--------------------+
                                                      |  App Load Balancer |
                                                      |  (Routes to EC2)   |
                                                      +--------------------+
```

---

## STEP 3: HANDS-ON LAB

### 1. Create a Public Hosted Zone and Configure DNS Alias Records

#### 1. Create a Public Hosted Zone:
```bash
aws route53 create-hosted-zone \
  --name devops-practice.com \
  --caller-reference "my-practice-zone-001"
```
Record the `Id` (e.g. `/hostedzone/Z0123456789ABC`) and the list of `NameServers` output. You would configure these name servers in your domain registrar (GoDaddy, Namecheap) to delegate DNS authority to AWS.

#### 2. Create an Alias Record pointing to an ALB:
To point a domain directly to an ALB, we use an **Alias** record. Save the following record configuration as `create-record.json`:
```json
{
  "Comment": "Point api.devops-practice.com to ALB",
  "Changes": [
    {
      "Action": "CREATE",
      "ResourceRecordSet": {
        "Name": "api.devops-practice.com.",
        "Type": "A",
        "AliasTarget": {
          "HostedZoneId": "Z35NXFJG6Y05BB",
          "DNSName": "my-load-balancer-123456789.us-east-1.elb.amazonaws.com.",
          "EvaluateTargetHealth": true
        }
      }
    }
  ]
}
```
*Note*: `HostedZoneId` inside the `AliasTarget` is the canonical hosted zone ID for the load balancer (this varies by region; `Z35NXFJG6Y05BB` is us-east-1).

Apply the record:
```bash
aws route53 change-resource-record-sets \
  --hosted-zone-id /hostedzone/Z0123456789ABC \
  --change-batch file://create-record.json
```

#### 3. Verify DNS Resolution:
Query the name server directly:
```bash
nslookup api.devops-practice.com ns-123.awsdns-12.com
```

---

## STEP 4: DEEP DIVE

### 1. CNAME vs. Alias Records
- **CNAME (Canonical Name)**:
  - **Behavior**: Maps a DNS name to another DNS name.
  - **Constraint**: Cannot be created at the zone apex (e.g., you can map `www.domain.com` but not raw `domain.com` itself).
  - **Cost**: Subject to standard DNS lookup fees.
- **Alias Record (AWS Specific)**:
  - **Behavior**: Acts as a pointer that resolves directly to an AWS resource.
  - **Constraint**: Can be created at the zone apex (root domain).
  - **Cost**: Queries to Alias records pointing to ALBs, CloudFront, S3 buckets are free.

### 2. DNS Routing Policies
- **Simple**: Route requests to a single resource or list of static IPs.
- **Weighted**: Distribute traffic across resources based on percentages (e.g., 90% to active stack, 10% to canary test server).
- **Latency**: Route traffic to the AWS region that provides the lowest network latency for the user.
- **Failover (Active-Passive)**: Route traffic to the Primary resource; if health checks fail, Route 53 automatically redirects users to a secondary standby endpoint (like a static error site on S3).
- **Geolocation**: Route traffic based on the user's geographic location (continent, country, or state).

---

## STEP 5: TROUBLESHOOTING

### 1. DNS Record Changes Not Propagating
- **Problem**: You updated a record, but clients are still receiving the old IP address.
- **Cause**: **TTL (Time to Live)** caching. Operating systems, local routers, and DNS resolvers cache DNS records for the duration of the TTL.
- **Fix**: Lower the TTL (e.g., to 60 seconds) *before* making the IP change, wait for the old TTL to expire, perform the migration, and then restore the TTL to a higher value (e.g., 3600 seconds) to optimize caching.

### 2. Private Hosted Zone Records Not Resolving inside VPC
- **Problem**: You created a private hosted zone (e.g., `internal.local`) and mapped it to a VPC, but EC2 instances inside that VPC cannot resolve the records.
- **Cause**: VPC attributes disabled.
- **Fix**: Ensure that `enableDnsSupport` and `enableDnsHostnames` are set to `true` in the VPC configuration.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is the default port for DNS?
  - **A**: DNS operates on Port `53` using both TCP and UDP.
- **Q**: What is a Hosted Zone?
  - **A**: A container for DNS records that defines how traffic is routed for a specific domain name and all of its subdomains.

### 2. Intermediate Questions
- **Q**: Why can't you use a CNAME record at the zone apex (e.g., pointing `mycompany.com` to an ALB)?
  - **A**: The DNS protocol standards (RFCs) state that the zone apex record must point to an A/AAAA record (IP addresses) and cannot be a CNAME. AWS resolves this by offering **Alias** records.
- **Q**: How does Route 53 Active-Passive Failover work?
  - **A**: You create a primary record with a health check, and a secondary backup record. Route 53 continually monitors the primary target. If the health check fails, Route 53 alters the DNS responses, sending traffic to the backup target.

### 3. Advanced Questions
- **Q**: How does Route 53 resolve queries for Private Hosted Zones?
  - **A**: Queries are sent to the VPC DNS Resolver (often called the Route 53 Resolver, located at the base VPC CIDR plus 2, e.g., `10.0.0.2`). This internal resolver checks if a Private Hosted Zone matches the VPC before querying public name servers.
- **Q**: What is DNS SEC (Domain Name System Security Extensions) and does Route 53 support it?
  - **A**: Yes. DNSSEC protects DNS records from spoofing or man-in-the-middle poisoning attacks by signing DNS queries cryptographically.

### 4. Scenario-Based Questions
- **Q**: *"We have a web application deployed in Ireland and Virginia. If the Ireland database goes down, we want to stop routing users to Ireland to prevent error screens. How do you automate this using Route 53?"*
  - **A**: Create **Latency-based** records for both regions, but associate each with a Route 53 **Health Check**. Route 53 health checks can query an endpoint on the application (e.g., `/health`). If the Ireland endpoint returns an HTTP 500 because the database is offline, Route 53 marks that record unhealthy and routes European users to the Virginia endpoint.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Dow Jones (Multi-Region Traffic Management)
Dow Jones uses Route 53 Latency-Based routing to direct international readers to regional AWS stacks. During market open hours, this keeps user connection load distributed dynamically, guaranteeing sub-second page rendering for global stock tickers.

---

## STEP 8: PROJECT

Let's write a script using AWS CLI to check if a Route 53 record exists, update its target value, and query local DNS to verify update:

```bash
#!/bin/bash
# update_dns.sh - Updates a DNS record set targets and verifies propagation

ZONE_ID="/hostedzone/Z0123456789ABC"
RECORD_NAME="test-api.devops-practice.com"
NEW_IP="203.0.113.80"

# 1. Generate update batch JSON
cat <<EOF > change-batch.json
{
  "Changes": [
    {
      "Action": "UPSERT",
      "ResourceRecordSet": {
        "Name": "$RECORD_NAME.",
        "Type": "A",
        "TTL": 60,
        "ResourceRecords": [
          {
            "Value": "$NEW_IP"
          }
        ]
      }
    }
  ]
}
EOF

echo "Updating DNS Record $RECORD_NAME to point to $NEW_IP..."
aws route53 change-resource-record-sets \
  --hosted-zone-id "$ZONE_ID" \
  --change-batch file://change-batch.json

# 2. Wait 10 seconds for regional propagation
echo "Waiting 10 seconds for initial sync..."
sleep 10

# 3. Verify via dig
echo "Verifying DNS records..."
dig +short "$RECORD_NAME"
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Create a private hosted zone mapped to your VPC.
2. Create an A record mapping `db.internal.local` to your private RDS IP.
3. Set up a Weighted Routing policy with a 50/50 split between two test IPs.
4. Configure an HTTP health check on a mock endpoint.
5. Setup a TXT record for email security domain verification.

### Debugging Tasks (5)
1. **Scenario**: DNS validation record for ACM is added, but SSL shows `Pending Validation`. *Fix*: Check that the domain name matches exactly (CNAME name and value) as provided by ACM.
2. **Scenario**: You update an A record but `ping` still hits the old server IP. *Fix*: Clear your local OS DNS cache (`ipconfig /flushdns` on Windows or `sudo systemd-resolve --flush-caches` on Linux).
3. **Scenario**: Route 53 health check shows unhealthy despite the web server running. *Fix*: Ensure the web server's Security Group allows incoming connections from AWS Route 53 IP ranges.
4. **Scenario**: A private hosted zone record resolves for your EC2 instances but not on your local machine VPN client. *Fix*: Configure your local VPN settings to forward DNS requests to the VPC DNS resolver IP.
5. **Scenario**: You get `InvalidChangeBatch` error when applying CLI record update. *Fix*: Ensure that domain record syntax contains trailing periods (e.g. `example.com.`).

---

## STEP 10: REVISION NOTES

### Route 53 CLI commands
- `aws route53 create-hosted-zone`: Initialize domain namespaces.
- `aws route53 list-resource-record-sets --hosted-zone-id <id>`: Inspect existing records.
- `aws route53 change-resource-record-sets`: Add or update records.
