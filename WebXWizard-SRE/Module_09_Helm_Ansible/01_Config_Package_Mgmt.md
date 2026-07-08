# Module 9: Helm & Ansible - 01: Config & Package Management

This module covers Helm packaging for Kubernetes applications, Helm charts, templating engines, values overrides, Ansible configuration management, inventories, playbooks, and reusable roles.

---

## STEP 1: THEORY

### 1. What are Helm and Ansible?
- **Helm**: The package manager for Kubernetes (acts like `apt` or `npm` but for Kubernetes manifests). It packages multiple YAML manifests into a single logical unit called a **Chart**.
- **Ansible**: An open-source, agentless configuration management and automation tool that allows you to provision, configure, and manage thousands of servers over SSH.

### 2. Why Were They Created?
- Before Helm, running an application in Kubernetes required copy-pasting and manually maintaining dozens of YAML files for different environments (dev, staging, prod), making configuration management extremely messy.
- Before Ansible, configuration management meant writing bash scripts, copying them to each server via SSH, and running them manually, which lacked consistency, error handling, and idempotence.

### 3. What Problem Do They Solve?
- Helm resolves deployment complexity by parameterizing YAML files with templates and letting you install or upgrade applications with a single CLI command (`helm install`).
- Ansible is **agentless** (no software is installed on target nodes; it only needs SSH). It is **idempotent**, meaning you can run the same playbook 100 times, and it will only make changes if the server is not in the desired state.

### 4. Real-World Example
An SRE needs to install a security patch on 500 Ubuntu virtual machines. Instead of logging in to each machine, they write an Ansible playbook and run it once from their laptop.

### 5. Interview Explanation
> *"Helm is the package manager for Kubernetes, using templates to dynamicize manifests, override values, and manage releases. Ansible is an agentless configuration tool executing python modules over SSH. It enforces idempotency by verifying state before executing commands."*

---

## STEP 2: ARCHITECTURE

Here is the flow of Helm chart compilation and Ansible SSH server management:

```text
  HELM CLUSTER ARCHITECTURE:
  [ Helm CLI ] ──(helm install)──> [ Kubernetes APIServer ]
        │ (Parses Chart templates + values.yaml)
        ▼
  [ Deploys: Pods, Services, Ingress as a Release unit ]

  ANSIBLE AGENTLESS ARCHITECTURE:
  [ Ansible Control Node ]
        │ (Reads: Playbook.yml + Inventory hosts file)
        ├─────── (SSH Port 22 connection) ───────> [ Target Node 1 ]
        ├─────── (SSH Port 22 connection) ───────> [ Target Node 2 ]
        └─────── (SSH Port 22 connection) ───────> [ Target Node 3 ]
```

---

## STEP 3: HANDS-ON LAB

### 1. Configure Ansible and Deploy Nginx on Remote Servers

#### Install Ansible:
```bash
sudo apt update && sudo apt install ansible -y
```

#### Define your Inventory `/etc/ansible/hosts`:
```ini
[webservers]
192.168.1.50 ansible_user=ubuntu ansible_ssh_private_key_file=~/.ssh/id_rsa
192.168.1.51 ansible_user=ubuntu ansible_ssh_private_key_file=~/.ssh/id_rsa
```
* **[webservers]**: Groups hosts together so we can target them as a single pool.
* **ansible_ssh_private_key_file**: Specifies SSH key path for connection.

#### Write an Ansible Playbook `deploy-nginx.yml`:
```yaml
---
- name: Install and Start Nginx Web Server
  hosts: webservers
  become: true # Run commands as root (sudo)

  tasks:
    - name: Ensure Apt Cache is Updated
      apt:
        update_cache: yes

    - name: Ensure Nginx Package is Installed
      apt:
        name: nginx
        state: present

    - name: Ensure Custom Index Web Page exists
      template:
        src: index.html.j2
        dest: /var/www/html/index.html
        mode: '0644'

    - name: Ensure Nginx Service is Started and Enabled
      service:
        name: nginx
        state: started
        enabled: yes
```

#### Create the template file `index.html.j2`:
```html
<h1>Hello from {{ ansible_hostname }}</h1>
<p>Managed and Deployed via Ansible!</p>
```

#### Run the Playbook:
```bash
ansible-playbook -i hosts deploy-nginx.yml
```
* **ansible-playbook**: Ansible CLI playbook executor.
* **-i**: Path to inventory file.
* *Expected Output*: Prints task updates with `ok` (no change) or `changed` (configuration modified).

---

## STEP 4: DEEP DIVE

### 1. Idempotency in Ansible
Every Ansible module is designed to be idempotent. For example, if you run the `apt` module to install `nginx`, Ansible checks if Nginx is already installed. If it is, it outputs `ok` and skips execution. If it is missing, it installs Nginx and outputs `changed`.

### 2. Helm Chart Structure
A Helm chart is a folder structured as follows:
- `Chart.yaml`: Contains metadata (version, description, application version).
- `values.yaml`: Contains default configuration variables (e.g. replicaCount, image tag).
- `templates/`: Contains Kubernetes YAML files with placeholder tags (e.g. `{{ .Values.replicaCount }}`).

---

## STEP 5: TROUBLESHOOTING

### 1. Ansible SSH Host Key Verification Failure
- **Error**: `fatal: [192.168.1.50]: FAILED! => {"changed": false, "msg": "Using a SSH password instead of a key is not supported..."}`
- **Cause**: The host key is not present in your local known hosts file.
- **Fix**: Connect manually via SSH once to add the key, or disable verification in `/etc/ansible/ansible.cfg` by setting `host_key_checking = False`.

### 2. Helm Chart Template Rendering Failure
- **Error**: `Error: YAML parse error on nginx-chart/templates/deployment.yaml: error converting YAML to JSON`
- **Cause**: Indentation error inside your templates, or a variable in `values.yaml` is missing.
- **Fix**: Debug template output without deploying using:
  ```bash
  helm template nginx-chart/
  ```
  This prints compiled YAML manifests to stdout for easy syntax verification.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What does it mean that Ansible is agentless?
  - **A**: It means you don't need to install any background daemon or software client on the target servers. Ansible executes tasks directly over standard SSH.
- **Q**: What command rolls back a Helm release to its previous version?
  - **A**: `helm rollback <release_name> <revision_number>`.

### 2. Intermediate Questions
- **Q**: What is an Ansible Playbook vs. an Ansible Role?
  - **A**: A playbook is a single script containing a list of tasks for target hosts. A role is a structured, modular subdirectory layout (tasks, templates, vars) that makes tasks highly reusable across different playbooks.
- **Q**: How do you override default values in a Helm chart during deployment?
  - **A**: Pass a custom values file: `helm install myapp ./chart -f prod-values.yaml`, or override individual values directly: `--set replicaCount=3`.

### 3. Advanced Questions
- **Q**: How does Ansible dynamic inventory work? When is it used?
  - **A**: It is a script that queries a cloud provider API (like AWS EC2) and dynamically compiles the inventory hosts list based on active instance tags, rather than using static IP files. This is essential for autoscaling cloud fleets.
- **Q**: Explain the difference between `chart version` and `app version` in Helm.
  - **A**: Chart version is the version of the Helm chart packages itself (changes if you modify templates). App version is the version of the actual application container image being deployed (changes when you release new code).

### 4. Scenario-Based Questions
- **Q**: *"We run a playbook, but we need to prevent a specific task (like pulling databases) from executing if a pre-check command fails. How do you implement this in Ansible?"*
  - **A**: Use the `register` keyword to capture the output of the pre-check task, and then append a `when` conditional statement to the following task:
    ```yaml
    - shell: /usr/local/bin/check_db.sh
      register: db_status
    - name: Sync Databases
      mysql_db: ...
      when: db_status.rc == 0
    ```

---

## STEP 7: REAL COMPANY USE CASES

### 1. Uber (Fleet Configuration Management)
Uber manages thousands of physical and virtual host servers. They deploy Ansible configurations daily to ensure baseline OS parameters, packages, and security access keys remain identical across all data centers, preventing drift.

---

## STEP 8: PROJECT

Let's write an Ansible Playbook that installs Docker on target servers:

```yaml
---
- name: Automate Docker Installation
  hosts: all
  become: true

  tasks:
    - name: Install System prerequisites
      apt:
        name:
          - apt-transport-https
          - ca-certificates
          - curl
          - gnupg
          - lsb-release
        state: present
        update_cache: yes

    - name: Download Docker GPG Key
      apt_key:
        url: https://download.docker.com/linux/ubuntu/gpg
        state: present

    - name: Add Docker Repository
      apt_repository:
        repo: deb [arch=amd64] https://download.docker.com/linux/ubuntu {{ ansible_distribution_release }} stable
        state: present

    - name: Install Docker Engine packages
      apt:
        name:
          - docker-ce
          - docker-ce-cli
          - containerd.io
        state: present
        update_cache: yes
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Write a Jinja2 template mapping an Ansible list variable to an HTML list.
2. Run an ad-hoc Ansible command to ping all servers in your inventory.
3. Package a Helm chart into a `.tgz` file.
4. Expose a configuration value inside a Helm template using `{{ .Values.my_val }}`.
5. Encrypt an Ansible sensitive variable using `ansible-vault`.

### Debugging Tasks (5)
1. **Scenario**: You get `yaml: line 4: did not find expected key` in a playbook. *Fix*: Correct the spacing indentation; Ansible YAML requires strict 2-space nesting.
2. **Scenario**: Helm install fails with `cannot re-use name currently in use`. *Fix*: The release name already exists. Choose a new name or run `helm upgrade --install`.
3. **Scenario**: Ansible task fails to run a command: `command not found`. *Fix*: Declare the absolute path to the binary command.
4. **Scenario**: Helm template outputs empty fields. *Fix*: Verify that your variables are correctly declared in `values.yaml`.
5. **Scenario**: An Ansible playbook fails on task permissions. *Fix*: Ensure `become: true` is set at the playbook or task level to run as root.

---

## STEP 10: REVISION NOTES

### Core Helm Commands
- `helm create <name>`: Create new chart folder.
- `helm lint <path>`: Check chart for manifest syntax issues.
- `helm template <path>`: Render templates locally for verification.
- `helm install <release> <path>`: Deploy chart to cluster.
- `helm list`: List active cluster releases.
- `helm uninstall <release>`: Delete release from cluster.

### Core Ansible Commands
- `ansible <group> -m ping -i <hosts>`: Ad-hoc ping check.
- `ansible-playbook -i <hosts> <playbook.yml>`: Run playbook.
- `ansible-vault encrypt <file>`: Encrypt credential file.
