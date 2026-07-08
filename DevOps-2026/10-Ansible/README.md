# 🛡️ Chapter 10: Ansible Configuration Management & Automation

Welcome to Chapter 10 of the **DevOps Master Handbook**. This chapter introduces Ansible, detailing its agentless architecture, YAML playbooks, inventory management, modules execution, and automated server configuration.

---

## 1. Introduction

**Ansible** is an open-source, IT automation engine created by Red Hat. It automates configuration management, cloud provisioning, application deployment, and intra-service orchestration. Ansible uses **agentless push architecture**, connecting to target hosts using standard SSH.

---

## 2. Why do we need this?

In high-density server environments:
1. **Agentless Architecture**: No need to install and maintain agent software on target servers, saving RAM and CPU cycles.
2. **Idempotence**: Playbooks can run repeatedly without changing the target system unless a modification is required to reach the desired state.
3. **Configuration-as-Code**: Systems configurations are written in readable YAML playbooks, allowing version control tracking.
4. **Orchestrate Orchestration**: Coordinate multi-tier server setups (e.g. bootstrapping database nodes, then updating configuration parameters on application nodes).

---

## 3. Problem it solves

Before configuration management engines like Ansible:
* **Configuration Drift**: Over time, server setups diverged because administrators applied ad-hoc patches manually. This resulted in "snowflake servers" that were impossible to duplicate.
* **Complex Agent Maintenance**: Legacy orchestration tools (like Puppet or Chef) required agent daemons running on every server. If the agent process crashed or had version mismatches, automation failed.
* **High Learning Curve**: Older tools required writing configurations in complex programming languages (like Ruby).

Ansible solved this by introducing **YAML-defined playbooks** and leveraging standard SSH connections, making server automation simple, secure, and lightweight.

---

## 4. Real-World Analogy

Think of Ansible as a **Film Director and Crew**:
* **The Control Node (Ansible Server)** is the **Director**:
  * Hosts the script (**Playbooks**).
  * Directs who does what and when.
* **The Target Nodes (Managed Servers)** are the **Actors**:
  * They receive instructions from the director.
  * They do not need to memorize script details beforehand; they do exactly what the director tells them at that moment.
* **The SSH Connection** is the **Director's Megaphone**: It sends instructions instantly to the actors.
* **Modules** are **Specific Crew Tasks**:
  * "Wrangler, bring a chair" (`apt: name=nginx`).
  * "Editor, write this line" (`copy: dest=/tmp/log.txt`).
* **Idempotence** is like check-ins: The director says "Sit down." If the actor is already seated, they do not move, preventing wasted energy.

---

## 5. Ansible Architecture Diagrams

### Agentless Control-Managed Topology
Ansible executes centrally on a control node and pushes JSON modules to managed nodes over SSH.

```text
 +-------------------------------------------------------------------------+
 |                          Ansible Control Node                           |
 |  - Holds Playbooks (YAML)                                               |
 |  - Holds Inventory (hosts list)                                         |
 |  - Executes ansible-playbook command                                    |
 +--------------------+--------------------------------+--------------------+
                      │ SSH (Port 22)                  │ SSH (Port 22)
                      ▼                                ▼
 +--------------------+------------+      +------------+--------------------+
 |         Managed Node A          |      |         Managed Node B          |
 |  - No agent daemon installed   |      |  - No agent daemon installed   |
 |  - Parses pushed JSON modules   |      |  - Parses pushed JSON modules   |
 +---------------------------------+      +---------------------------------+
```

### Flow Diagram: Playbook Execution Lifecycle
```mermaid
sequenceDiagram
    autonumber
    Control Node->>Control Node: Parse inventory & playbook.yml
    Control Node->>Control Node: Validate YAML syntax
    Control Node->>Managed Node: Establish SSH Connection
    Control Node->>Managed Node: Run gather_facts (Retrieve OS/RAM/Disk details)
    Managed Node-->>Control Node: Return facts JSON
    Control Node->>Managed Node: Copy task module script (JSON payload to /tmp)
    Control Node->>Managed Node: Execute module script
    Note over Managed Node: Evaluate current state vs desired state
    alt Change Required
        Managed Node->>Managed Node: Apply change (e.g. install package)
        Managed Node-->>Control Node: Exit status: CHANGED
    else State Matches
        Managed Node-->>Control Node: Exit status: SUCCESS (Ok - no change)
    end
    Control Node->>Managed Node: Delete temporary module script
```

---

## 6. Internal Working

1. **Facts Gathering**: At the start of a playbook run, Ansible executes the `setup` module on target nodes. This gathers system information (OS distribution, IP addresses, CPU architecture, RAM capacity) and makes these details available as variables.
2. **Module Compilation**: Ansible translates the YAML task instructions into temporary Python scripts.
3. **Push & Execution**: Ansible transfers the Python scripts to target hosts using SFTP or SCP, executes them, captures their stdout JSON outputs, and deletes the temporary files.
4. **State Evaluation**: The script checks if the system matches the target configuration. If yes, it exits with zero changes. If not, it applies changes to reach the target state.

---

## 7. Core Components & Subsystems

1. **Control Node**: The machine where Ansible is installed and executed from.
2. **Managed Nodes**: The target servers managed by the control node.
3. **Inventory**: A configuration file (INI or YAML) listing managed node IP addresses, categorized into groups.
4. **Modules**: The functional units of work (e.g., `apt`, `yum`, `copy`, `service`, `template`).
5. **Playbooks**: YAML files defining the automation workflows.
6. **Roles**: Structured subdirectories that organize playbooks into reusable components.

---

## 8. Installation & Setup: Ansible Bootstrap

Bootstrap Ansible on your control node server instance:

1. **Install Ansible**:
   ```bash
   sudo apt-get update
   sudo apt-get install -y software-properties-common
   sudo add-apt-repository --yes --update ppa:ansible/ansible
   sudo apt-get install -y ansible
   ```
2. **Verify Installation**:
   ```bash
   ansible --version
   # Confirm output displays Python version and config paths
   ```
3. **Configure SSH Keys**:
   Ansible requires passwordless SSH access to managed nodes. Generate keys on the control node:
   ```bash
   ssh-keygen -t ed25519 -f ~/.ssh/id_ansible -N ""
   ```
4. **Copy Public Key to Managed Nodes**:
   ```bash
   ssh-copy-id -i ~/.ssh/id_ansible.pub ubuntu@<managed-node-ip>
   ```
5. **Verify SSH connection**:
   ```bash
   ssh -i ~/.ssh/id_ansible ubuntu@<managed-node-ip>
   # Confirm login succeeds without password prompts
   ```
