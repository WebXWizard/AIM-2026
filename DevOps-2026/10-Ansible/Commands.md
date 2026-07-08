# 💻 Ansible Commands & Configuration Files

This document details Ansible project structures, explains inventory and playbook configuration files line-by-line, and covers managing automation runs using the Ansible CLI.

---

## 1. Project Directory Structure: Ansible Roles Layout

Ansible organizes complex playbooks into modular, reusable directory structures called **Roles**:

```text
my-ansible-project/
├── ansible.cfg        -> Global config overrides (default paths, SSH parameters)
├── production-hosts   -> Inventory file listing target server IP groups
├── site.yml           -> Master playbook importing group roles
└── roles/             -> Container folder for roles
    └── webserver/     -> The webserver configuration role
        ├── tasks/
        │   └── main.yml  -> The core list of tasks to execute
        ├── templates/
        │   └── nginx.j2  -> Dynamic Jinja2 configuration templates
        ├── handlers/
        │   └── main.yml  -> Tasks triggered by changes (e.g. restart nginx)
        └── vars/
            └── main.yml  -> Variables used specifically in this role
```

---

## 2. Configuration Files Explained Line-by-Line

### A. The Host Inventory Configuration (`production-hosts`)

This file registers managed hosts, grouping them by role and setting target variables.

```ini
[webservers]
web-01 ansible_host=192.168.1.10
web-02 ansible_host=192.168.1.11
# Line Explanation: Defines a group named "webservers" containing two hosts with their target IP addresses.

[databases]
db-01 ansible_host=192.168.1.20

[all:vars]
ansible_user=ubuntu
ansible_ssh_private_key_file=~/.ssh/id_ansible
# Line Explanation: Defines global variables for all hosts: connect using SSH user "ubuntu" and SSH key path.
```

### B. Standard Bootstrap Configuration Playbook (`site.yml`)

This YAML configuration defines a task sequence to provision and start Nginx on the target `webservers` host group.

```yaml
---
- name: Configure Web Production Servers
  hosts: webservers
  # Line Explanation: Specifies the target host group matching the inventory definition.

  become: yes
  # Line Explanation: Instructs Ansible to escalate privileges using sudo to execute administrative tasks.

  vars:
    nginx_port: 80
  # Line Explanation: Declares a local variable "nginx_port" accessible during task runs.

  tasks:
    - name: Ensure Nginx is Installed
      apt:
        name: nginx
        state: present
        update_cache: yes
      # Line Explanation: Uses the apt module to update package caches and install Nginx if not present.

    - name: Deploy Custom Homepage Configuration
      template:
        src: templates/index.html.j2
        dest: /var/www/html/index.html
        owner: www-data
        group: www-data
        mode: '0644'
      # Line Explanation: Uses the template module to process a Jinja2 template and write the file.

    - name: Start and Enable Nginx Service
      service:
        name: nginx
        state: started
        enabled: yes
      notify: Restart Nginx
      # Line Explanation: Uses the service module to start and enable Nginx. The "notify" triggers a handler.

  handlers:
    - name: Restart Nginx
      service:
        name: nginx
        state: restarted
      # Line Explanation: This handler runs only if Nginx configurations are changed by upstream tasks.
```

---

## 3. Command Reference Guide: Ansible CLI

Every command below includes syntax, parameter options, and real production usage notes.

---

### A. Running Tasks & Playbooks

#### 1. `ansible` (Ad-Hoc Commands execution)
* **Syntax**: `ansible <host-pattern> -m <module-name> -a "<arguments>" [options]`
* **Common Options**:
  * `-i <file>`: Specify path to inventory file.
  * `-m <module>`: Module name to execute (e.g. `ping`, `shell`, `setup`).
  * `-b`: Run as superuser (become).
* **Command Example**:
  ```bash
  ansible webservers -i production-hosts -m ping
  ```
* **Output**:
  ```text
  web-01 | SUCCESS => {
      "changed": false,
      "ping": "pong"
  }
  ```
* **Production Use Case**: Running quick checks (like verifying connectivity or checking disk space) across server fleets without writing playbooks.

#### 2. `ansible-playbook` (Execute YAML Playbooks)
* **Syntax**: `ansible-playbook -i <inventory> <playbook.yml> [options]`
* **Common Options**:
  * `-C` / `--check`: Run in dry-run mode (does not apply modifications on target hosts).
  * `--syntax-check`: Validate YAML structure without connecting to hosts.
  * `--limit <group>`: Limit execution to a subset of hosts.
* **Command Example**:
  ```bash
  ansible-playbook -i production-hosts site.yml -C
  ```
* **Production Use Case**: Executing environment configuration runs or deployment playbooks.

---

### B. Secret Management

#### 3. `ansible-vault` (Encrypt Sensitive Variable files)
* **Syntax**: `ansible-vault [create|encrypt|decrypt|edit] <file>`
* **Command Example**:
  ```bash
  ansible-vault encrypt vars/secrets.yml
  ```
* **Production Use Case**: Encrypting database passwords, SSL private keys, or API tokens before committing playbooks to public repositories.
```
