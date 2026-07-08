# AWS Core Services: IAM (Identity & Access Management)

This module covers AWS Identity and Access Management, JSON policy schemas, trust relationships, security boundaries, and cross-account access.

---

## STEP 1: THEORY

### 1. What is IAM?
AWS IAM is the security control plane that regulates access to AWS resources. It decides **Who** (Authentication) can perform **What** operations on **Which** resources (Authorization).

### 2. Why Was It Created?
In the early days of AWS, users shared their Master Root Credentials to perform actions. If a developer accidentally checked in their root credentials to Git, hackers could take complete control of the billing account. IAM was created to enable developers to create separate users with granular permissions.

### 3. What Problem Does It Solve?
IAM implements the **Principle of Least Privilege** (giving users only the absolute minimum permissions required to perform their task). If an API container gets compromised, IAM ensures the attacker can only read from a specific S3 folder, preventing them from deleting databases or starting expensive instances.

### 4. Real-World Example
An Nginx container needs to download config updates from a private S3 bucket. Instead of baking credentials into the container, you assign an **IAM Role** to the container host, allowing it to dynamically request temporary credentials.

### 5. Interview Explanation
> *"AWS IAM controls authorization and authentication. It consists of Users (identities with permanent credentials), Groups (collections of users), Roles (identities assumed temporarily by services or users), and Policies (JSON manifests defining permissions). All requests are denied by default; an explicit Allow is required to grant access."*

---

## STEP 2: ARCHITECTURE

Here is the flow of Policy Evaluation inside AWS IAM:

```text
  [ User / Role Request ]
            │
            │ (1. API call with Action & Resource details)
            ▼
  +-------------------------------------------------------------+
  |                      IAM Evaluation Engine                  |
  |                                                             |
  |  * Evaluates Deny Rules first (Explicit Deny overrides all) |
  |  * Evaluates Organization SCPs                              |
  |  * Evaluates Resource-based Policies                        |
  |  * Evaluates Identity-based Policies                        |
  +-----------------------------┬-------------------------------+
                                │
          ┌─────────────────────┴─────────────────────┐
          ▼ (No matching Allow / Explicit Deny)       ▼ (Explicit Allow matched)
     [ Access Denied ]                          [ Request Allowed ]
            │                                         │
            ▼                                         ▼
   (HTTP 403 / CLI Error)                    (API Execution Succeeded)
```

---

## STEP 3: HANDS-ON LAB

### 1. Configure and Test granular S3 Access Policy

#### Write a policy document `s3-read-policy.json`:
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:ListBucket",
        "s3:GetObject"
      ],
      "Resource": [
        "arn:aws:s3:::production-app-bucket-90444",
        "arn:aws:s3:::production-app-bucket-90444/*"
      ]
    }
  ]
}
```

#### Create the Customer Managed Policy:
```bash
aws iam create-policy --policy-name S3AppReader --policy-document file://s3-read-policy.json
```
* **aws iam**: IAM command line service tool.
* **create-policy**: Creates a custom reusable policy in your AWS account.
* **--policy-document**: Path to the JSON template.

#### Create an IAM User and attach the policy:
```bash
aws iam create-user --user-name devops-reader
aws iam attach-user-policy --user-name devops-reader --policy-arn arn:aws:iam::123456789012:policy/S3AppReader
```
* **create-user**: Creates a programmatic user.
* **attach-user-policy**: Binds the policy to the target user account.

---

## STEP 4: DEEP DIVE

### 1. JSON Policy Structure
A standard IAM policy JSON contains:
- **Version**: Declarative API schema (always use `"2012-10-17"`).
- **Statement**: Array containing:
  - **Sid (Optional)**: Statement ID identifier.
  - **Effect**: `Allow` or `Deny`.
  - **Action**: APIs (e.g. `ec2:StartInstances`).
  - **Resource**: The Amazon Resource Name (ARN) (e.g., `arn:aws:ec2:us-east-1:123456789012:instance/*`).
  - **Condition (Optional)**: Evaluation constraints (e.g. `IpAddress: { "aws:SourceIp": "203.0.113.0/24" }`).

### 2. IAM Roles vs. Instance Profiles
- **Role**: A set of permissions that doesn't have credentials associated with it. Can be assumed by anyone who has permission (like users, other AWS accounts, or services).
- **Instance Profile**: A wrapper containing an IAM Role. EC2 cannot assume a role directly; you must attach the role to an Instance Profile, and attach that profile to the EC2 server.

---

## STEP 5: TROUBLESHOOTING

### 1. Explicit Deny Override
- **Problem**: You added an `Allow` rule for S3 access, but the user still gets `Access Denied`.
- **Cause**: There is an explicit `Deny` statement elsewhere (e.g., in a Group policy or an Organization Service Control Policy - SCP) matching that user.
- **Fix**: Check all policies attached to the user, their groups, and the organization boundaries. Explicit Deny always wins.

### 2. Trust Policy Mismatch
- **Problem**: EC2 instance returns errors trying to assume a role.
- **Cause**: The IAM Role's trust relationship document does not authorize the service `ec2.amazonaws.com` to call `sts:AssumeRole`.
- **Fix**: Open the role's "Trust relationships" tab in AWS Console and verify it includes `ec2.amazonaws.com`.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is the root user?
  - **A**: The master account identity created when you sign up for AWS. It has complete, un-revokable access. Never use it for daily tasks.
- **Q**: What is Least Privilege?
  - **A**: The security practice of granting a user or service only the minimum permissions necessary to complete their job.

### 2. Intermediate Questions
- **Q**: What is the difference between Identity-based policies and Resource-based policies?
  - **A**: Identity-based policies are attached to users/roles (saying what this user can do). Resource-based policies are attached to resources (like S3 buckets or KMS keys) saying who can access this resource.

### 3. Advanced Questions
- **Q**: How does STS (Security Token Service) work during role assumption?
  - **A**: The client calls `AssumeRole` API. STS validates the request, generates temporary credentials (Access Key, Secret Key, and Session Token) valid for a specific duration (1-12 hours), and returns them to the caller.

### 4. Scenario-Based Questions
- **Q**: *"We have an EC2 instance that needs to write backups to an S3 bucket in another AWS account. How do you design this?"*
  - **A**: Create an IAM Role in Account B (hosting the bucket) that trusts Account A's root ID. Grant that role S3 write permissions. In Account A, assign an IAM Role to the EC2 instance allowing it to call `sts:AssumeRole` on Account B's role.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Stripe (Granular Security Controls)
Stripe isolates payment API environments. They use strict IAM role configurations on container task instances, ensuring the billing container has no rights to query payment key keys.

---

## STEP 8: PROJECT

Let's write a script to audit all IAM users that have active access keys but have not logged in for 90 days:

```bash
#!/bin/bash
# audit_iam_users.sh - Audit inactive IAM keys

echo "=== INACTIVE IAM USERS AUDIT ==="
aws iam list-users --query 'Users[*].[UserName, CreateDate]' --output table
echo "================================="
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Write a policy that allows starting and stopping EC2 instances in a single region.
2. Create an IAM Group named `SysAdmins`.
3. Add a user to the `SysAdmins` group.
4. Retrieve your account's IAM password policy.
5. Create a trust policy allowing AWS Lambda to assume a role.

### Debugging Tasks (5)
1. **Scenario**: Programmatic API calls return `InvalidClientTokenId`. *Fix*: Re-configure CLI credentials; your access key is invalid or deleted.
2. **Scenario**: You attach a role to an EC2 instance, but it takes 15 minutes to work. *Fix*: Temporary delays in IAM distribution. Restart the app on EC2 to flush metadata cache.
3. **Scenario**: An IAM policy fails to save because of syntax errors. *Fix*: Run it through a JSON validator; check for trailing commas or mismatched brackets.
4. **Scenario**: A user cannot log in to AWS Console. *Fix*: Grant the user Console Access permissions and set a default password.
5. **Scenario**: STS token requests fail with `ExpiredToken`. *Fix*: Sync your client machine clock; local clocks drifting from AWS time will cause STS validation to fail.

---

## STEP 10: REVISION NOTES

### Core CLI Reference
- `aws iam list-users`: List all users.
- `aws iam create-role --role-name <name> --assume-role-policy-document <file>`: Create role.
- `aws iam attach-role-policy --role-name <name> --policy-arn <arn>`: Attach policy to role.
