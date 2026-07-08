# 🧪 Chapter 8 Labs: AWS IAM Roles & S3 Operations

Hands-on exercises to configure IAM Roles, attach them to EC2 instances, and manage S3 objects from the command line.

---

## 🛠️ Lab 1: Configuring IAM Roles for EC2 Instances

### Goal
Eliminate hardcoded security credentials on virtual servers. Configure an IAM Role allowing read-only access to S3, attach it to an EC2 instance, and verify the instance can access S3 objects without access keys.

---

### Step-by-Step Instructions

#### Step 1: Create the IAM Role Trust Policy
To allow EC2 to assume this role, create a local file named `trust-policy.json`:
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "ec2.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

#### Step 2: Create the IAM Role using the AWS CLI
```bash
aws iam create-role \
  --role-name EC2-S3-ReadOnly-Role \
  --assume-role-policy-document file://trust-policy.json
```

#### Step 3: Attach the Managed S3 Read-Only Policy to the Role
```bash
aws iam attach-role-policy \
  --role-name EC2-S3-ReadOnly-Role \
  --policy-arn arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess
```

#### Step 4: Create an Instance Profile (Required to attach roles to EC2)
```bash
aws iam create-instance-profile --instance-profile-name EC2-S3-Profile

aws iam add-role-to-instance-profile \
  --instance-profile-name EC2-S3-Profile \
  --role-name EC2-S3-ReadOnly-Role
```

#### Step 5: Associate the Instance Profile with an EC2 Instance
```bash
# Get your active EC2 Instance ID (e.g. i-0123456789abcdef0)
aws ec2 associate-iam-instance-profile \
  --instance-id i-0123456789abcdef0 \
  --iam-instance-profile Name=EC2-S3-Profile
```

#### Step 6: Log in to the EC2 Instance and test S3 access
1. SSH into your EC2 instance.
2. Verify that `~/.aws/config` and `~/.aws/credentials` do *not* exist (confirming no access keys are configured).
3. Test S3 list commands:
   ```bash
   aws s3 ls
   ```
   *Verify the output lists S3 buckets successfully. The AWS CLI queries the instance metadata service (IMDSv2) at `http://169.254.169.254/` to acquire temporary credentials automatically.*

---

## 🛠️ Lab 2: Managing Storage Objects using the S3 CLI

### Goal
Create a secure S3 bucket, configure encryption, upload assets, and clean up resources using the CLI.

---

### Step-by-Step Instructions

#### Step 1: Create a unique S3 bucket
Replace `devops-handbook-bucket-XXXX` with a globally unique name:
```bash
aws s3api create-bucket \
  --bucket devops-handbook-bucket-129034 \
  --region us-east-1
```

#### Step 2: Enable Default Server-Side Encryption (AES256)
```bash
aws s3api put-bucket-encryption \
  --bucket devops-handbook-bucket-129034 \
  --server-side-encryption-configuration '{
    "Rules": [
      {
        "ApplyServerSideEncryptionByDefault": {
          "SSEAlgorithm": "AES256"
        }
      }
    ]
  }'
```

#### Step 3: Upload files to the S3 bucket
1. Create a dummy file:
   ```bash
   echo "Hello from AWS CLI S3 Lab!" > test_upload.txt
   ```
2. Upload the file:
   ```bash
   aws s3 cp test_upload.txt s3://devops-handbook-bucket-129034/test_upload.txt
   ```

#### Step 4: Verify the file is uploaded
```bash
aws s3 ls s3://devops-handbook-bucket-129034/
```

#### Step 5: Clean up S3 resources
Delete the object and the bucket:
```bash
aws s3 rm s3://devops-handbook-bucket-129034/test_upload.txt

aws s3 rb s3://devops-handbook-bucket-129034
```
*Verify the bucket is successfully deleted.*
```
