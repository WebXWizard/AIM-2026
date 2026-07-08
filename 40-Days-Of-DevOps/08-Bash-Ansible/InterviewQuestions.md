# ❓ Phase 8 Interview Questions: Ansible (50+ Questions)

This compilation contains 50+ Ansible interview questions and answers, covering agentless designs, playbook tasks, variables, and scaling.

---

## 📂 Section 1: Ansible Core Concepts & Architecture (1–25)

#### 1. What is Ansible and what is its primary use case?
Ansible is an open-source, IT automation tool that automates configuration management, cloud provisioning, application deployment, and intra-service orchestration.

#### 2. Explain what "agentless" architecture means in Ansible.
It means Ansible does not require any agent software or client daemons to be installed on the managed target nodes. It communicates and executes tasks using standard, secure channels (SSH for Linux/Unix, WinRM for Windows).

#### 3. What is the difference between a push-based and a pull-based configuration management tool?
* **Push-based** (Ansible): The control node initiates connections, pushes configuration scripts to managed targets, and runs them. No agents are needed on target nodes.
* **Pull-based** (Chef, Puppet): Target nodes run a background agent daemon that regularly polls a central server to pull configuration state updates and apply them locally.

#### 4. What is a Playbook in Ansible?
A YAML document containing one or more "plays." A play maps a group of hosts to a series of sequential tasks that define the desired configuration state of the systems.

#### 5. What are Tasks in Ansible?
The basic units of action within a play. Each task executes a specific Ansible module (e.g. `apt`, `copy`, `service`) with defined parameters.

#### 6. What is an Inventory file?
A configuration file (INI or YAML format) listing the IP addresses or hostnames of target nodes that Ansible can connect to and configure. It can also group hosts and define variables.

#### 7. What is the difference between a Static and a Dynamic Inventory?
* **Static Inventory**: A hardcoded text file listing host addresses.
* **Dynamic Inventory**: A script (Python, Bash, etc.) that queries cloud providers (AWS, Azure) or database APIs dynamically to generate a real-time host list, adapting to auto-scaling events.

#### 8. What is a Module in Ansible?
Reusable, standalone scripts executed by Ansible on remote hosts to perform actions (e.g. package management, file transfer, service control). Ansible ships with thousands of modules.

#### 9. What is the difference between the `command`, `shell`, and `raw` modules?
* `command`: Runs a command on remote hosts. It is secure and fast but does not support shell features like pipes (`|`), redirects (`>`), or environment variables.
* `shell`: Runs commands through a target shell terminal (like `/bin/sh`), supporting pipes, redirects, and environment variables.
* `raw`: Bypasses the python requirement on the target node, running commands directly over SSH. Useful for bootstrap tasks.

#### 10. Explain what "Idempotency" means.
An operation is idempotent if running it multiple times yields the same final system state without making redundant changes or causing errors (e.g., if a package is already installed, Nginx will not re-download it).

#### 11. What is Ansible Ad-Hoc command?
A command line task used to run a single, quick action on target hosts without writing a full playbook (e.g., pinging nodes or fetching disk usage).

#### 12. What are Handlers and how do they work?
Special tasks that only run when triggered (notified) by another task that has made a configuration change. Handlers are executed at the end of the play to perform actions like reloading services.

#### 13. What is a Jinja2 template and how is it used in Ansible?
A Python templating engine. Ansible uses Jinja2 (`.j2` extension) to generate configuration files dynamically on target nodes by inserting playbook variables into template placeholders.

#### 14. What are Ansible Facts?
System variables collected by Ansible automatically when connecting to remote hosts (e.g., OS version, IP addresses, memory size, disk partition details) before executing tasks.

#### 15. How do you disable Fact Gathering to speed up playbook execution?
Add `gather_facts: no` under the play definition in your playbook:
```yaml
- hosts: webservers
  gather_facts: no
```

#### 16. What is Ansible Vault?
A security feature that allows you to encrypt files (such as variable files containing sensitive keys or passwords) using AES-256 encryption, allowing you to store secrets securely in version control.

#### 17. How do you run a playbook that uses variables from an encrypted Vault file?
```bash
ansible-playbook site.yml --ask-vault-pass
```

#### 18. What is an Ansible Role?
A modular, organized directory structure that groups related playbooks, tasks, variables, handlers, files, templates, and defaults into a reusable package.

#### 19. Explain the difference between `vars` and `defaults` directories in an Ansible role.
* `vars/main.yml`: High-priority variables. They are meant for critical role values and are hard to override.
* `defaults/main.yml`: Low-priority variables. They act as default fallback values that can be easily overridden in playbooks.

#### 20. What is Ansible Galaxy?
A public repository and command-line tool for sharing and downloading community-developed Ansible roles and collections.

#### 21. How do you run tasks conditionally in a playbook?
Use the `when` statement followed by a boolean condition (e.g., `when: ansible_os_family == "RedHat"`).

#### 22. What does the `become` directive do?
Instructs Ansible to elevate privileges (typically using `sudo`) to run tasks as another user (usually root).

#### 23. What is the default port Ansible uses to connect to Linux nodes?
Port **22** (SSH).

#### 24. What configuration file dictates Ansible's default behaviors?
`ansible.cfg`.

#### 25. What is the difference between `copy` and `template` modules?
* `copy` transfers a file exactly as it is to the target.
* `template` parses the file first using Jinja2 to evaluate variables before writing the file to the target.

---

## 🛠️ Section 2: Advanced Tasks & Playbook Logic (26–50+)

#### 26. How do you handle task failures in Ansible?
Use `ignore_errors: yes` to continue playbook execution even if a task fails.

#### 27. What is a "Block" in Ansible playbooks?
A logical grouping of tasks. It supports error handling using `rescue` (runs if block tasks fail) and `always` (always runs at the end, equivalent to try-catch-finally).

#### 28. How do you register the output of a command to use in subsequent tasks?
Use the `register` keyword followed by a variable name:
```yaml
- name: Check directory
  command: ls /tmp
  register: temp_dir
- name: Print output
  debug:
    msg: "{{ temp_dir.stdout }}"
```

#### 29. What is the difference between `import_tasks` and `include_tasks`?
* `import_tasks` is static. Ansible parses the tasks during playbook load time.
* `include_tasks` is dynamic. Ansible parses the tasks dynamically at runtime as they are reached.

#### 30. How do you loop over a list of items in Ansible?
Use the `loop` keyword:
```yaml
- name: Install packages
  apt:
    name: "{{ item }}"
    state: present
  loop:
    - curl
    - git
    - unzip
```

#### 31. What is an Ansible Collection?
A distribution format for packaging Ansible content (playbooks, roles, modules, and plugins) introduced in Ansible 2.9 to structure community plugins better.

#### 32. How do you limit playbook execution to a specific host or group?
Use the `--limit` flag in the command line:
```bash
ansible-playbook site.yml --limit web1.example.com
```

#### 33. What is configuration drift and how does Ansible fix it?
When target servers develop unique, manual configurations over time. Ansible fixes this because running it periodically resets servers back to the declarative state defined in your playbooks.

#### 34. Explain Ansible connection local mode.
A setting (`ansible_connection=local`) that tells Ansible to execute tasks locally on the host running the commands, instead of establishing an SSH connection.

#### 35. How do you encrypt a single string variable using Ansible Vault?
Use `ansible-vault encrypt_string`:
```bash
ansible-vault encrypt_string 'my_db_secret' --name 'db_password'
```

#### 36. What is the role of `notify` in a task?
It registers an alert. If the task changes the state of the target system (e.g., updating a config file), it triggers the named handler at the end of the play.

#### 37. What happens if a task with `notify` runs but reports "OK" (no changes)?
The handler will **not** be triggered. Handlers only execute if the notifying task reports a status of "changed".

#### 38. How do you force handlers to run immediately instead of at the end of a play?
Use the `meta: flush_handlers` module task.

#### 39. What is `ansible-lint`?
A command-line tool that parses playbooks to identify syntax errors, bad practices, and violations of Ansible styling guidelines.

#### 40. Explain how you can organize variables in Ansible using group_vars and host_vars.
* `group_vars/` directory contains files named after host groups, applying variables to all hosts in that group.
* `host_vars/` directory contains files named after specific host names, applying variables uniquely to that host.

#### 41. How do you define a dry run in Ansible?
Use the `--check` flag:
```bash
ansible-playbook site.yml --check
```
*Ansible will report what changes it would make without actually modifying target systems.*

#### 42. What is the `debug` module used for?
Prints statements, variable values, or registered outputs to the console during playbook execution, aiding in troubleshooting.

#### 43. What is the `file` module used for?
Manages file properties, creating directories, symlinks, deleting files, and modifying owner permissions/groups.

#### 44. What does the `lineinfile` module do?
Searches for a line in a target file using regular expressions and adds, replaces, or deletes it (useful for modifying single configuration lines).

#### 45. Explain the `setup` module.
The module responsible for gathering system facts from remote hosts when a play starts.

#### 46. What does `serial` directive do in playbooks?
Defines how many hosts Ansible should configure at a time (e.g., `serial: 2` configures two hosts, waits for completion, and moves to the next two, enabling rolling updates).

#### 47. What is Ansible Tower (or AWX)?
A web-based dashboard and REST API interface for managing Ansible in enterprise environments, offering RBAC, scheduling, and logging.

#### 48. What is target execution parallelization in Ansible?
Ansible runs tasks in parallel across hosts. By default, it spawns up to 5 parallel forks. You can increase this by editing the `forks` parameter in `ansible.cfg` or command line.

#### 49. How do you delegate a task to be run on a host other than the target?
Use the `delegate_to` directive followed by the name of the host (e.g., delegating database schema migrations to a migration controller node).

#### 50. How do you create an empty file in Ansible?
Use the `file` module with `state: touch`.
