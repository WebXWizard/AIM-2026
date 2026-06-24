# AWS Core Services: CloudWatch (Monitoring, Logs & Alarms)

This module covers Amazon CloudWatch, focusing on custom metrics collection, unified CloudWatch agent installation, CloudWatch Log Insights querying, alarm configurations, and CloudTrail security audits.

---

## STEP 1: THEORY

### 1. What is CloudWatch?
Amazon CloudWatch is a monitoring and management service built for developers, system operators, site reliability engineers (SRE), and IT managers. It provides data and actionable insights to monitor applications, respond to system-wide performance changes, and optimize resource utilization.

### 2. Why Was It Created?
Before CloudWatch, operators had to install third-party monitoring agents (like Nagios) and self-host logging systems to track virtual machines. If the logging server ran out of disk space, monitoring broke. AWS created CloudWatch as a built-in, serverless monitoring service that aggregates metrics from all AWS resources natively.

### 3. What Problem Does It Solve?
CloudWatch solves the visibility gap in cloud infrastructure. Instead of guessing why an application is slow, CloudWatch collects performance logs and system-level metrics (CPU, disk I/O, network) to locate bottlenecks and auto-remediate issues via alarms and auto-scaling triggers.

### 4. Real-World Example
An SRE sets a CloudWatch alarm on the CPU utilization metric of an ASG. If average CPU utilization exceeds **80%** for 5 consecutive minutes, CloudWatch triggers an alarm that invokes Amazon SNS (Simple Notification Service) to send an email alert to the DevOps team, while simultaneously instructing the Auto Scaling group to spin up 2 additional EC2 instances.

### 5. Interview Explanation
> *"Amazon CloudWatch is AWS's native monitoring, logging, and observability platform. It is split into: CloudWatch Metrics (numerical data like CPU), CloudWatch Logs (textual application output), and CloudWatch Alarms (rules triggering actions when thresholds are crossed). Standard host metrics like CPU and Disk I/O are collected natively, but OS-level metrics like Memory (RAM) utilization require installing the CloudWatch Unified Agent inside the guest OS."*

---

## STEP 2: ARCHITECTURE

Here is the log ingestion, metric aggregation, and alerting pipeline:

```text
  AWS WORKLOADS (EC2, ECS, RDS)
  +-------------------------------------+
  |  [ EC2 Instance ]                   |
  |  * App Logs (/var/log/syslog)       | ──(Log Stream)──┐
  |  * Unified CloudWatch Agent         |                 ▼
  +-------------------------------------+        +--------------------+
  |  [ RDS Database ]                   |        | CloudWatch Logs    |
  |  * Database Metrics (CPU, DB Load)  | ──┐    | (Log Groups)       |
  +-------------------------------------+   │    +---------┬----------+
                                            ▼              │
                                   +-----------------+     ▼ (Insights Query)
                                   |   CloudWatch    | <── [ SRE Dashboard ]
                                   |   Metric Store  |
                                   +--------┬--------+
                                            │
                                            ▼ (Threshold crossed)
                                   +-----------------+
                                   |   Alarm (SNS)   | ──> [ PagerDuty / Email ]
                                   +-----------------+
```

---

## STEP 3: HANDS-ON LAB

### 1. Configure CloudWatch Agent on EC2 for Custom Memory Collection

By default, AWS EC2 does not collect Guest OS memory (RAM) usage because it violates the security boundary between the hypervisor and the guest OS. We must configure the CloudWatch agent to push this data.

#### 1. Create an IAM Role for CloudWatch Agent:
Create a trust policy file `agent-trust-policy.json`:
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "Service": "ec2.amazonaws.com" },
      "Action": "sts:AssumeRole"
    }
  ]
}
```
Create the role and attach the AWS managed policy:
```bash
aws iam create-role --role-name EC2CloudWatchAgentRole --assume-role-policy-document file://agent-trust-policy.json
aws iam attach-role-policy --role-name EC2CloudWatchAgentRole --policy-arn arn:aws:iam::aws:policy/CloudWatchAgentServerPolicy
```

#### 2. Install the CloudWatch Agent on EC2:
Run these commands inside your EC2 server (Ubuntu):
```bash
# Download the Debian package
wget https://s3.amazonaws.com/amazoncloudwatch-agent/ubuntu/amd64/latest/amazon-cloudwatch-agent.deb

# Install the package
sudo dpkg -i -E ./amazon-cloudwatch-agent.deb
```

#### 3. Define the CloudWatch Configuration JSON File:
Create a configuration file at `/opt/aws/amazon-cloudwatch-agent/bin/config.json`:
```json
{
  "agent": {
    "metrics_collection_interval": 60,
    "run_as_user": "cwagent"
  },
  "metrics": {
    "metrics_collected": {
      "mem": {
        "measurement": [
          "mem_used_percent"
        ]
      }
    }
  },
  "logs": {
    "logs_collected": {
      "files": {
        "collect_list": [
          {
            "file_path": "/var/log/syslog",
            "log_group_name": "EC2-Syslog-Group",
            "log_stream_name": "{instance_id}"
          }
        ]
      }
    }
  }
}
```

#### 4. Apply Configuration and Start the Agent:
```bash
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
  -a fetch-config \
  -m ec2 \
  -c file:/opt/aws/amazon-cloudwatch-agent/bin/config.json \
  -s
```
* **fetch-config**: Reads the local json config and translates it to agent formats.
* **-s**: Starts the agent daemon immediately.

---

## STEP 4: DEEP DIVE

### 1. CloudWatch Log Insights Queries
Instead of searching through millions of lines of logs in the console text box, you can use Log Insights Query Language (SQL-like syntax) to parse fields.

Example: Finding the top 10 IP addresses making requests that result in HTTP 500 errors from Nginx logs:
```text
fields @timestamp, @message
| filter response = 500
| stats count(*) by clientip
| sort count(*) desc
| limit 10
```

### 2. High Resolution Metrics
- **Standard Resolution**: AWS gathers resource metrics every 1 minute or 5 minutes (depending on configurations).
- **High Resolution**: Allows you to push custom metrics down to **1-second intervals**. This is critical for high-frequency trading apps or games where latency drops must be caught instantly.

---

## STEP 5: TROUBLESHOOTING

### 1. CloudWatch Agent Running but No Metrics in Console
- **Problem**: Agent log `/opt/aws/amazon-cloudwatch-agent/logs/amazon-cloudwatch-agent.log` displays `AccessDenied` or the metrics dashboard shows no custom metrics.
- **Cause**:
  1. The IAM instance profile is missing or does not have `CloudWatchAgentServerPolicy` attached.
  2. The EC2 instance cannot reach the regional CloudWatch API endpoint because there is no internet route (or no VPC endpoint configured for CloudWatch logs/monitoring).
- **Fix**: Attach the IAM Role `EC2CloudWatchAgentRole` to the EC2 instance via the console or AWS CLI. Verify network routing using `curl -Iv https://monitoring.us-east-1.amazonaws.com`.

### 2. CloudWatch Alarms Stuck in `INSUFFICIENT_DATA`
- **Problem**: Alarm stays in grey status stating there is insufficient data.
- **Cause**: The application is not publishing metrics frequently enough, or the timeframe evaluation period in the alarm configuration is set too short.
- **Fix**: Modify the alarm properties to handle missing data. You can set the behavior to treat missing data as `ignore` (maintain status), `missing`, `breaching`, or `notBreaching` (healthy).

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What metrics are available by default on an EC2 instance without installing an agent?
  - **A**: CPU Utilization, Disk Read/Write (Ops/Bytes), Network In/Out (Bytes/Packets), Status Check Failures. (Memory usage is not included).
- **Q**: What is a Metric Dimension in CloudWatch?
  - **A**: A name/value pair that uniquely identifies a metric (e.g. `InstanceId=i-12345` or `Region=us-east-1`). You can use up to 30 dimensions per metric.

### 2. Intermediate Questions
- **Q**: What is the difference between CloudWatch and CloudTrail?
  - **A**: CloudWatch monitors resource performance, logs, and metrics. CloudTrail records API activity and user operations across your AWS account (e.g. who created an IAM user or deleted an S3 bucket).
- **Q**: How long does CloudWatch keep metric history?
  - **A**: 1-minute metrics are kept for 15 days; 5-minute metrics are kept for 63 days; 1-hour metrics are kept for 455 days (15 months).

### 3. Advanced Questions
- **Q**: Explain how you would implement alerting for errors happening inside log files in real-time.
  - **A**: Define a **CloudWatch Metric Filter** on the target Log Group. Use a filter pattern like `"ERROR"` or `"Exception"`. This converts occurrences of the string pattern into a numerical metric. Next, create a CloudWatch Alarm on that custom metric, setting a threshold (e.g. >5 occurrences in 1 minute) to trigger an SNS alert.
- **Q**: How does Anomaly Detection work in CloudWatch Alarms?
  - **A**: It uses machine learning models to analyze the historical behavior of a metric, creating a baseline band. Alarms are triggered when the metric deviates outside this dynamic band, rather than relying on a static, hard-coded number.

### 4. Scenario-Based Questions
- **Q**: *"We have an EC2 instance that runs out of memory once a week, causing the API to freeze. How do you set up an automated solution to self-heal this?"*
  - **A**: 1. Install the CloudWatch agent on the EC2 instance to push the `mem_used_percent` metric. 2. Create a CloudWatch Alarm that triggers when `mem_used_percent` exceeds 95% for 3 consecutive evaluation cycles. 3. Configure the alarm action to trigger an EC2 reboot action, or trigger an AWS Lambda function to gracefully restart the container services.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Slack (Real-Time Alert Routing)
Slack logs application errors to central log groups. They configure metric filters to capture spikes in database connection timeouts. The filters trigger CloudWatch alarms that execute HTTP webhooks, routing real-time alerts back into Slack channels for engineers to debug immediately.

---

## STEP 8: PROJECT

Let's write a script to register a custom metric filter for capturing error logs and configure an SNS alarm via the AWS CLI:

```bash
#!/bin/bash
# setup_monitoring.sh - Create metric filter and alarm for error logs

LOG_GROUP="EC2-Syslog-Group"
METRIC_NAME="SystemErrors"
NAMESPACE="CustomSystem"
ALARM_NAME="HighSystemErrorsAlarm"
SNS_TOPIC_ARN="arn:aws:sns:us-east-1:123456789012:DevOpsAlerts"

echo "Creating Metric Filter for 'ERROR' strings in $LOG_GROUP..."
aws logs put-metric-filter \
  --log-group-name "$LOG_GROUP" \
  --filter-name "ErrorLogsFilter" \
  --filter-pattern "ERROR" \
  --metric-transformations \
      metricName="$METRIC_NAME",metricNamespace="$NAMESPACE",metricValue="1"

echo "Creating Alarm for when errors exceed 5 in a 5-minute window..."
aws cloudwatch put-metric-alarm \
  --alarm-name "$ALARM_NAME" \
  --alarm-description "Triggers when system logs contain >5 errors" \
  --metric-name "$METRIC_NAME" \
  --namespace "$NAMESPACE" \
  --statistic "Sum" \
  --period 300 \
  --threshold 5 \
  --comparison-operator "GreaterThanThreshold" \
  --evaluation-periods 1 \
  --alarm-actions "$SNS_TOPIC_ARN"

echo "Monitoring configuration completed successfully."
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Create a CloudWatch Log Group using AWS CLI.
2. Put a custom metric value into CloudWatch using the CLI command `put-metric-data`.
3. Create a static metric alarm for EC2 CPU utilization (>80%).
4. Write a CloudWatch Log Insights query to extract JSON fields.
5. Create a basic dashboard listing EC2 and custom memory metrics.

### Debugging Tasks (5)
1. **Scenario**: The CloudWatch agent fails to start: `config.json syntax error`. *Fix*: Validate json formatting using a validator like `jq` or an online parser before deployment.
2. **Scenario**: CloudTrail events are not populating. *Fix*: Ensure CloudTrail is enabled and configured to record read/write management events.
3. **Scenario**: You run the agent but get `Failed to update credentials`. *Fix*: Ensure the IAM Role is attached to the EC2 instance profile, not just created in IAM.
4. **Scenario**: CloudWatch alarm remains in `ALARM` state after system load has returned to normal. *Fix*: Verify that your period assessment matches cooldown speeds; you may need to increase the evaluation window.
5. **Scenario**: Log stream name shows duplicate values. *Fix*: In the agent config, use unique host qualifiers (e.g. `{hostname}` or `{instance_id}`) inside the `log_stream_name` setting.

---

## STEP 10: REVISION NOTES

### CloudWatch CLI commands
- `aws logs create-log-group`: Create log container.
- `aws logs tail <group-name>`: Stream logs live in terminal.
- `aws cloudwatch put-metric-data`: Publish custom performance metrics.
- `aws cloudwatch set-alarm-state`: Force override alarm state to test target execution.
