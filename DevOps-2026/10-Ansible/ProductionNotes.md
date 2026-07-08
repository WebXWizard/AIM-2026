# 🏭 Production Operations & Best Practices: Ansible

This document details how companies manage Ansible automation at scale, configure secure credentials vaults, optimize network connection latency, and avoid common execution mistakes.

---

## 1. Production Example: Centralized Automation using Ansible AWX / Tower

In enterprise architectures, SRE teams do not run playbooks manually from their workstations. Instead, they use a centralized web console and scheduling engine called **Ansible Tower** (or the open-source upstream **AWX**):

```text
 [Developer Git Push] ──> [WebHook Trigger] ──> [Ansible AWX Controller] ──> [Fetches Dynamic EC2 Inventory] ──> [Executes Playbook on hosts]
```

* **Role-Based Access Control (RBAC)**: Restricts who can execute specific playbooks (e.g. junior developers can trigger staging runs, but only leads can trigger production deploys).
* **Centralized Logging**: Captures task execution statuses (CHANGED, OK, FAILED) across all runs in a central database, forwarding logs to Elasticsearch or Datadog.
* **Encrypted Credentials Store**: Holds SSH keys, AWS secrets, and database passwords securely in AWX memory, injecting them at runtime without displaying them to engineers.

---

## 2. Real DevOps Scenario: Remediating Configuration Drift in dynamic groups

### Problem
A company deployed Nginx across 50 VM scaling instances. Over time, engineers SSH'd into random instances to apply temporary hotfixes, causing **Configuration Drift**. The configurations diverged, and new VM scaling instances did not match active servers.

### Resolution
We resolved this by setting up a scheduled Ansible Cron Job to run playbooks periodically:

1. **Codified Configurations**: Converted all ad-hoc server settings into a master role `nginx_web`.
2. **Setup Scheduled Cron Runs**: Configured a Jenkins job or AWX schedule to execute the playbook every hour:
   ```bash
   ansible-playbook -i production-hosts site.yml --diff
   ```
   *The `--diff` flag prints the exact configuration changes applied, making it easy to identify which files drifted.*
3. **Restricted Direct SSH Access**: Configured Security Groups to deny direct port 22 access, forcing all changes to be applied via the code repo, ensuring absolute environment consistency.

---

## 3. Security Best Practices

1. **Never Commit Decrypted Vault Keys**: Store Vault passwords in local files (`.vault_pass`) listed in `.gitignore` so they are never pushed to public repositories.
2. **Restrict Sudo Privileges**: Limit the `become` privilege block only to tasks that explicitly require root permissions (like package installs), instead of configuring it globally at the top of the playbook.
3. **Use SSH Key Rotation**: Configure Ansible to connect to hosts using keys that are rotated monthly.

---

## 4. Performance Optimization

1. **Enable SSH Pipeling**: Pipelining reduces the count of SSH connections required to run a task by executing Python modules directly in memory rather than copying files.
   Modify `/etc/ansible/ansible.cfg` or local `ansible.cfg`:
   ```ini
   [ssh_connection]
   pipelining = True
   ```
2. **Enable Fact Caching**: Gathering facts takes up to 5 seconds per host. Cache these details locally in Redis or files to speed up runs:
   ```ini
   [defaults]
   fact_caching = jsonfile
   fact_caching_connection = /tmp/ansible_fact_cache
   fact_caching_timeout = 86400 # Cache for 24 hours
   ```
3. **Optimize Forks**: Increase forks to process multiple hosts in parallel (e.g. set `forks = 50`).

---

## 5. Common Configuration Mistakes

* **Treating Playbooks like Bash Scripts**: Using the `shell` or `command` modules for tasks that have dedicated Ansible modules (like `apt` or `file`). This breaks idempotency.
* **Forgetting to Quote Variables**: Using `dest: /etc/{{ app_name }}` without quotes, causing YAML syntax compilation errors. Use `dest: "/etc/{{ app_name }}"`.
* **Not using dry-runs (`--check`)**: Running playbooks directly on production hosts without testing their impact using check mode first.
* **Hardcoding Host IPs in Playbooks**: Specifying fixed IP addresses in playbooks instead of referencing inventory group names.
