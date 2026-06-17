# 🚀 Project 1: Automated CI/CD Pipeline (Jenkins)

## Overview
This project configures an end-to-end automated Jenkins CI/CD pipeline. The pipeline triggers automatically on git push, checks out the code, runs tests, builds a Docker container, pushes it to Docker Hub, and deploys it onto an AWS EC2 instance.

---

## Pre-requisites
1. **Jenkins Controller VM**: A host running Jenkins Controller.
2. **Jenkins Agent VM / Docker Node**: Dedicated executor machine.
3. **AWS EC2 Instance**: Target host for application deployment.
4. **Docker Hub Account**: Credentials configured in Jenkins.

---

## Configuration Steps

### 1. Add Jenkins Credentials
Go to **Manage Jenkins > Credentials > System > Global credentials**. Add:
* **Docker Hub Credentials:**
  * Kind: `Username with password`
  * ID: `docker-hub-creds`
* **EC2 Deployment Private Key:**
  * Kind: `SSH Username with private key`
  * ID: `ec2-ssh-key`
  * Username: `ubuntu`
  * Private Key: Paste the content of your `.pem` file.

### 2. Configure GitHub Webhook
1. Go to your GitHub repository settings under **Webhooks > Add webhook**.
2. Set Payload URL to: `http://<jenkins_ip>:8080/github-webhook/`.
3. Select content type: `application/json` and choose push events to trigger the webhook.

### 3. Deploy the Pipeline
1. Create a new **Pipeline** job in Jenkins.
2. Set Build Trigger to "GitHub hook trigger for GITScm polling".
3. Under Pipeline definition, select "Pipeline script from SCM" pointing to your repository, running the [Jenkinsfile](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_6_Months_Experience_Preparation/Projects/Project_1_Automated_CICD/Jenkinsfile).
