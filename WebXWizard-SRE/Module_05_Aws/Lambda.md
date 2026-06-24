# AWS Core Services: Lambda (Serverless Compute)

This module covers AWS Lambda serverless execution, event-driven architectures, performance tuning (cold starts), timeout limits, and VPC integrations.

---

## STEP 1: THEORY

### 1. What is AWS Lambda?
AWS Lambda is a serverless, event-driven compute service. It allows you to run code (functions) for virtually any type of application or backend service without provisioning or managing servers.

### 2. Why Was It Created?
Before serverless compute, running even a simple script on a schedule required provisioning an EC2 virtual machine that ran 24/7, costing money even when idle. Setting up auto-scaling for sudden traffic spikes required complex configurations. Lambda was launched in 2014 to run code on-demand.

### 3. What Problem Does It Solve?
Lambda solves operational overhead. You write the function code in Python, Node.js, or Go, and AWS handles everything else—including server provisioning, OS patching, scaling, and logging. You are billed only for the exact milliseconds your code runs.

### 4. Real-World Example
A user uploads a high-resolution video. An S3 bucket trigger immediately fires an event to launch a Lambda function, which compresses the video and saves it to a processed folder before immediately shutting down.

### 5. Interview Explanation
> *"AWS Lambda is a serverless FaaS (Function as a Service) offering. It runs code in isolated microVMs (Firecracker) on an event-driven basis. AWS dynamically scales execution concurrency to match traffic. If there is no traffic, the function shuts down, resulting in zero cost."*

---

## STEP 2: ARCHITECTURE

Here is the flow of Event Triggering and Lambda Execution:

```text
  [ Event Source ]
  (e.g., S3 Upload, API Gateway)
         │
         │ (1. Emits JSON event payload)
         ▼
  +-------------------------------------------------------------+
  |                        AWS Lambda Service                   |
  |                                                             |
  |  * Receives Event API call                                  |
  |  * Allocates microVM container (Cold / Warm start)          |
  |  * Injects environment configurations                       |
  +-----------------------------┬-------------------------------+
                                │
                                │ (2. Runs handler code)
                                ▼
  +-------------------------------------------------------------+
  |                       Lambda Function                       |
  |                    (Python / Node Script)                   |
  |                                                             |
  |  * Executes tasks                                           |
  |  * Automatically streams console output ──────────────────> | [ CloudWatch Logs ]
  +-------------------------------------------------------------+
```

---

## STEP 3: HANDS-ON LAB

### 1. Create and Deploy a Python Lambda Function

#### Write the Function Code:
Create a file named `lambda_function.py`:
```python
import json

def lambda_handler(event, context):
    print("Received event: " + json.dumps(event))
    message = "Hello, DevOps Master!"
    return {
        'statusCode': 200,
        'body': json.dumps({'message': message})
    }
```
* **lambda_handler**: The entry point method AWS calls when the function executes.
- **event**: Contains the raw trigger event data (e.g. details of the uploaded S3 file).
- **context**: Provides runtime metadata (remaining execution time, log group name).

#### Compress the file into a zip package:
```bash
zip my-function.zip lambda_function.py
```

#### Create the Lambda Function:
Assuming you have an IAM execution role named `lambda-basic-role` (refer to Module 5, IAM.md for details):
```bash
aws lambda create-function \
  --function-name devops-hello-world \
  --runtime python3.9 \
  --role arn:aws:iam::123456789012:role/lambda-basic-role \
  --handler lambda_function.lambda_handler \
  --zip-file fileb://my-function.zip
```
* **create-function**: Provisions the serverless code resource.
* **--handler lambda_function.lambda_handler**: Tells AWS to execute the `lambda_handler` method inside the `lambda_function.py` file.
* **--zip-file fileb://**: Uploads the binary zip package containing the code.

#### Test the function:
```bash
aws lambda invoke --function-name devops-hello-world output.json
cat output.json
```
* **invoke**: Runs the code dynamically.
* *Expected Output*: Prints status code `200` in the console and saves return values in `output.json`.

---

## STEP 4: DEEP DIVE

### 1. Cold Starts vs. Warm Starts
- **Cold Start**: Occurs when a function is invoked after a long period of inactivity, or when traffic increases and new instances are required. AWS must allocate a physical host, spin up a new microVM, and initialize the runtime, causing 1-3 seconds of startup latency.
- **Warm Start**: Occurs when a function is invoked repeatedly. AWS reuses the already active microVM container from the previous execution, resulting in execution times of milliseconds.
- **Optimization**: To minimize cold starts, keep zip packages small, write light initialization code outside the handler method, or enable **Provisioned Concurrency** (pre-warms instances, but costs extra).

### 2. Limits and VPC Integration
- **Execution Timeout**: Maximum run time is **15 minutes** (900 seconds). If your task takes longer, Lambda will kill the process. Use ECS/Fargate for longer tasks.
- **Memory Allocation**: You allocate memory from **128MB to 10GB**. AWS scales CPU allocation proportionally based on the memory limit you choose.
- **VPC integration**: By default, Lambda runs in a secure network isolated from your VPC. To allow Lambda to access resources inside your private subnet (like an RDS database), you must configure VPC integration, which assigns a private ENI (Elastic Network Interface) to the function.

---

## STEP 5: TROUBLESHOOTING

### 1. Task timed out
- **Error**: `Task timed out after 3.00 seconds` in CloudWatch logs.
- **Cause**: The code took longer to execute than the configured timeout limit (default is 3 seconds).
- **Fix**: Increase the function timeout settings using the AWS CLI or Console (up to 15 minutes), or check if database queries are hanging.

### 2. Module Import Error
- **Error**: `Runtime.ImportModuleError: Unable to import module 'lambda_function'`
- **Cause**: The name of the file or the entry point method declared in the handler setting does not match the actual code file (e.g. your file is named `app.py` but the handler is set to `lambda_function.lambda_handler`).
- **Fix**: Update the handler configuration settings or rename your script file.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What language runtimes does AWS Lambda support?
  - **A**: Python, Node.js, Go, Java, C# (.NET), Ruby, and custom runtimes (using Docker images).
- **Q**: How are you billed for AWS Lambda?
  - **A**: Based on the total number of requests and the execution duration (measured in milliseconds, multiplied by the allocated memory size).

### 2. Intermediate Questions
- **Q**: What happens to global variables initialized outside the handler method during Warm Starts?
  - **A**: They are preserved. The container runtime environment is reused, so database connection objects initialized outside the handler remain active, reducing connection overhead.

### 3. Advanced Questions
- **Q**: How would you resolve a concurrency throttle error (`RateExceeded`) during traffic spikes?
  - **A**: By default, AWS sets a soft regional concurrency limit of 1000 executions. To protect critical functions from being starved of concurrency by other functions, configure **Reserved Concurrency** for the function. If total load exceeds the quota, request a service quota increase.

### 4. Scenario-Based Questions
- **Q**: *"We have a Lambda function integrated into a VPC to write logs to RDS. When it tries to call an external API, the connection times out. What is the cause?"*
  - **A**: When integrated with a VPC, Lambda inherits the routing tables of that VPC. Because it resides in a private subnet, it cannot route traffic directly to the public internet. To resolve this, ensure the subnet's route table routes traffic to a **NAT Gateway** in a public subnet, or configure an internet gateway connection.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Netflix (Automated File Processing)
Netflix uses Lambda functions to automate media processing. The moment a raw show episode finishes uploading to S3, a chain of Lambda functions triggers to transcode audio files and extract thumbnails in parallel.

---

## STEP 8: PROJECT

Let's write a python script to list all active Lambda functions and their allocated memory sizes:

```bash
#!/bin/bash
# list_lambdas.sh - Describe active serverless functions

echo "=== ACTIVE SERVERLESS FUNCTIONS ==="
aws lambda list-functions --query 'Functions[*].[FunctionName, Runtime, MemorySize, Timeout]' --output table
echo "==================================="
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Write a Python lambda function that parses JSON inputs and returns the sum of two integers.
2. Deploy the function using the AWS CLI.
3. Configure the function timeout to 30 seconds.
4. Retrieve the CloudWatch logs of your lambda function.
5. Create a trigger that invokes a lambda function when an object is created in S3.

### Debugging Tasks (5)
1. **Scenario**: You get `AccessDeniedException` when creating a function. *Fix*: Ensure your IAM identity has permissions for `lambda:CreateFunction` and `iam:PassRole`.
2. **Scenario**: The function runs out of memory and crashes. *Fix*: Increase the memory limits using the `--memory-size` configuration flag (e.g. set to 512MB).
3. **Scenario**: DB connections leak and exhaust database capacity. *Fix*: Initialize the database client outside the handler method so the connection is reused across warm starts.
4. **Scenario**: A zip package upload fails because the file size is too big. *Fix*: Exclude local virtual environments and test packages from the zip file using a `.dockerignore`-like packaging script, or upload via S3.
5. **Scenario**: Lambda function returns null. *Fix*: Verify that your handler method explicitly returns a JSON-serializable dictionary.

---

## STEP 10: REVISION NOTES

### Core CLI Reference
- `aws lambda list-functions`: List all functions.
- `aws lambda update-function-code --function-name <name> --zip-file fileb://<file.zip>`: Deploy code updates.
- `aws lambda update-function-configuration --function-name <name> --timeout <sec>`: Modify runtime settings.
