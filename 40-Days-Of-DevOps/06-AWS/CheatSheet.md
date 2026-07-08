# 📋 AWS CLI Cheat Sheet (One-Page Reference)

A hand-picked reference for AWS CLI commands and resource management across EC2, IAM, S3, and VPC.

---

## 🔐 IAM Management
* **`aws iam list-users`** - Lists all IAM users in the AWS account.
* **`aws iam create-user --user-name <name>`** - Creates a new IAM user.
* **`aws iam attach-user-policy --user-name <name> --policy-arn arn:aws:iam::aws:policy/AdministratorAccess`** - Attaches an admin policy to a user.
* **`aws iam create-role --role-name <name> --assume-role-policy-document file://trust-policy.json`** - Creates an IAM role.
* **`aws sts get-caller-identity`** - Shows active credentials details (account, ARN, user ID).

---

## 💻 EC2 & EBS Compute
* **`aws ec2 describe-instances --query "Reservations[*].Instances[*].[InstanceId,State.Name,PublicIpAddress]"`** - Lists all instances with their state and IP.
* **`aws ec2 start-instances --instance-ids <id>`** - Starts a stopped EC2 instance.
* **`aws ec2 stop-instances --instance-ids <id>`** - Stops a running EC2 instance.
* **`aws ec2 reboot-instances --instance-ids <id>`** - Reboots an instance.
* **`aws ec2 run-instances --image-id ami-0c55b159cbfafe1f0 --count 1 --instance-type t2.micro --key-name MyKeyPair --security-group-ids sg-903004f8`** - Launches a new EC2 instance.

---

## 🌐 VPC & Networking
* **`aws ec2 describe-vpcs`** - Lists details of all VPCs in the active region.
* **`aws ec2 describe-subnets --filters "Name=vpc-id,Values=<vpc-id>"`** - Lists all subnets inside a target VPC.
* **`aws ec2 create-security-group --group-name <name> --description "<desc>" --vpc-id <vpc-id>`** - Creates a security group.
* **`aws ec2 authorize-security-group-ingress --group-id <sg-id> --protocol tcp --port 80 --cidr 0.0.0.0/0`** - Allows port 80 traffic to a security group.

---

## 🪣 S3 Object Storage
* **`aws s3 ls`** - Lists all S3 buckets in your AWS account.
* **`aws s3 mb s3://my-unique-bucket-name`** - Creates a new S3 bucket (Make Bucket).
* **`aws s3 cp file.txt s3://my-bucket/`** - Copies a local file to an S3 bucket.
* **`aws s3 sync local-folder/ s3://my-bucket/folder/`** - Syncs a local directory with an S3 bucket (copies only new/changed files).
* **`aws s3 rm s3://my-bucket/file.txt`** - Deletes an object from an S3 bucket.
* **`aws s3 rb s3://my-bucket --force`** - Force deletes an S3 bucket and all its objects.
