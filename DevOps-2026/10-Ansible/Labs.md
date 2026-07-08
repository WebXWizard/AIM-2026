# 🧪 Chapter 10 Labs: Ansible Playbooks & Secret Vaults

Hands-on exercises to write idempotent playbooks, deploy Jinja2 templates, trigger handlers, and encrypt secrets with Ansible Vault.

---

## 🛠️ Lab 1: Deploying dynamic web configurations using Templates

### Goal
Write a playbook that installs Nginx, compiles a dynamic `index.html` containing host metrics (IP, RAM) using Jinja2 templates, and triggers a handler to restart Nginx if configurations change.

---

### Step-by-Step Instructions

#### Step 1: Create local project directory
```bash
mkdir -p /tmp/ansible-templates-lab/templates
cd /tmp/ansible-templates-lab
```

#### Step 2: Create local Inventory file
Create a file named `hosts`:
```ini
[localhost]
127.0.0.1 ansible_connection=local
```

#### Step 3: Create the Jinja2 Template
Create a file named `templates/index.html.j2`:
```html
<!DOCTYPE html>
<html>
<head>
    <title>Managed Host: {{ ansible_hostname }}</title>
</head>
<body>
    <h1>Provisioned by Ansible</h1>
    <p>Target Hostname: {{ ansible_hostname }}</p>
    <p>Operating System: {{ ansible_distribution }} {{ ansible_distribution_version }}</p>
    <p>Total Memory: {{ ansible_memtotal_mb }} MB</p>
</body>
</html>
```

#### Step 4: Write the Playbook
Create a file named `setup-web.yml`:
```yaml
---
- name: Setup Web Server with Custom Index
  hosts: localhost
  become: yes

  tasks:
    - name: Ensure Nginx is Installed
      apt:
        name: nginx
        state: present
        update_cache: yes

    - name: Deploy dynamic homepage from template
      template:
        src: templates/index.html.j2
        dest: /var/www/html/index.html
        owner: www-data
        group: www-data
        mode: '0644'
      notify: Restart Nginx Service

  handlers:
    - name: Restart Nginx Service
      service:
        name: nginx
        state: restarted
```

#### Step 5: Execute the Playbook
```bash
ansible-playbook -i hosts setup-web.yml
```
*Verify output shows tasks completed. Run the command a second time and observe that the status shows `ok` with 0 changes, proving idempotency.*

#### Step 6: Test the output page
```bash
curl http://localhost
# Confirm the response page is populated with system memory and OS distribution details
```

---

## 🛠️ Lab 2: Managing Secrets using Ansible Vault

### Goal
Encrypt sensitive database credentials inside a variables file, reference them securely in a playbook, and run the playbook passing decryption keys.

---

### Step-by-Step Instructions

#### Step 1: Create a variables file with sensitive passwords
Create `vars.yml`:
```yaml
db_user: "db_admin"
db_password: "super_secure_vault_password_123"
```

#### Step 2: Encrypt the variables file
```bash
ansible-vault encrypt vars.yml
# Prompts for vault password: Enter 'secret_vault_pass'
```
Verify the file is encrypted:
```bash
cat vars.yml
# Confirm the console output displays encrypted headers instead of plain text
# $ANSIBLE_VAULT;1.1;AES256
```

#### Step 3: Write a Playbook referencing the encrypted variables
Create `deploy-app.yml`:
```yaml
---
- name: Deploy Database Connection Configuration
  hosts: localhost
  vars_files:
    - vars.yml

  tasks:
    - name: Write secure database connection file
      copy:
        content: "DB_CONNECTION_STRING=mysql://{{ db_user }}:{{ db_password }}@localhost/prod_db"
        dest: /tmp/db_config.conf
        mode: '0600'
```

#### Step 4: Execute the Playbook passing Vault password
```bash
ansible-playbook -i hosts deploy-app.yml --ask-vault-pass
# Enter 'secret_vault_pass' when prompted
```
Verify the output config file:
```bash
sudo cat /tmp/db_config.conf
# Confirm the credentials resolved successfully inside the destination file
```
