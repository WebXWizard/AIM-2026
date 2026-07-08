# 🐞 AWS Cloud Troubleshooting Runbook

This document describes common AWS errors, explains why they occur, and details step-by-step diagnostic and resolution actions.

---

## 1. SSH Connection Timeout to EC2 Instance

### Why the error occurs
Your SSH client cannot connect to the EC2 instance (port 22). This is typically caused by a Security Group missing an ingress rule for port 22, the instance residing in a private subnet with no public IP, or a missing route to the Internet Gateway.

### How to identify it
The connection command hangs and times out:
```bash
ssh -i key.pem ubuntu@54.210.12.34
# ssh: connect to host 54.210.12.34 port 22: Connection timed out
```

### How to resolve it
1. Check the EC2 instance's Security Group rules. Add an ingress rule:
   * Type: `SSH`
   * Protocol: `TCP`
   * Port Range: `22`
   * Source: Your public IP (e.g. `203.0.113.50/32`) or `0.0.0.0/0` (not recommended).
2. Verify the instance is in a public subnet and has a public IP assigned.
3. Check the public subnet's Route Table. Ensure a route exists:
   * Destination: `0.0.0.0/0` -> Target: `igw-xxxxxxxx` (Internet Gateway).

---

## 2. API Error: "AccessDenied" (S3 or IAM)

### Why the error occurs
Your AWS CLI credentials (or instance profile role) do not have permissions to perform the requested API action (e.g. listing S3 objects).

### How to identify it
Commands return permission errors:
```text
An error occurred (AccessDenied) when calling the ListBuckets operation: Access Denied
```

### How to resolve it
1. Run `aws sts get-caller-identity` to check which user or role you are authenticated as.
2. Go to the IAM Console, locate that user/role, and inspect the attached policies.
3. Attach the missing policy to grant access. For S3 access, attach:
   * Policy ARN: `arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess` (or custom minimal policy).
4. For S3 bucket access, check if there is an **S3 Bucket Policy** explicitly denying access to your identity.

---

## 3. ECR Push Fails ("no basic auth credentials")

### Why the error occurs
Your local Docker CLI is not authenticated to the target AWS ECR registry, or the previously acquired authentication token (which has a default lifespan of 12 hours) has expired.

### How to identify it
Running `docker push` returns authentication errors:
```text
unauthorized: Action forbidden: no basic auth credentials
```

### How to resolve it
You must refresh your ECR login token. Run the authentication command:
```bash
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-east-1.amazonaws.com
```
*Verify output shows: Login Succeeded, then retry the push.*
```
