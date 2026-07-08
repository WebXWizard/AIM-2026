# 💻 Chapter 10 Projects: Modular Roles & OS-Conditionals

This document details a mini project (Deploying a Web Server Role) and an assignment (OS-Conditional Configurations Template).

---

## 🚀 Mini Project: Modular Nginx Web Server Role

### Objective
Create a reusable, modular Ansible Role named `nginx_web` that installs Nginx, deploys a default homepage, manages status checks, and handles service reloads.

### Project Directory Layout
Create the role skeleton structure inside `/tmp/role-project/`:
```bash
mkdir -p /tmp/role-project/roles/nginx_web/{tasks,handlers,vars,templates}
cd /tmp/role-project
```

### Role Files

#### 1. Define Variables (`roles/nginx_web/vars/main.yml`)
```yaml
---
nginx_port: 80
web_owner: "www-data"
site_title: "Modular Production Server"
```

#### 2. Create Tasks (`roles/nginx_web/tasks/main.yml`)
```yaml
---
- name: Install Nginx package
  apt:
    name: nginx
    state: present
    update_cache: yes

- name: Deploy index page from template
  template:
    src: index.html.j2
    dest: /var/www/html/index.html
    owner: "{{ web_owner }}"
    group: "{{ web_owner }}"
    mode: '0644'
  notify: reload nginx

- name: Ensure Nginx is running and enabled
  service:
    name: nginx
    state: started
    enabled: yes
```

#### 3. Define Handlers (`roles/nginx_web/handlers/main.yml`)
```yaml
---
- name: reload nginx
  service:
    name: nginx
    state: reloaded
```

#### 4. Create Template (`roles/nginx_web/templates/index.html.j2`)
```html
<!DOCTYPE html>
<html>
<head>
    <title>{{ site_title }}</title>
</head>
<body>
    <h1>Provisioned via Ansible Roles</h1>
    <p>Target Port: {{ nginx_port }}</p>
    <p>Managing IP: {{ ansible_default_ipv4.address }}</p>
</body>
</html>
```

#### 5. Create Master Playbook (`site.yml`)
Create a file named `site.yml` in the root `/tmp/role-project/`:
```yaml
---
- name: Provision Web Server Stack
  hosts: localhost
  become: yes
  roles:
    - nginx_web
```

#### 6. Create Local Inventory (`hosts`)
```ini
[localhost]
127.0.0.1 ansible_connection=local
```

### Execution Instructions
1. Run the playbook importing the role:
   ```bash
   ansible-playbook -i hosts site.yml
   ```
2. Verify page output:
   ```bash
   curl http://localhost
   ```

---

## 📝 Assignment: OS-Conditional System Configuration Template

### Task Description
Write a playbook task sequence that deploys custom host banners (/etc/issue) conditionally based on the target OS:
1.  Use the `when` condition.
2.  If the target host OS (`ansible_os_family`) is `Debian` (Ubuntu), copy a text banner stating: "Welcome to Ubuntu Production Node".
3.  If the target host OS is `RedHat` (CentOS/RHEL), copy a text banner stating: "Welcome to RHEL Enterprise Node".
4.  Verify the playbook executes cleanly on your system.

### Submission Guidelines
Submit your playbook YAML code blocks, and paste the execution stdout log showing which task skipped and which task executed successfully.
```
