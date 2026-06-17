# 🎛️ Project 4: Configuration Management (Ansible)

## Overview
This project uses Ansible to automate the configuration of a web server host VM. The playbook automates updating package repositories, installing Nginx, deploying a custom web file, and enabling system firewalls.

---

## Configuration Files
* **[playbook.yml](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Projects/Project_4_Ansible_Config/playbook.yml):** Contains configuration management tasks.
* **[hosts](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Projects/Project_4_Ansible_Config/hosts):** Inventory file mapping target host IP address and connection parameters.

---

## Execution Guide

### 1. Configure SSH Access
Verify you can connect to target servers without password prompts using SSH keys:
```bash
ssh -i key.pem ubuntu@<target-ip>
```

### 2. Run Playbook Check (Dry-Run)
Audit target nodes to identify configuration drifts:
```bash
ansible-playbook -i hosts playbook.yml --check
```

### 3. Apply Playbook Tasks
Apply configurations to the target nodes:
```bash
ansible-playbook -i hosts playbook.yml
```
