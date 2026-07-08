# 🏭 Production Operations & Best Practices: AWS Cloud

This document details how companies configure scalable AWS cloud infrastructure, secure instance configurations, optimize storage costs, and avoid common design mistakes.

---

## 1. Production Example: Multi-Account Landing Zones

In high-scale production systems, running all resources in a single AWS account is unsafe. A single compromised credential or billing issue can bring down the entire company.
Enterprises use **AWS Organizations** to set up a **Multi-Account Landing Zone**:

```text
 AWS Organization (Root)
 ├── Security OU (Organizational Unit)
 │   ├── Log Archive Account (Centralized CloudTrail, S3 bucket lock)
 │   └── Security Tooling Account (IAM Security Audit, GuardDuty alerts)
 ├── Core Services OU
 │   └── Network Shared Account (Centralized transit VPC, VPN connections)
 └── Workloads OU
     ├── Development Account (Sandbox tests, low resource limits)
     ├── Staging Account (Mirror production setups)
     └── Production Account (Highly restricted IAM access, active workloads)
```

By isolating environments into separate AWS accounts, companies enforce hard boundaries (blasts cells) preventing development failures or test workloads from impacting live production databases.

---

## 2. Real DevOps Scenario: Remediating Leaked IAM Keys

### Problem
An engineer mistakenly uploaded their AWS CLI `credentials` file containing a root access key to a public GitHub repository. Within 3 minutes, automated scripts detected the key and began launching 20 GPU-heavy EC2 instances in multiple regions for crypto-mining, resulting in a $15,000 bill.

### Resolution
The DevOps and security teams resolved this using incident response steps:
1. **Quarantine the account**: Disabled the compromised IAM Access Key in the console immediately.
2. **Terminate unauthorized instances**: Terminated the crypto-mining EC2 instances across all regions using script loops:
   ```bash
   for region in us-east-1 us-west-2 eu-west-1; do
       instances=$(aws ec2 describe-instances --region $region --filters "Name=instance-state-name,Values=running" --query "Reservations[*].Instances[*].InstanceId" --output text)
       if [ ! -z "$instances" ]; then
           aws ec2 terminate-instances --region $region --instance-ids $instances
       fi
   done
   ```
3. **Migrate to IAM Roles**: Reconfigured all application servers to use EC2 Instance Profiles (IAM Roles) instead of long-lived access keys.
4. **Implement Billing Alerts**: Configured CloudWatch Billing Alarms to send SMS alerts if projected monthly costs exceed the budget threshold ($500).

---

## 3. Security Best Practices

1. **Delete Root Access Keys**: Never create or use Access Keys for the root account. Lock root access using multi-factor authentication (MFA).
2. **Apply Principle of Least Privilege in IAM Policies**: Avoid using wildcard permissions (e.g. `Action: "s3:*"` on `"Resource: "*"`). Scope policies to allow only specific actions on targeted ARNs.
3. **Enable CloudTrail**: Enable AWS CloudTrail globally across all regions to record a complete API audit trail of who performed what actions in your account.

---

## 4. Performance & Cost Optimization

1. **Use S3 Lifecycle Policies**: Configure rules to automatically transition older logs or backups from S3 Standard to S3 Glacier or delete them entirely after 90 days:
   ```json
   # Transition to Glacier after 30 days, delete after 90 days
   ```
2. **Leverage EC2 Spot Instances**: Use Spot Instances for stateless, containerized worker nodes inside Auto Scaling Groups, lowering compute costs by up to 90% compared to On-Demand prices.
3. **Use gp3 Volumes**: Default your storage blocks (EBS) to the newer `gp3` volume type instead of `gp2`, providing 20% cheaper storage costs and independent IOPS provisioning.

---

## 5. Common Configuration Mistakes

* **Leaving S3 Buckets Public**: Configuring S3 buckets with public read permissions, exposing database dumps or customer documents to public scrapers.
* **Exposing SSH/Database Ports**: Opening port 22 or 3306 to `0.0.0.0/0` in Security Groups instead of restricting ingress to specific administrator IPs or app security group IDs.
* **Not Setting Billing Alarms**: Failing to configure billing thresholds, leading to unexpected cloud bills from idle resources or security compromises.
* **Using long-lived credentials**: Distributing raw IAM Access Keys to developers or storing them in code configs instead of using IAM Roles with temp credentials.
```
