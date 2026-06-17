# 🎛️ Module 08: Ansible & Configuration Management (1-Year Mastery)

---

## 1. Concept Explanation
Ansible is an open-source, agentless configuration management, application deployment, and task automation tool. It uses declarative YAML scripts called **Playbooks** to automate server packages setup, configuration configurations, and deployment steps.

---

## 2. Architecture
Ansible operates on an **Agentless Architecture**, communicating with target nodes over SSH (for Linux) or WinRM (for Windows). No client software is installed on the target nodes:

```
+--------------------+
|  Control Machine   |
| (Ansible installed)|
+---------+----------+
          |
          v Reads Inventory & Playbook
          |
          +---- over SSH ====> [Target Node 1] (No agent)
          |
          +---- over SSH ====> [Target Node 2] (No agent)
```

---

## 3. Hands-on Practical
### Key Commands
```bash
ansible all -m ping -i hosts      # Ping all target nodes in inventory
ansible-playbook -i hosts site.yml # Execute playbook tasks on hosts
ansible-vault encrypt secret.yml  # Encrypt file containing passwords
ansible-vault decrypt secret.yml  # Decrypt encrypted file
```

### Basic Inventory File (`hosts`)
```ini
[webservers]
web1.company.com ansible_ssh_user=ubuntu
web2.company.com ansible_ssh_user=ubuntu
```

---

## 4. Production Scenario
### Incident: "A deployment failed because some target servers had mismatched package versions."
* **Investigation & Resolution:**
  1. Define server states inside an Ansible playbook (e.g. `package: name=nginx state=present`).
  2. Run the playbook with `--check` (dry-run mode) to audit configuration drifts across nodes.
  3. Execute the playbook: `ansible-playbook -i hosts update.yml` to enforce matching configurations on all targets automatically.

---

## 5. Interview Preparation
### Q1: What does "Agentless" mean, and what are its benefits?
* Agentless means Ansible does not require any background agent software to run on target nodes. It only requires SSH access and Python installed, minimizing memory footprint and reducing security exposure on client nodes.

### Q2: What is an Ansible Playbook and an Ansible Role?
* **Playbook:** A YAML file containing list of tasks to execute on target hosts.
* **Role:** A structured template directory to organize tasks, variables, templates, handlers, and files, keeping playbook configurations modular and reusable.

---

## 6. Resume Preparation
* **Resume Point:** "Automated server configuration management, user setup, and patch installations across 50+ Linux VMs using Ansible Playbooks."
* **Project Idea:** Ansible playbook configuring a secure, production-ready Nginx server with firewall blocks.

---

## 7. Common Mistakes
* **Using shell modules unnecessarily:** Using `shell` or `command` modules instead of built-in idempotent modules (like `apt`, `yum`, `copy`). This breaks idempotency, executing steps redundantly on target servers.
* **Storing plain-text passwords:** Exposing passwords in variables files. Use **Ansible Vault** to encrypt files containing secrets.

---

## 8. DevOps Engineer Perspective
* **Monitoring:** Use Ansible tasks to configure and start Prometheus Node Exporters across target VM environments.
* **Security:** Use SSH Key authorization to login to target hosts, disabling password SSH entries.
* **Scalability & HA:** Run dynamic inventory integrations to query active EC2 IP maps directly from AWS APIs during task runs.

---

## 9. Mini Project: Nginx Autodeploy Playbook
Write an Ansible Playbook configuring Nginx:
`playbook.yml`
```yaml
---
- name: Configure Web Server
  hosts: webservers
  become: yes
  tasks:
    - name: Ensure Nginx is installed
      apt:
        name: nginx
        state: present
        update_cache: yes

    - name: Start Nginx service
      service:
        name: nginx
        state: started
        enabled: yes
```
Run command: `ansible-playbook -i hosts playbook.yml`.

---

## 10. Cheat Sheet
* `idempotency`: Ansible tasks execute change operations *only* if the target server state drifts from the declared configuration.
* `become: yes`: Elevate user permissions to root during task execution.
