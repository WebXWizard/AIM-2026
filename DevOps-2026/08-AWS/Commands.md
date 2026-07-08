# 💻 AWS CLI Commands & Configuration Files

This document details AWS CLI configuration structures, explains credential files line-by-line, and covers managing resources using the AWS CLI.

---

## 1. Directory Structure: `~/.aws/`

The AWS CLI stores local access keys and profile preferences in the user's home directory:

```text
~/.aws/ (AWS Configuration Directory)
├── config       -> Default region settings, output formats, and profiles overrides
└── credentials  -> Secret IAM access keys associated with profiles
```

---

## 2. Configuration Files Explained Line-by-Line

### A. AWS Profile Configurations (`~/.aws/config`)

This configuration declares profiles and default output targets.

```ini
[default]
region = us-east-1
# Line Explanation: Sets the default target region to North Virginia (us-east-1) for all API requests.

output = json
# Line Explanation: Formats the CLI stdout outputs in standard structured JSON. (Alternate formats: text, table).

[profile staging]
region = us-west-2
output = table
# Line Explanation: Creates a secondary profile named "staging" targeting Oregon (us-west-2) and printing results in tables.
```

### B. AWS Access Credentials (`~/.aws/credentials`)

This file stores cryptographic access keys for authentication.

```ini
[default]
aws_access_key_id = AKIAIOSFODNN7EXAMPLE
# Line Explanation: The public Access Key ID associated with your IAM user account.

aws_secret_access_key = wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
# Line Explanation: The private Secret Access Key. Used to sign API headers cryptographically.

[staging]
aws_access_key_id = AKIAPRODSTAGING001
aws_secret_access_key = zk81F/aBcDeFgHiJkLmNoPqRsTuVwXyZEXAMPLE
# Line Explanation: Staging profile credentials. Access variables using the CLI flag: --profile staging.
```

---

## 3. Command Reference Guide: AWS CLI

Every command below includes syntax, parameter options, and real production usage notes.

---

### A. Compute & Instances (EC2)

#### 1. `aws ec2 run-instances` (Launch EC2 Virtual Machines)
* **Syntax**: `aws ec2 run-instances [options]`
* **Common Options**:
  * `--image-id`: Target AMI (Amazon Machine Image) ID.
  * `--count`: Number of instances to launch.
  * `--instance-type`: Hardware size profile (e.g. t3.micro, m5.large).
  * `--key-name`: Name of the SSH key pair to attach.
  * `--security-group-ids`: List of Security Groups to assign.
* **Command Example**:
  ```bash
  aws ec2 run-instances \
    --image-id ami-0c7217cdde317cfec \
    --count 1 \
    --instance-type t3.micro \
    --key-name prod-ssh-key \
    --security-group-ids sg-0123456789abcdef0
  ```
* **Production Use Case**: Automating server provisioning during auto-scaling setups or backup restore validations.

---

### B. Object Storage (S3)

#### 2. `aws s3 cp` (Copy Files to/from S3)
* **Syntax**: `aws s3 cp <source> <destination> [options]`
* **Common Options**:
  * `--recursive`: Copy directories recursively.
  * `--sse`: Enable Server-Side Encryption (e.g. `AES256`).
* **Command Example**:
  ```bash
  aws s3 cp /var/log/nginx/access.log s3://prod-logs-bucket/nginx/access.log --sse AES256
  ```
* **Production Use Case**: Backing up local system logs or build artifacts to secure S3 storage.

#### 3. `aws s3 sync` (Synchronize Directories)
* **Syntax**: `aws s3 sync <source_dir> <destination_dir> [options]`
* **Common Options**:
  * `--delete`: Delete files in the destination that do *not* exist in the source.
* **Command Example**:
  ```bash
  aws s3 sync /var/www/html/ s3://static-website-bucket/ --delete
  ```
* **Production Use Case**: Deploying static websites or synchronizing shared storage directories to backup buckets.

---

### C. Access Control & Identity (IAM)

#### 4. `aws iam create-user` (Create IAM Users)
* **Syntax**: `aws iam create-user --user-name <username>`
* **Command Example**:
  ```bash
  aws iam create-user --user-name developer-john
  ```

#### 5. `aws iam attach-user-policy` (Assign Permissions)
* **Syntax**: `aws iam attach-user-policy --user-name <username> --policy-arn <arn>`
* **Command Example**:
  ```bash
  aws iam attach-user-policy \
    --user-name developer-john \
    --policy-arn arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess
  ```
* **Production Use Case**: Automating employee onboarding workflows, granting read-only access to S3 resources programmatically.
```
