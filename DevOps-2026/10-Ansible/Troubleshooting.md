# 🐞 Ansible Troubleshooting Runbook

This document describes common Ansible errors, explains why they occur, and details step-by-step diagnostic and resolution actions.

---

## 1. SSH Connection Failure ("UNREACHABLE: Failed to connect to the host via ssh")

### Why the error occurs
Ansible cannot establish a secure SSH channel to the target host. This is caused by invalid private key paths, incorrect usernames, firewalls blocking port 22, or missing target keys in the host's `authorized_keys` file.

### How to identify it
Executing playbooks or ad-hoc tasks returns unreachable warnings:
```text
web-01 | UNREACHABLE! => {
    "changed": false,
    "msg": "Failed to connect to the host via ssh: Permission denied (publickey).",
    "unreachable": true
}
```

### How to resolve it
1. Run connection tests with verbosity flags (`-vvvv`) to trace raw SSH output logs:
   ```bash
   ansible webservers -i hosts -m ping -vvvv
   ```
2. Verify you can connect to the host manually using the SSH key:
   ```bash
   ssh -i ~/.ssh/id_ansible ubuntu@<target-ip>
   ```
3. If connecting as a non-default user, define the variable inside the inventory:
   ```ini
   ansible_user=my-custom-user
   ```
4. Verify port 22 is open on the target security firewall.

---

## 2. Syntax Errors ("YAML syntax error: mapping values are not allowed here")

### Why the error occurs
YAML is spacing-sensitive. Indentation mismatches (using tabs instead of spaces, or aligning sub-elements incorrectly) prevent the YAML parser from parsing the file.

### How to identify it
Running playbooks fails immediately:
```text
ERROR! Syntax Error while loading YAML.
The error appears to be in '/tmp/playbook.yml': line 12, column 10
```

### How to resolve it
1. Validate the syntax:
   ```bash
   ansible-playbook -i hosts playbook.yml --syntax-check
   ```
2. Verify you are using **spaces**, never tab characters.
3. Ensure list items (`- name:`) are aligned at the same indentation level as sibling elements.

---

## 3. Privilege Escalation Failure ("Missing sudo password")

### Why the error occurs
Your playbook has `become: yes` configured, but the target SSH user requires a password to run sudo commands, and you did not pass one.

### How to identify it
The playbook run crashes during execution:
```text
fatal: [web-01]: FAILED! => {"changed": false, "module_stderr": "sudo: a password is required", "msg": "MODULE FAILURE"}
```

### How to resolve it
1. Pass the become password flag at runtime:
   ```bash
   ansible-playbook -i hosts playbook.yml --ask-become-pass
   ```
2. **Preferred Way**: Configure passwordless sudo for the user on the target host by editing `/etc/sudoers` or `/etc/sudoers.d/90-ansible-users`:
   ```text
   ubuntu ALL=(ALL) NOPASSWD:ALL
   ```
```
