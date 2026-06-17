# 🚀 Project 1: CI/CD Pipeline for MERN Application

## Overview
This project configures a Jenkins CI/CD pipeline that automates testing, packaging, and deploying a 3-tier MERN (MongoDB, Express, React, Node.js) application onto an AWS EC2 instance. Traffic is managed via Nginx acting as a reverse proxy on port 80.

---

## Configuration

### 1. Nginx Routing Configuration
Copy the [nginx.conf](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Projects/Project_1_MERN_CICD/nginx.conf) file to the `/etc/nginx/sites-available/` directory on your EC2 target host. Activate the configuration:
```bash
sudo ln -s /etc/nginx/sites-available/mern.conf /etc/nginx/sites-enabled/
sudo systemctl restart nginx
```

### 2. Jenkins pipeline Configuration
1. Open Jenkins and create a **Pipeline** job.
2. Select "Pipeline script from SCM" pointing to your repository, running the [Jenkinsfile](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Projects/Project_1_MERN_CICD/Jenkinsfile).
3. Set up credentials:
   * `docker-hub-creds` (Docker Hub login).
   * `ec2-ssh-key` (SSH Key to connect to EC2).
