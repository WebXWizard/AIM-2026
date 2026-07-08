# AWS Core Services: EC2 (Elastic Compute Cloud)

This module covers AWS virtual machine scaling, instance families, EBS storage mapping, billing optimization, and instance metadata controls.

---

## STEP 1: THEORY

### 1. What is EC2?
AWS EC2 provides secure, resizable compute capacity in the cloud. It allows you to boot virtual servers (called **instances**) running Ubuntu, Amazon Linux, Windows, or RedHat in seconds.

### 2. Why Was It Created?
Before EC2, companies had to purchase physical rack servers, hook them up to local switches, and manage virtualization software (like VMware). Upgrading a server's RAM required turning off the host and opening the casing. EC2 virtualized hardware, allowing servers to scale up or down programmatically.

### 3. What Problem Does It Solve?
EC2 solves the problem of server scaling and sizing. Instead of ordering a server that sits idle 80% of the time, you rent virtual servers and pay only for the exact seconds they are turned on.

### 4. Real-World Example
An e-commerce API server runs on an EC2 instance. If traffic increases, auto-scaling automatically spins up 4 identical EC2 instances to distribute the checkout load.

### 5. Interview Explanation
> *"AWS EC2 is an infrastructure-as-a-service (IaaS) offering that allows us to launch virtual servers. We configure them by selecting an AMI (Operating System image), an Instance Type (CPU and Memory limits), and attaching EBS volumes for persistent block storage. Security Groups act as stateful firewalls controlling network access."*

---

## STEP 2: ARCHITECTURE

Here is how an EC2 instance is hosted and communicates with EBS storage inside an Availability Zone:

```text
  AWS PHYSICAL HOST MACHINE
  +-------------------------------------------------------------+
  |  Hypervisor (AWS Nitro / Xen)                               |
  |                                                             |
  |  +--------------------+             +--------------------+  |
  |  |   EC2 Instance A   |             |   EC2 Instance B   |  |
  |  |  * Ubuntu Guest OS |             |  * Amazon Linux OS |  |
  |  +---------┬----------+             +----------┬---------+  |
  +------------│-----------------------------------|------------+
               │                                   │
               │ (Dedicated Network Link)          │
               ▼                                   ▼
  +--------------------+               +--------------------+
  |  EBS Disk Volume   |               |  EBS Disk Volume   |
  |  (gp3 block data)  |               |  (gp3 block data)  |
  +--------------------+               +--------------------+
```

---

## STEP 3: HANDS-ON LAB

### 1. Provision a Web Server with Auto-Bootstrap

#### Launch the EC2 Instance:
Save this bootstrap script as `userdata.sh`:
```bash
#!/bin/bash
sudo apt-get update -y
sudo apt-get install -y apache2
sudo systemctl start apache2
sudo systemctl enable apache2
echo "<h1>Hello from DevOps EC2 Lab!</h1>" | sudo tee /var/www/html/index.html
```

Run the run-instances CLI command:
```bash
aws ec2 run-instances \
  --image-id ami-0c7217cdde317cfec \
  --count 1 \
  --instance-type t2.micro \
  --key-name my-key \
  --security-group-ids sg-03829adba1287e \
  --user-data file://userdata.sh
```
* **run-instances**: Launch virtual servers.
* **--instance-type t2.micro**:Sizing option (1 vCPU, 1GB RAM).
* **--user-data**: Injects a script that runs automatically as root during the very first boot.

---

## STEP 4: DEEP DIVE

### 1. Instance Types & Families
AWS groups instances into families optimized for different workloads:
- **T/M (General Purpose)**: Balanced CPU and Memory (good for web servers, dev environments).
- **C (Compute Optimized)**: High-performance CPUs (good for batch processing, machine learning compilation).
- **R/X (Memory Optimized)**: Large RAM pools (good for in-memory databases like Redis).
- **I/D (Storage/I/O Optimized)**: High-speed local SSD storage (good for search indexes, distributed databases).

### 2. Purchase Sizing Options
- **On-Demand**: Pay by the second. Flexible but expensive.
- **Spot Instances**: Bid on spare AWS capacity at up to a 90% discount. AWS can terminate them with a 2-minute warning if they need capacity back (good for stateless batch tasks).
- **Savings Plans / Reserved**: Commit to consistent compute usage for 1-3 years in exchange for up to 72% discount.

---

## STEP 5: TROUBLESHOOTING

### 1. Status Check Failures (1/2 or 0/2 Checks)
- **Problem**: EC2 console shows status checks failing.
- **Cause**:
  - **System Status Check (Host hardware)**: The underlying physical AWS server is failing.
  - **Instance Status Check (Guest OS)**: Your operating system crashed, ran out of memory, or failed to boot due to a syntax error in `/etc/fstab`.
- **Fix**: For system failure, **Stop** and **Start** the instance (this forces it to migrate to a healthy physical host). For instance failure, detach the EBS OS volume, mount it to a recovery instance, repair the files, and attach it back.

### 2. Lost SSH Key Access
- **Problem**: You deleted or lost your private `.pem` SSH key file.
- **Fix**: Stop the instance, detach the OS root EBS volume, attach it as a secondary data drive to a running temporary EC2 instance, copy your new public key to the `/home/ubuntu/.ssh/authorized_keys` file on that drive, detach it, and mount it back to the original instance.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is an AMI?
  - **A**: Amazon Machine Image. It is a pre-packaged template containing the Operating System, configurations, and baseline software required to launch an instance.
- **Q**: Are EBS volumes deleted when an instance is terminated?
  - **A**: By default, the root EBS volume is deleted. Extra data volumes are preserved unless the "Delete on Termination" attribute was checked.

### 2. Intermediate Questions
- **Q**: What is the difference between EBS gp2 and gp3 volumes?
  - **A**: gp2 performance (IOPS) is tied to volume size. gp3 decouples size and IOPS, allowing you to configure throughput and speed independently, saving cost.
- **Q**: How does instance metadata service v2 (IMDSv2) improve security?
  - **A**: It prevents Server-Side Request Forgery (SSRF) attacks by requiring session-oriented HTTP PUT requests to acquire a token before exposing instance metadata.

### 3. Advanced Questions
- **Q**: What is the difference between EBS and Instance Store?
  - **A**: EBS is network-attached storage that persists independently of the instance lifetime. Instance Store is physically attached SSD storage on the host machine; it offers extremely low latency but is ephemeral (data is lost if the instance stops).

### 4. Scenario-Based Questions
- **Q**: *"We have a high-throughput processing app that is experiencing severe network latency when EC2 instances talk to each other in the same region. How do you resolve this?"*
  - **A**: Launch the EC2 instances inside a **Placement Group** configured with a **Cluster** strategy. This launches the instances on physical hosts next to each other inside the same rack, reducing network latency to microseconds.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Airbnb (Cost Optimization via Spot Instances)
Airbnb runs hundreds of stateless testing and data pipelines. They coordinate Spot Instances using Auto-Scaling groups, reducing their test compute costs by millions of dollars monthly.

---

## STEP 8: PROJECT

Let's write a script to monitor local disk usage on an EC2 instance and publish the metric to CloudWatch:

```bash
#!/bin/bash
# report_disk.sh - Publish disk metrics to AWS CloudWatch

INSTANCE_ID=$(token=$(curl -s -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 60") && curl -s -H "X-aws-ec2-metadata-token: $token" http://169.254.169.254/latest/meta-data/instance-id)
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}' | cut -d% -f1)

aws cloudwatch put-metric-data \
  --metric-name DiskUsage \
  --namespace EC2Custom \
  --value "$DISK_USAGE" \
  --dimensions InstanceId="$INSTANCE_ID"
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Launch a t2.micro instance using the AWS CLI.
2. Terminate the instance using its instance ID.
3. Attach an elastic IP to an active EC2 instance.
4. Retrieve the public DNS name of an instance.
5. Create a snapshot of an active EBS volume.

### Debugging Tasks (5)
1. **Scenario**: You run a script on boot, but Nginx is not installed. *Fix*: Check the cloud-init logs at `/var/log/cloud-init-output.log` to identify syntax errors in your user data script.
2. **Scenario**: You get `ssh: Permission denied (publickey)`. *Fix*: Ensure you are using the correct default user (e.g. `ubuntu` for Ubuntu, `ec2-user` for Amazon Linux).
3. **Scenario**: You cannot start an instance: `InstanceLimitExceeded`. *Fix*: Your AWS account has hit its regional instance limits. Request a quota increase or terminate inactive instances.
4. **Scenario**: You get `UnsupportedOperation: CPU virtualization not supported`. *Fix*: Change the AMI or instance type; older AMIs cannot run on newer virtualization architectures.
5. **Scenario**: An instance stops on its own immediately after boot. *Fix*: Inspect the volume configuration; this happens if the EBS volume limit is reached or the volume is corrupted.

---

## STEP 10: REVISION NOTES

### Instance CLI commands
- `aws ec2 run-instances`: Boot instances.
- `aws ec2 stop-instances --instance-ids <id>`: Stop instance.
- `aws ec2 start-instances --instance-ids <id>`: Start instance.
- `aws ec2 terminate-instances --instance-ids <id>`: Terminate instance.
