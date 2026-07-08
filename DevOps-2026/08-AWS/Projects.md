# ☁️ Chapter 8 Projects: ECR Registries & CloudWatch Alarms

This document details a mini project (Pushing Images to AWS ECR) and an assignment (CloudWatch CPU Alarm automation).

---

## 🚀 Mini Project: Publishing Container Images to AWS ECR

### Objective
Deploy a private Elastic Container Registry (ECR) repository, authenticate your local Docker CLI daemon using AWS credentials, and push a Node.js web application container image to the registry.

### Project Steps

#### Step 1: Create the AWS ECR Repository
Run this command from your terminal:
```bash
aws ecr create-repository \
  --repository-name prod-node-app \
  --region us-east-1
```
*Note the returned `repositoryUri` in the JSON response (e.g. `123456789012.dkr.ecr.us-east-1.amazonaws.com/prod-node-app`).*

#### Step 2: Authenticate local Docker Daemon to ECR
Retrieve the login token from ECR and pipe it directly to `docker login`:
```bash
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-east-1.amazonaws.com
```
*Verify output shows: Login Succeeded.*

#### Step 3: Build the application image locally
Create a dummy `Dockerfile`:
```dockerfile
FROM nginx:alpine
RUN echo "ECR Build v1.0" > /usr/share/nginx/html/index.html
```
Build the image:
```bash
docker build -t prod-node-app:latest .
```

#### Step 4: Tag the image for ECR
```bash
docker tag prod-node-app:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/prod-node-app:v1.0
```

#### Step 5: Push the image to AWS ECR
```bash
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/prod-node-app:v1.0
```

#### Step 6: Verify image layers inside ECR
```bash
aws ecr describe-images \
  --repository-name prod-node-app \
  --region us-east-1
```

---

## 📝 Assignment: Automated CloudWatch CPU Alarm

### Task Description
Write a shell script `create_cpu_alarm.sh` that configures a CloudWatch alarm to monitor an EC2 instance:
1.  Target a specific EC2 Instance ID.
2.  Trigger the alarm if the metric `CPUUtilization` exceeds **80%** for **2 consecutive periods** of **5 minutes (300 seconds)**.
3.  Configure the alarm state to send a notification to an SNS Topic ARN (`arn:aws:sns:us-east-1:123456789012:Operator-Alerts`).
4.  Verify the alarm is created using the CLI.

### Submission Guidelines
Submit your CLI script code, explain each parameter (like `--evaluation-periods` and `--comparison-operator`), and show the terminal success output when executing the creation command.
```
