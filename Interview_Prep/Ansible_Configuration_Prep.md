# DevOps Interview Prep: Ansible (Configuration Management)

This module covers agentless architecture, inventories configuration, playbook execution syntax, task idempotency, variables injection, and reusable Roles.

---

## 🐧 LEVEL 1: BEGINNER QUESTIONS (0-6 MONTHS)

### Q1: What is Ansible, and why is it called "Agentless"?
- **Answer**: Ansible is an open-source automation engine used for configuration management, application deployment, and task automation.
- **Agentless**: It is agentless because you do not need to install daemon software on target client nodes. Instead, Ansible runs on a control machine and connects to client nodes over standard SSH (Linux) or WinRM (Windows) protocols to execute scripts.

### Q2: What is an Ansible Inventory?
- **Answer**: An inventory is a configuration file (written in INI or YAML format) listing the host IPs or domain names of the target servers you want to configure, organized into logical groups (e.g. `[webservers]`, `[dbservers]`).

### Q3: What is the difference between an Ansible Task and a Playbook?
- **Answer**:
  - **Task**: An individual action that executes a single module (e.g. `apt` module to install package, `copy` module to push file).
  - **Playbook**: A YAML configuration file containing one or more "plays" mapping target hosts to list of tasks to execute.

---

## 🚀 LEVEL 2: JUNIOR QUESTIONS (6-12 MONTHS)

### Q4: Explain the concept of Idempotency in Ansible.
- **Answer**: Idempotency is the property that running a playbook multiple times has the exact same result as running it once. It means Ansible checks the state of the target system first; if the requested change is already present (e.g. a service is started, a folder exists), Ansible does not run the execution task, reporting `ok` instead of `changed`.

### Q5: How do Ansible Roles structure configuration code?
- **Answer**: Roles provide a standardized directory structure to organize Ansible code automatically. A Role separates tasks (`tasks/main.yml`), default variables (`defaults/main.yml`), static files (`files/`), templates (`templates/`), and handlers (`handlers/main.yml`), making playbooks clean and modular.

### Q6: What is a Handler in Ansible, and when does it trigger?
- **Answer**: A Handler is a special task that is only executed if notified by a previous task via the `notify` directive, and only runs once at the very end of the play. It is commonly used to restart services (like Nginx) only if their configuration file was actually modified.

---

## 🛠️ LEVEL 3: SCENARIO-BASED QUESTIONS

### Scenario 1: A task inside a playbook must copy a configuration template file, but inject the client server's hostname dynamically. How do you implement this?
- **Answer**:
  - Use the **`template`** module instead of `copy` module. The template module parses files using the Jinja2 templating engine.
  - In your template file (`nginx.conf.j2`), reference the dynamic variable:
    ```text
    server_name {{ ansible_hostname }};
    ```
  - In your playbook tasks, reference the template:
    ```yaml
    - name: Copy configured Nginx template
      ansible.builtin.template:
        src: nginx.conf.j2
        dest: /etc/nginx/nginx.conf
      notify: Restart Nginx
    ```

### Scenario 2: You want to run a playbook but need to exclude sensitive database passwords from clear-text code. How do you secure them?
- **Answer**:
  - Use **Ansible Vault** to encrypt the sensitive variables file.
  - Encrypt the file: `ansible-vault encrypt credentials.yml` (prompts for password).
  - Reference the encrypted variables inside the playbook:
    ```yaml
    vars_files:
      - credentials.yml
    ```
  - Run the playbook passing the vault password check:
    ```bash
    ansible-playbook -i inventory.ini site.yml --ask-vault-pass
    ```
