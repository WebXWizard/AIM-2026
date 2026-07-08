# AWS Core Services: RDS (Relational Database Service)

This module covers AWS Relational Database Service (RDS), focusing on engine options, Multi-AZ high availability, Read Replicas, backup strategies, and connection troubleshooting.

---

## STEP 1: THEORY

### 1. What is RDS?
AWS RDS is a managed relational database service that allows you to set up, operate, and scale relational databases in the cloud. It supports six popular database engines: Amazon Aurora, PostgreSQL, MySQL, MariaDB, Oracle, and Microsoft SQL Server.

### 2. Why Was It Created?
Before RDS, running a database in production required a dedicated Database Administrator (DBA). They had to provision a physical server, install the OS and database engine, configure synchronous replication for high availability, manage tape backup rotations, and perform OS-level patching manually. Any human error could lead to massive data loss. RDS was created to automate these administrative tasks.

### 3. What Problem Does It Solve?
RDS solves the overhead of database maintenance and reliability. With a few clicks or API calls, you can configure backups, scale storage automatically, replicate data across Availability Zones, and patch database software with zero or minimal downtime.

### 4. Real-World Example
An e-commerce application uses PostgreSQL to store user transactions and order history. The application connects to a managed RDS PostgreSQL database. During Black Friday, the SRE team increases the RDS instance class to handle higher query volumes and adds two Read Replicas to offload reporting queries from the master write database.

### 5. Interview Explanation
> *"AWS RDS is a managed service for relational databases (PaaS). It abstracts physical hardware, database installation, patching, and backups. It provides High Availability (HA) via Multi-AZ synchronous replication and scalability via Read Replicas (asynchronous replication) to offload read-heavy workloads. Access is secured using VPC security groups, private subnets, and KMS encryption at rest."*

---

## STEP 2: ARCHITECTURE

Here is the architectural comparison between Multi-AZ deployment (High Availability) and Read Replicas (Scalability):

```text
  PRIMARY AVAILABILITY ZONE (AZ-A)       STANDBY AVAILABILITY ZONE (AZ-B)
  +------------------------------+       +------------------------------+
  |  [ App Server EC2 ]          |       |                              |
  |          │                   |       |                              |
  |          ▼ (Write / Read)    |       |                              |
  |  [ RDS Primary DB Instance ] ┼───────┼──────────────────────────────┼──┐
  |  * Read-Write Active         |       |  [ RDS Standby DB Instance ] |  │
  +------------------------------+       |  * Standby Passive           |  │
                                         +------------------------------+  │
                                            (Synchronous Replication)      │
                                                                           │ (Asynchronous
                                                                           │  Replication)
                                         READ REPLICA ZONE (AZ-C)          │
                                         +------------------------------+  │
                                         |  [ RDS Read Replica ] <─────────┘
                                         |  * Read-Only Active          |
                                         |  * Offloads Select queries   |
                                         +------------------------------+
```

---

## STEP 3: HANDS-ON LAB

### 1. Provision a PostgreSQL Database with AWS CLI

#### 1. Create a DB Subnet Group:
RDS instances require at least two subnets in different Availability Zones to support high availability.
```bash
aws rds create-db-subnet-group \
  --db-subnet-group-name my-db-subnet-group \
  --db-subnet-group-description "Subnet group for RDS DB" \
  --subnet-ids "subnet-09823adba1287e" "subnet-08123bcda5678f"
```
* **create-db-subnet-group**: Groups subnets across different AZs for database deployment.

#### 2. Create the Database Instance:
Run the following command to provision a small MySQL instance:
```bash
aws rds create-db-instance \
  --db-instance-identifier my-prod-db \
  --db-instance-class db.t3.micro \
  --engine mysql \
  --master-username admindb \
  --master-user-password SecurePassWord123! \
  --allocated-storage 20 \
  --db-subnet-group-name my-db-subnet-group \
  --vpc-security-group-ids sg-03829adba1287e \
  --backup-retention-period 7 \
  --multi-az
```
* **--db-instance-class db.t3.micro**: Hardware sizing (2 vCPU, 1GB RAM).
* **--engine mysql**: Specifies MySQL as the database type.
* **--allocated-storage 20**: Configures a 20 GB gp3 storage volume.
* **--backup-retention-period 7**: Keeps automated daily snapshots for 7 days.
* **--multi-az**: Automatically provisions an active-passive hot standby in a second AZ.

#### 3. Verify Connection using DB Client:
Once the database status is `available`, retrieve the endpoint:
```bash
aws rds describe-db-instances \
  --db-instance-identifier my-prod-db \
  --query "DBInstances[0].Endpoint.Address" \
  --output text
```

Connect from your EC2 instance in the same VPC:
```bash
mysql -h my-prod-db.c123456789.us-east-1.rds.amazonaws.com -u admindb -pSecurePassWord123!
```

---

## STEP 4: DEEP DIVE

### 1. Multi-AZ (HA) vs. Read Replicas (Scalability)
- **Multi-AZ**:
  - **Purpose**: Disaster Recovery (DR) and High Availability.
  - **Replication**: Synchronous (no data loss).
  - **Behavior**: AWS automatically updates the DNS CNAME record of your database to point to the Standby database if the Primary fails. The Standby is passive and does not accept read connections.
- **Read Replicas**:
  - **Purpose**: Query performance scaling.
  - **Replication**: Asynchronous (possible minor lag).
  - **Behavior**: Read replicas have their own DNS endpoints and accept read-only queries (e.g. analytics reports). You can promote a read replica to a standalone primary database if needed.

### 2. Backups & Snapshots
- **Automated Backups**: RDS automatically captures a full daily backup (during a user-defined backup window) and stores transaction logs. This allows Point-in-Time Recovery (PITR) to any second within the retention window (up to 35 days).
- **Manual Snapshots**: User-initiated backups that persist even if you delete the RDS database instance.

### 3. Database Security
- **Isolation**: Always deploy RDS in **Private Subnets**. Web applications in public subnets talk to RDS over private network IPs.
- **Encryption**: Enable AWS KMS (Key Management Service) encryption at rest to encrypt databases, snapshots, and backups. SSL/TLS must be used to encrypt connections in-transit.

---

## STEP 5: TROUBLESHOOTING

### 1. Connection Timeout (Cannot Connect to DB)
- **Problem**: Connection hangs indefinitely and returns `Connection timed out`.
- **Cause**: Security Group or Network routing block.
  1. The RDS security group does not allow inbound traffic on port 3306 (MySQL) or 5432 (PostgreSQL) from the EC2 instance's IP or security group.
  2. The database is in a private subnet and the client is trying to connect from the public internet without a VPN or Bastion host.
- **Fix**: Edit the RDS Security Group inbound rules. Add a rule: Type = MySQL/Aurora (3306), Source = Security Group of the client EC2 instance.

### 2. Database Storage Full
- **Problem**: Database goes into `storage-full` status and blocks write operations.
- **Fix**: Enable **Storage Autoscaling** in the RDS configuration settings. This allows RDS to dynamically increase storage allocation (up to a defined threshold) when free space falls below 10%.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What database engines does RDS support?
  - **A**: PostgreSQL, MySQL, MariaDB, Oracle, Microsoft SQL Server, and Amazon Aurora.
- **Q**: What is the minimum number of subnets required to create an RDS DB Subnet Group?
  - **A**: A minimum of two subnets located in two different Availability Zones (AZs) in the region.

### 2. Intermediate Questions
- **Q**: If a primary Multi-AZ database fails, do you need to change the database connection string in your application code?
  - **A**: No. RDS manages the DNS CNAME updates automatically. The database endpoint URL remains exactly the same; it will point to the standby instance within ~60-120 seconds.
- **Q**: Can you encrypt an existing unencrypted RDS database?
  - **A**: No, you cannot enable encryption directly on an active unencrypted RDS instance. You must take a manual snapshot of the database, copy that snapshot while selecting the encryption option, and restore a new DB instance from the encrypted snapshot copy.

### 3. Advanced Questions
- **Q**: Explain the difference between RDS Multi-AZ and Aurora Global Databases.
  - **A**: Multi-AZ replicates databases synchronously within a single AWS region across different AZs for high availability. Aurora Global Databases replicate asynchronously across *multiple different AWS regions* for global disaster recovery and low-latency reads.
- **Q**: How does AWS manage minor and major DB version upgrades in RDS?
  - **A**: Minor version upgrades can be configured to occur automatically during the maintenance window. Major upgrades require manual modification and will cause downtime because the database engine files must be converted.

### 4. Scenario-Based Questions
- **Q**: *"Our read-heavy database is experiencing high CPU usage (>90%), impacting application responsiveness. How can we fix this without upgrading to a larger database instance?"*
  - **A**: First, analyze long-running queries and create indexes. If the queries are optimized, launch one or more RDS **Read Replicas** and update the application code to route `SELECT` queries to the replica endpoints, keeping the primary database for `INSERT`/`UPDATE`/`DELETE` queries only.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Robinhood (Financial Transactions & Storage)
Robinhood utilizes RDS PostgreSQL databases with Multi-AZ configuration to ensure strict transaction ACID compliance. In case of AZ failures, the database fails over automatically without disrupting user stock trade executions.

---

## STEP 8: PROJECT

Let's write a shell script to automate creating a manual backup snapshot of our production RDS database before deployment:

```bash
#!/bin/bash
# backup_rds.sh - Create manual RDS database snapshot

DB_IDENTIFIER="my-prod-db"
DATE_TAG=$(date +%Y-%m-%d-%H-%M)
SNAPSHOT_NAME="${DB_IDENTIFIER}-predeploy-${DATE_TAG}"

echo "Starting database snapshot for ${DB_IDENTIFIER}..."

aws rds create-db-snapshot \
  --db-instance-identifier "$DB_IDENTIFIER" \
  --db-snapshot-identifier "$SNAPSHOT_NAME"

# Wait until the snapshot is available
echo "Waiting for snapshot creation to complete..."
aws rds wait db-snapshot-completed \
  --db-snapshot-identifier "$SNAPSHOT_NAME"

echo "Snapshot successfully created: ${SNAPSHOT_NAME}"
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Create a DB subnet group using AWS CLI.
2. Launch a MySQL RDS instance in a private subnet.
3. Modify the database to enable Storage Auto-scaling.
4. Create a read-replica database for the MySQL instance.
5. Delete the database and ensure a final snapshot is created.

### Debugging Tasks (5)
1. **Scenario**: You get `Cannot connect to RDS database: Connection timed out`. *Fix*: Check the DB security group inbound rules and ensure port 3306 or 5432 is open.
2. **Scenario**: RDS creation fails with `DBSubnetGroupDoesNotCoverEnoughAZs`. *Fix*: Modify your subnet group to include subnets in at least two separate Availability Zones.
3. **Scenario**: Disk capacity runs out, causing the DB to be read-only. *Fix*: Increase the allocated storage or enable storage autoscale using `aws rds modify-db-instance`.
4. **Scenario**: The database is running slowly during batch processing. *Fix*: Look at CloudWatch RDS CPU and WriteIOPS metrics; change storage class from gp2 to gp3 with higher provisioned IOPS.
5. **Scenario**: You delete an RDS instance but forgot to save a snapshot. *Fix*: If automated backups were enabled, you can perform a Point-in-Time recovery (PITR) to any second before the deletion occurred (provided the retention period has not expired).

---

## STEP 10: REVISION NOTES

### RDS CLI commands
- `aws rds create-db-instance`: Provision a managed database.
- `aws rds create-db-snapshot`: Take a manual snapshot backup.
- `aws rds describe-db-instances`: Fetch engine status and endpoint address.
- `aws rds delete-db-instance`: Delete a database instance.
