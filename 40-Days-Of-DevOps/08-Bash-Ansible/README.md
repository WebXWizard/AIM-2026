# 🤖 Phase 8: Configuration Management with Ansible (Days 29–31)

This phase covers Ansible's agentless architecture, SSH execution models, static/dynamic inventories, playbooks, variables, template generation, and modular roles.

---

## 🏗️ Ansible Agentless Architecture

Ansible uses a **push-based, agentless** architecture. It does not require any background agent software to be installed on target nodes. Instead, it connects via standard SSH and pushes temporary execution units (modules) to compute nodes.

```mermaid
graph TD
    subgraph ControlNode ["Control Node (Linux Server)"]
        CLI["Ansible Engine CLI"]
        Playbook["Playbook (YAML)"]
        Inventory["Inventory File"]
        CLI --> Playbook
        CLI --> Inventory
    end

    subgraph ManagedNodes ["Managed Nodes (Target Servers)"]
        Node1["Node 1 (Web server)"]
        Node2["Node 2 (Db server)"]
    end

    CLI -->|Push Modules via SSH| Node1
    CLI -->|Push Modules via SSH| Node2
    
    style ControlNode fill:#ff7f0e,stroke:#333,stroke-width:2px,color:#fff
    style ManagedNodes fill:#1f77b4,stroke:#333,stroke-width:2px,color:#fff
```

---

## 📂 Modular Roles Directory Structure

Ansible Roles let you automatically load variables, tasks, templates, handlers, and files based on a standardized directory structure.

```text
roles/
└── webserver/
    ├── tasks/
    │   └── main.yml        <─── Core tasks to execute (installing packages, copying configs)
    ├── handlers/
    │   └── main.yml        <─── Triggered tasks (e.g. restart service if config changed)
    ├── templates/
    │   └── nginx.conf.j2   <─── Jinja2 dynamic configuration templates
    ├── files/
    │   └── index.html      <─── Static files to copy to targets
    ├── vars/
    │   └── main.yml        <─── High-priority variables for the role
    └── defaults/
        └── main.yml        <─── Default, low-priority fallback variables
```

---

## ✍️ Ansible Playbooks & Jinja2 Templates

Playbooks define configuration states declaratively in YAML.

### Declarative Task Execution (`playbook.yml`)

```yaml
- name: Configure Web Application Servers
  hosts: webservers
  become: yes # Execute commands as sudo
  vars:
    nginx_port: 80

  tasks:
    - name: Ensure Nginx package is installed
      apt:
        name: nginx
        state: present
        update_cache: yes

    - name: Deploy dynamic configuration from Jinja2 template
      template:
        src: nginx.conf.j2
        dest: /etc/nginx/nginx.conf
      notify: Restart Nginx Service # Trigger handler if file changes

  handlers:
    - name: Restart Nginx Service
      service:
        name: nginx
        state: restarted
```

### Jinja2 Configuration Template (`nginx.conf.j2`)
```nginx
events {
    worker_connections 1024;
}

http {
    server {
        listen {{ nginx_port }};
        server_name localhost;

        location / {
            root /var/www/html;
            index index.html;
        }
    }
}
```

---

## 🛡️ Ansible Best Practices

1. **Keep Playbooks Idempotent**: Designing tasks so running them multiple times results in the same final system state without making redundant changes.
2. **Use Ansible Vault for Secrets**: Encrypt sensitive files (passwords, private SSH keys, database credentials) inside repositories.
3. **Organize Code using Roles**: Avoid writing giant single-file playbooks. Group configurations logically into reusable roles.
4. **Use `become` Sparingly**: Do not run the entire playbook as root unless required. Restrict root access to specific tasks.
5. **Pin Module States**: Explicitly specify states (e.g. `state: present` or `state: latest`) to avoid configuration drift.

---

## 🐞 Troubleshooting Guide

### 1. Host Unreachable / SSH Connection Failures
**Symptom**: `Failed to connect to the host via ssh: Permission denied (publickey)`
```text
Fix Steps:
1. Verify you can SSH directly to the target node using: ssh -i /path/to/key user@target-ip
2. Check your ansible.cfg file. Ensure target private key is configured: private_key_file = /path/to/key.pem
3. Verify target SSH user matches inventory settings (ansible_user=ubuntu).
```

### 2. Playbook Task Hangs
**Symptom**: A task (like package installation) hangs indefinitely.
```text
Reason: Often caused by interactive prompts (e.g. apt asking for confirm/y/n).
Fix: Ensure you use module parameters that bypass interactive prompts (e.g. using update_cache: yes and non-interactive environment variables).
```
