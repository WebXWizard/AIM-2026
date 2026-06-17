# 🚀 DevOps Internship Preparation Suite

Welcome to the **DevOps Internship Preparation Suite**! This directory contains notes, interview guides, and runnable project templates designed to prepare you for your upcoming DevOps Intern interviews.

---

## 🗺️ Syllabus & Suite Guide

### 📚 Study Notes
* 🐧 **[01. Linux & Scripting](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_Internship_Preparation/Notes/01_Linux.md)**: Kernel architectures, systemd, process commands, memory checkups, and cron jobs.
* 🐙 **[02. Git & GitHub](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_Internship_Preparation/Notes/02_Git.md)**: Staging index, branching flows, rebasing vs merging, conflict resolutions, and reflogs.
* 🐳 **[03. Docker & Containers](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_Internship_Preparation/Notes/03_Docker.md)**: Guest virtualizations vs shared host runtimes, writing optimized Dockerfiles, network isolation, and volumes.
* 🛠️ **[04. CI/CD & Automation](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_Internship_Preparation/Notes/04_CICD.md)**: Continuous integration triggers, declarative pipelines, webhooks, and registry publishings.
* ☁️ **[05. AWS Cloud](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_Internship_Preparation/Notes/05_AWS.md)**: Elastic compute provisioning, S3 bucket security policy declarations, and IAM roles/credentials.
* 🌐 **[06. Networking & Diagnostics](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_Internship_Preparation/Notes/06_Networking.md)**: Domain resolution routines, TCP/UDP specs, listening sockets checks, and packet timeouts.

### ❓ Question Guides
* 🎓 **[Top 20 Intern Questions](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_Internship_Preparation/Interview_Prep/Top_20_Intern_Questions.md)**: Concept review questions with complete model answers.
* 🚨 **[Top 10 Scenario Troubleshootings](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_Internship_Preparation/Interview_Prep/Top_10_Scenario_Questions.md)**: Real-time outage scenarios and debugging steps.

---

## 🛠️ Resume Projects Checklist
1. **[Project 1: Automated MERN Deployment](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_Internship_Preparation/Projects/Project_1_MERN_Automated/README.md)** (Jenkins, Docker, AWS EC2, Nginx)
2. **[Project 2: Dockerized Node.js Application](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_Internship_Preparation/Projects/Project_2_Dockerized_Nodejs/docker-compose.yml)** (Docker, Docker Compose, Redis Cache)
3. **[Project 3: AWS Infrastructure Automation](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_Internship_Preparation/Projects/Project_3_AWS_Terraform/main.tf)** (Terraform, Security Group, EC2 Instance)
4. **[Project 4: GitHub Actions CI/CD](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_Internship_Preparation/Projects/Project_4_GHA_CICD/.github/workflows/deploy.yml)** (GitHub Actions, Docker Hub integration)
5. **[Project 5: Kubernetes Deployment](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_Internship_Preparation/Projects/Project_5_Kubernetes_Pod/README.md)** (Kubectl, Minikube, NodePort Services)

---

## 📝 Consolidated Cheat Sheet

### Linux & Core Diagnostics
```bash
chmod 755 script.sh         # Set standard execution permissions
chown -R admin:web /var/www  # Shift file owner and group
ps aux | grep node          # Check if Node process is alive
df -h                       # Inspect free partition spaces
du -sh * | sort -h          # Find largest directories in current path
sudo ss -tulpn              # Inspect active ports and listening processes
```

### Git Version Control
```bash
git checkout -b <branch>    # Fork new branch locally
git add . && git commit -m  # Save modified state index
git log --oneline --graph   # View visual linear history tree
git reflog                  # Access recovery log of HEAD pointers
git revert <commit_id>      # Safely reverse shared commit changes
```

### Docker Runtimes
```bash
docker build -t app:v1 .    # Compile image using local Dockerfile
docker run -d -p 80:80 app  # Run detached mapper container
docker logs -f <id>         # Listen to output app log stream
docker exec -it <id> sh     # Shell inside running container namespace
docker system prune -af     # Wipe unused volumes and cached layers
```

---

## 🎯 Capstone Graduation Assignment
**Challenge:** Integrate everything you have learned by deploying a containerized application to AWS EC2 using GitHub Actions CI/CD and verifying connectivity.

1. **Local Setup:** Build a Node API container using the template inside `Projects/Project_2_Dockerized_Nodejs` and make sure it boots locally using `docker-compose up`.
2. **Version Control:** Commit the project to a GitHub repository, ensuring your `.gitignore` filters out dependencies and secrets.
3. **AWS Provisioning:** Use the Terraform files in `Projects/Project_3_AWS_Terraform` to spin up your target EC2 instance with HTTP and SSH allowed.
4. **Pipeline Automation:** Create the GitHub Actions workflow from `Projects/Project_4_GHA_CICD` using GitHub secrets to build and push the container to your Docker Hub registry.
5. **Production Launch:** SSH to the new EC2 instance, install Docker, pull the image from Docker Hub, run the container mapping port 80 to 3000, and query `http://<EC2-PUBLIC-IP>` in your browser to verify success!
