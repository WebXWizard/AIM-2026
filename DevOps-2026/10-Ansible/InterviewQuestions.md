# ❓ Chapter 10 Interview Questions: Ansible Automation

This document compiles interview preparation assets, including mock interview QA, multiple-choice questions, theoretical questions, hands-on terminal tasks, and scenario-based troubleshooting questions.

---

## 1. Professional Interview Questions & Answers

### A. Basic Level

#### Q1. What does Idempotency mean in Ansible?
**Answer**: Idempotency is a core design feature of Ansible modules. It guarantees that running a playbook multiple times on a target system will always result in the same desired configuration state. If the target system is already in the correct state, Ansible makes no modifications (returns status `ok`), saving processing time and preventing unintended side-effects.

#### Q2. Explain the difference between static and dynamic inventories.
**Answer**:
* **Static Inventory**: A manually edited text file (usually in INI or YAML format) listing fixed IP addresses or hostnames.
* **Dynamic Inventory**: A script or plugin that queries cloud providers (like AWS, GCP, or Azure) to fetch a list of target host IPs dynamically based on tags at runtime.

---

### B. Intermediate Level

#### Q3. Explain the difference between Handlers and standard Tasks.
**Answer**:
* **Tasks**: Standard steps executed sequentially. They run on every playbook execution unless restricted by conditions.
* **Handlers**: Special tasks that are defined in a separate block and execute only when **notified** by an upstream task that has returned a state of `changed` (e.g. restarting a service only if its configuration file was modified). Handlers execute at the very end of the play.

#### Q4. What is Ansible Vault and how does it protect sensitive data?
**Answer**: Ansible Vault is a built-in file encryption tool. It uses AES-256 encryption to encrypt sensitive files, variables, or templates (like database passwords or API tokens) using a password. Users can commit encrypted files to version control securely, decrypting them at runtime using:
```bash
ansible-playbook -i hosts playbook.yml --ask-vault-pass
```

---

### C. Advanced Level

#### Q5. Explain the role of Roles and how they structure complex playbooks.
**Answer**: Roles are modular directory structures used to organize playbooks. Instead of writing a single 2000-line YAML file, roles partition configurations into:
* `tasks/main.yml`: The core execution steps.
* `handlers/main.yml`: Service restart actions.
* `vars/main.yml`: Static role variables.
* `templates/`: Jinja2 templates (dynamic files configurations).
* `files/`: Static files to copy.
Roles are shared via Ansible Galaxy and imported into playbooks using `roles:` declarations.

#### Q6. How does Ansible scale its connections execution across hundreds of hosts?
**Answer**: Ansible manages parallel connections using **Forks**:
1. By default, Ansible runs with `forks = 5`, meaning it connects to and executes tasks on up to 5 hosts simultaneously before moving to the next batch.
2. SREs scale this in high-traffic environments by modifying the `forks` parameter inside `ansible.cfg` (e.g., setting `forks = 50` or `100`).
3. Ansible uses SSH multiplexing (ControlPersist) to keep SSH channels open, reducing connection handshake latency overhead.

---

### D. HR & Scenario Level

#### Q7. A playbook fails midway during execution due to an SSH connection drop. How do you resume without executing completed stages?
**Answer**:
1. **Use `--retry-limit`**: Ansible creates a `.retry` file containing the names of failed hosts. You can retry execution specifically on those hosts:
   ```bash
   ansible-playbook -i hosts playbook.yml --limit @playbook.retry
   ```
2. **Use Tags**: If you only want to run specific stages (e.g. task block `deploy`), tag your tasks and run:
   ```bash
   ansible-playbook -i hosts playbook.yml --tags "deploy"
   ```

---

## 2. Self-Assessment Questions

### A. 10 Multiple-Choice Questions (MCQs)
1. What transport protocol does Ansible use by default to connect to target hosts?
   * A) HTTP
   * B) SSH (Correct)
   * C) Telnet
   * D) FTP
2. Which exit status indicates that a task applied modifications to a target host?
   * A) OK
   * B) FAILED
   * C) CHANGED (Correct)
   * D) UNREACHABLE
3. What is the tool used to encrypt sensitive variables files in Ansible?
   * A) `ansible-crypt`
   * B) `ansible-vault` (Correct)
   * C) `ansible-galaxy`
   * D) `gpg`
4. Which directory in an Ansible Role contains the task execution steps?
   * A) `vars/`
   * B) `templates/`
   * C) `tasks/` (Correct)
   * D) `handlers/`
5. What module checks host reachability and returns a "pong"?
   * A) `shell`
   * B) `ping` (Correct)
   * C) `command`
   * D) `debug`
6. What parameter controls parallel host connections in `ansible.cfg`?
   * A) `parallel`
   * B) `forks` (Correct)
   * C) `connections`
   * D) `limit`
7. Which module compiles files dynamically on hosts using custom variables?
   * A) `copy`
   * B) `template` (Correct)
   * C) `file`
   * D) `lineinfile`
8. When do handlers run during a playbook execution?
   * A) At the start of the play
   * B) Immediately after the task that notified them
   * C) At the end of the play (Correct)
   * D) Only when a task fails
9. What flag skips actual modifications and performs a dry-run test?
   * A) `--dry`
   * B) `-C` (Correct)
   * C) `--syntax`
   * D) `-e`
10. Which folder in a role directory stores dynamic Jinja2 template files?
    * A) `files/`
    * B) `vars/`
    * C) `templates/` (Correct)
    * D) `meta/`

### B. 10 Theory Questions
1. Describe what idempotency accomplishes in automation engineering.
2. Explain the difference between Ansible Control nodes and Managed nodes.
3. What is the role of facts gathering (`gather_facts`) in playbook runs?
4. How do handlers differ from standard tasks?
5. Describe the structure of a Jinja2 template file.
6. What is the purpose of the `become: yes` directive?
7. Explain how the `hosts` file groups targets.
8. Describe how tags optimize playbook execution times.
9. Explain how the `lineinfile` module manages configurations.
10. How does SSH ControlPersist speed up Ansible runs?

### C. 10 Practical Terminal Tasks
1. Install Ansible on an Ubuntu host.
2. Run an ad-hoc ping test against host group `databases`.
3. Check the syntax of a playbook `app.yml` without executing it.
4. Encrypt a variable file `secrets.yml` using Ansible Vault.
5. Execute a playbook with a dry-run check.
6. Write an ad-hoc command to check memory usage on all hosts.
7. Create a new Ansible Role directory layout using the CLI.
8. Run a playbook limiting execution to a single host IP.
9. Generate an SSH keypair for Ansible connections.
10. View the contents of an encrypted Vault file without decrypting it.

### D. 5 Scenario Questions
1. **Scenario**: A task copies a configuration template to a target server, but Nginx needs to reload to apply the change. How do you write this connection?
2. **Scenario**: You want to deploy an application only if the target host's operating system is Ubuntu. How do you write this condition?
3. **Scenario**: A playbook fails during execution, displaying: `Host key verification failed`. Why does this occur and how do you resolve it?
4. **Scenario**: You want to pass a target environment variable (e.g. `env=prod`) dynamically when triggering a playbook run. What CLI flag do you use?
5. **Scenario**: You manage a dynamic scaling group on AWS. How do you configure Ansible to automatically detect and run playbooks on new instances based on resource tags?
