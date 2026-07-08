# 🧪 Phase 8 Labs: Host Provisioning & Modular Configurations

Hands-on exercises to deploy infrastructure configurations locally using Ansible ad-hoc commands and build modular roles.

---

## 🛠️ Lab 1: Deploying a Web Server via Ansible Roles

### Goal
Create a structured role named `webserver` that installs Nginx, configures virtual hosts, and copies static files.

### Step-by-Step Instructions

1. **Create the Directory Structure**:
   ```bash
   mkdir -p playbooks/roles/webserver/{tasks,handlers,templates,files,vars,defaults}
   cd playbooks
   ```

2. **Define Defaults Variable (`roles/webserver/defaults/main.yml`)**:
   ```yaml
   # Default fallbacks
   web_port: 80
   doc_root: /var/www/html
   ```

3. **Create the Tasks Runner (`roles/webserver/tasks/main.yml`)**:
   ```yaml
   - name: Install Apache web server on Debian family
     apt:
       name: apache2
       state: present
       update_cache: yes
     when: ansible_os_family == "Debian"

   - name: Ensure target document root exists
     file:
       path: "{{ doc_root }}"
       state: directory
       owner: www-data
       group: www-data
       mode: '0755'

   - name: Deploy website home file
     copy:
       src: index.html
       dest: "{{ doc_root }}/index.html"
       owner: www-data
       group: www-data
       mode: '0644'

   - name: Deploy Apache configurations from Jinja2 template
     template:
       src: ports.conf.j2
       dest: /etc/apache2/ports.conf
     notify: Restart Apache Service
   ```

4. **Create the Handlers File (`roles/webserver/handlers/main.yml`)**:
   ```yaml
   - name: Restart Apache Service
     service:
       name: apache2
       state: restarted
   ```

5. **Create the Template & Static File**:
   - Save ports template (`roles/webserver/templates/ports.conf.j2`):
     ```text
     # Ports configuration template
     Listen {{ web_port }}
     ```
   - Save static home index (`roles/webserver/files/index.html`):
     ```html
     <h1>Hello from Ansible Configured Server!</h1>
     ```

6. **Create the Playbook Runner (`deploy.yml`)**:
   Create a playbook referencing the role:
   ```yaml
   - name: Deploy web services
     hosts: local_hosts
     become: yes
     roles:
       - webserver
   ```

7. **Create the Local Inventory (`hosts.ini`)**:
   ```ini
   [local_hosts]
   localhost ansible_connection=local
   ```

8. **Execute the Playbook**:
   ```bash
   ansible-playbook -i hosts.ini deploy.yml
   ```

---

## 🛠️ Lab 2: Ansible Vault Secrets Encryption

### Goal
Encrypt sensitive API key variables inside a playbook repository.

### Step-by-Step Instructions

1. **Create an Encrypted Variable File**:
   ```bash
   ansible-vault create vars_secure.yml
   # Enter password (e.g. secret_pass_123)
   ```
   Add the variables inside the secure editor:
   ```yaml
   db_password: "super_secure_vault_password"
   api_key: "ak-908234-x-secret-key"
   ```
   *Save and exit. If you cat `vars_secure.yml`, you will see raw AES-256 encrypted block text.*

2. **Execute Playbook referencing Encrypted File**:
   Run the playbook prompting for the Vault password:
   ```bash
   ansible-playbook -i hosts.ini deploy.yml --ask-vault-pass
   ```

---

## 📝 Assignments

### Assignment 1: Dynamic Inventory setup
- Write a python script named `inventory.py` that outputs a valid JSON dynamic inventory structure containing a host group `cloud_hosts` with hardcoded IPs. Run `ansible -i inventory.py cloud_hosts -m ping` and document the output.

### Assignment 2: Disk cleanup playbook
- Write a playbook task file that runs disk cleanup on a list of remote hosts:
  - Prunes logs older than 7 days in `/var/log/app/`.
  - Clears `/tmp/` files.
  - Notifies a slack webhook alert if disk usage of the host exceeds 90%.
