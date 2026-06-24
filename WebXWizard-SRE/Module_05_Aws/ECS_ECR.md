# AWS Core Services: ECS & ECR (Elastic Container Service & Registry)

This module covers Amazon Elastic Container Service (ECS) and Elastic Container Registry (ECR), detailing task definitions, container scheduling, service configuration, Fargate deployment, and container repository management.

---

## STEP 1: THEORY

### 1. What is ECS & ECR?
- **Amazon ECR (Elastic Container Registry)**: A managed Docker container registry that makes it easy for developers to store, manage, and deploy Docker container images securely.
- **Amazon ECS (Elastic Container Service)**: A highly scalable, high-performance container orchestration service that allows you to run and scale containerized applications on AWS.

### 2. Why Was It Created?
Before ECS, running Docker containers in production meant spinning up EC2 instances, manually installing Docker daemon, and using custom bash scripts or tools like docker-compose to keep services running. If a host died, there was no automated process to relaunch containers on a healthy host. ECR was created to replace self-hosted private registries (like Docker Registry or Nexus) which required manual backup and disk space maintenance.

### 3. What Problem Does It Solve?
ECS removes the complexity of managing a container orchestration control plane (like Kubernetes Master Nodes). It manages container scheduling, scaling, and recovery automatically. ECR eliminates registry infrastructure maintenance and integrates natively with IAM to authenticate image downloads.

### 4. Real-World Example
A microservices application has a `frontend` container and a `backend` container. The Docker images are built in CI/CD and pushed to Amazon ECR. Amazon ECS pulls these images from ECR and runs them across a fleet of serverless hosts (AWS Fargate) behind an Application Load Balancer.

### 5. Interview Explanation
> *"Amazon ECS is AWS's native container orchestrator. It manages containers using Clusters, Task Definitions (similar to Docker Compose manifests), Tasks (running instances of container designs), and Services (which maintain the desired count of tasks). Amazon ECR acts as our private Docker registry. ECS supports two launch types: EC2 (where we manage the virtual machines) and Fargate (where AWS runs containers serverlessly, removing VM management completely)."*

---

## STEP 2: ARCHITECTURE

Here is the architectural workflow of ECS pulling images from ECR and deploying them to Fargate inside a VPC:

```text
  DEVELOPER / CI PIPELINE
  [ docker build ] ──> [ ECR Private Repository ] (Image Storage)
                               │
                               ▼ (Pull Image via IAM Auth)
  AWS VPC (10.0.0.0/16) ───────┼─────────────────────────────────────────+
  |                            ▼                                         |
  |  [ Application Load Balancer ]                                       |
  |             │                                                        |
  |             ├──────────────────────────┐                             |
  |             ▼                          ▼                             |
  |    +───────────────────────+  +───────────────────────+              |
  |    | Availability Zone A   |  | Availability Zone B   |              |
  |    |                       |  |                       |              |
  |    |  [ ECS Service ]      |  |  [ ECS Service ]      |              |
  |    |  (Task Fargate Run)   |  |  (Task Fargate Run)   |              |
  |    |   * Container A       |  |   * Container B       |              |
  |    |   * Port 80 (App)     |  |   * Port 80 (App)     |              |
  |    +-----------------------+  +-----------------------+              |
  +----------------------------------------------------------------------+
```

---

## STEP 3: HANDS-ON LAB

### 1. Build, Push to ECR, and Deploy to ECS Fargate

#### 1. Create an ECR Private Repository:
```bash
aws ecr create-repository \
  --repository-name my-devops-app \
  --region us-east-1
```
Record the `repositoryUri` output (e.g. `123456789012.dkr.ecr.us-east-1.amazonaws.com/my-devops-app`).

#### 2. Authenticate Docker Local CLI to ECR:
```bash
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-east-1.amazonaws.com
```
* **get-login-password**: Generates a temporary authorization token valid for 12 hours.

#### 3. Build, Tag, and Push a Local Docker Image:
```bash
docker build -t my-devops-app .
docker tag my-devops-app:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/my-devops-app:v1
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/my-devops-app:v1
```

#### 4. Create an ECS Cluster:
```bash
aws ecs create-cluster --cluster-name my-fargate-cluster
```

#### 5. Register an ECS Task Definition (`task-def.json`):
Save this file locally as `task-def.json`:
```json
{
  "family": "my-web-task",
  "networkMode": "awsvpc",
  "containerDefinitions": [
    {
      "name": "web-container",
      "image": "123456789012.dkr.ecr.us-east-1.amazonaws.com/my-devops-app:v1",
      "essential": true,
      "portMappings": [
        {
          "containerPort": 80,
          "hostPort": 80
        }
      ]
    }
  ],
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "256",
  "memory": "512",
  "executionRoleArn": "arn:aws:iam::123456789012:role/ecsTaskExecutionRole"
}
```

Register the task definition:
```bash
aws ecs register-task-definition --cli-input-json file://task-def.json
```

#### 6. Run a Standalone Task on Fargate:
```bash
aws ecs run-task \
  --cluster my-fargate-cluster \
  --task-definition my-web-task:1 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-09823adba1287e],securityGroups=[sg-03829adba1287e],assignPublicIp=ENABLED}"
```

---

## STEP 4: DEEP DIVE

### 1. ECS Launch Types: EC2 vs. Fargate
- **ECS EC2**:
  - **Management**: You manage the underlying EC2 instances. You run the ECS Agent daemon on them, control OS patching, and host scaling.
  - **Cost**: Pay for the EC2 instances, regardless of container utilization.
  - **Best for**: Large, steady-state workloads where container density optimizes host utilization.
- **ECS Fargate**:
  - **Management**: Serverless. AWS provisions, manages, and scales the VMs. You define CPU and memory at the task level.
  - **Cost**: Pay per-second for CPU and memory resources requested by your running tasks.
  - **Best for**: Microservices, variable traffic workloads, or teams that want zero VM operational overhead.

### 2. Task Execution Role vs. Task Role
- **Task Execution Role**: Used by the ECS Agent container itself. It grants permissions to pull the image from ECR, decrypt secrets from Secrets Manager, and push container logs to CloudWatch.
- **Task Role**: Used by your application code *inside* the container. For example, if your code queries an S3 bucket or DynamoDB table, you specify those permissions in the Task Role.

---

## STEP 5: TROUBLESHOOTING

### 1. Task Fails to Pull Image: `CannotPullContainerError`
- **Problem**: ECS Fargate task gets stuck in `PENDING` state and then fails with `image pull timeout` or `access denied`.
- **Cause**:
  1. The Fargate task is running in a private subnet with no path to the internet (NAT Gateway missing) and no VPC Endpoints configured for ECR.
  2. The Task Execution Role is missing the `ecr:GetDownloadUrlForLayer` or `ecr:BatchGetImage` permissions.
- **Fix**: Check the subnet routing. If in a private subnet, verify a route to NAT Gateway exists or deploy ECR interface VPC endpoints (`com.amazonaws.us-east-1.ecr.api` and `.dkr`). Ensure the Task Execution Role has the `AmazonECSTaskExecutionRolePolicy` attached.

### 2. Task Exited / Flapping: `Essential container in task exited`
- **Problem**: Container starts, immediately stops with status code `1` or `137`, and restarts in a loop.
- **Cause**:
  1. Status code `1` or `/app/entrypoint.sh not found`: Application runtime crash (database credentials missing, syntax error).
  2. Status code `137`: Out of Memory (OOM) killer. The task exceeded its allocated memory limits.
- **Fix**: Check CloudWatch Logs for the container. For code failures, inspect standard error output. For OOM (137), increase the memory allocation in the Task Definition.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is a Task Definition in ECS?
  - **A**: A text file in JSON format that describes one or more containers (up to 10) that form your application. It specifies images, CPU/memory, ports, and storage volumes.
- **Q**: What does the parameter `"essential": true` mean in a container definition?
  - **A**: If an essential container fails or stops, the entire task is terminated. If a non-essential container stops, the other containers in the task continue running.

### 2. Intermediate Questions
- **Q**: What is the difference between a Task and a Service in ECS?
  - **A**: A Task is a single running instance of a Task Definition. A Service monitors, runs, and maintains a specified number of simultaneous tasks (e.g. keeps 3 replicas running), optionally registering them with a load balancer.
- **Q**: How does ECS networking mode `awsvpc` differ from `bridge` mode?
  - **A**: In `bridge` mode, containers share the host VM's IP address using Docker port mapping. In `awsvpc` mode, every running task gets its own Elastic Network Interface (ENI) and dedicated private IP address inside your subnet.

### 3. Advanced Questions
- **Q**: How do you inject credentials securely into a Fargate container at runtime?
  - **A**: Store the values in Systems Manager (SSM) Parameter Store or Secrets Manager. In the ECS Task Definition, reference the secret's ARN using the `secrets` attribute. The ECS agent retrieves the secrets during initialization and injects them as environment variables.
- **Q**: How does blue/green deployment work on Amazon ECS?
  - **A**: AWS ECS integrates with AWS CodeDeploy. A new task set is created (green). CodeDeploy directs traffic from the load balancer to the green tasks. If health checks pass, the old tasks (blue) are terminated.

### 4. Scenario-Based Questions
- **Q**: *"We are migrating our API from EC2 to Fargate. The container needs to connect to an RDS database in a private subnet. The security group of RDS currently allows traffic from the EC2 security group. How do you configure access for Fargate?"*
  - **A**: Since Fargate tasks in `awsvpc` mode get their own ENIs, create a security group for the ECS task (e.g. `sg-ecs-api`). Update the RDS security group inbound rules to allow port 5432/3306 with the source set to `sg-ecs-api`.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Duolingo (Migrating to ECS Fargate)
Duolingo migrated their infrastructure to ECS Fargate to avoid VM server maintenance. Using Fargate allowed them to run hundreds of microservices, scaling up instantly as users complete morning language practices, reducing overall platform administration overhead.

---

## STEP 8: PROJECT

Let's write a script to register a task definition and deploy it to an active ECS service:

```bash
#!/bin/bash
# deploy_ecs.sh - Updates a task definition and triggers a service deployment

CLUSTER_NAME="prod-cluster"
SERVICE_NAME="frontend-service"
IMAGE_URI="123456789012.dkr.ecr.us-east-1.amazonaws.com/my-devops-app:v2"

echo "Registering new Task Definition..."
NEW_TASK_DEF=$(aws ecs register-task-definition \
  --family "frontend-task" \
  --network-mode "awsvpc" \
  --requires-compatibilities "FARGATE" \
  --cpu "256" \
  --memory "512" \
  --execution-role-arn "arn:aws:iam::123456789012:role/ecsTaskExecutionRole" \
  --container-definitions "[{\"name\":\"web\",\"image\":\"$IMAGE_URI\",\"essential\":true,\"portMappings\":[{\"containerPort\":80,\"hostPort\":80}]}]")

# Extract the new task definition revision number
REVISION=$(echo "$NEW_TASK_DEF" | grep -oP '"revision": \K[0-9]+')
echo "New revision registered: frontend-task:$REVISION"

echo "Updating ECS service with new revision..."
aws ecs update-service \
  --cluster "$CLUSTER_NAME" \
  --service "$SERVICE_NAME" \
  --task-definition "frontend-task:$REVISION" \
  --force-new-deployment

echo "Service deployment initiated successfully."
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Build a local node application image and push it to ECR.
2. Register an ECS task definition using CLI.
3. Launch a task using Fargate and verify its health.
4. Scale an active ECS service from 1 target to 3 targets.
5. Setup ECR lifecycle policies to delete images older than 14 days.

### Debugging Tasks (5)
1. **Scenario**: ECS Task fails with `ResourceInitializationError: unable to pull secrets`. *Fix*: Ensure the Task Execution Role has permissions to call `secretsmanager:GetSecretValue` on the KMS/Secrets key.
2. **Scenario**: Service shows tasks constantly entering `RUNNING` and then `STOPPED` immediately. *Fix*: Look at the container exit logs in CloudWatch Logs to find the code crash reason.
3. **Scenario**: You run a task on Fargate but cannot access it on the public IP on port 80. *Fix*: Check that `assignPublicIp` was set to `ENABLED` and your security group allows inbound port 80 from `0.0.0.0/0`.
4. **Scenario**: Code fails to start because config files from S3 are missing. *Fix*: Ensure the **Task Role** (not the execution role) has S3 read access.
5. **Scenario**: Container fails to push to ECR: `no basic auth credentials`. *Fix*: Run the `aws ecr get-login-password` docker login command before attempting to push.

---

## STEP 10: REVISION NOTES

### ECS / ECR CLI commands
- `aws ecr get-login-password`: Authenticate docker daemon.
- `aws ecs register-task-definition`: Register container properties.
- `aws ecs run-task`: Boot a standalone container task.
- `aws ecs update-service --force-new-deployment`: Trigger rolling replacement deployment.
