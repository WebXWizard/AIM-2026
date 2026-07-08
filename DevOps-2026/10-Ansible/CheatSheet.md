# 📋 Ansible Automation Revision Notes & Cheat Sheet

A concise quick-reference resource containing YAML tags, module arguments, and CLI parameters.

---

## 1. Quick Revision Notes

* **Agentless Push**: Ansible does not require agent software on targets. It pushes Python scripts over SSH.
* **Idempotency**: The guarantee that running a task repeatedly on a system yields the same result without unintended side effects.
* **Facts**: JSON variables populated by target hosts at the start of a playbook run (e.g. OS distribution, RAM, IP addresses).
* **Become**: Directive used to escalate privileges via sudo to run tasks as root.
* **Handlers**: Tasks that run only when triggered (notified) by an upstream task that returned status `changed`.

---

## 2. Playbook Skeleton Template

```yaml
---
- name: Playbook Blueprint
  hosts: target_hosts
  become: yes
  
  vars:
    app_version: "2.4.1"
    
  tasks:
    - name: Conditional Task
      debug:
        msg: "System OS is {{ ansible_distribution }}"
      when: ansible_distribution == "Ubuntu"
      tags: [ "debug", "info" ]
      
    - name: Notify Handler Task
      copy:
        src: files/config.conf
        dest: /etc/app/config.conf
      notify: Restart App Service
      
  handlers:
    - name: Restart App Service
      service:
        name: app_service
        state: restarted
```

---

## 3. CLI Command Guide

* **Ad-Hoc shell commands run**:
  ```bash
  ansible all -i hosts -m shell -a "uptime"
  ```
* **Verify Playbook syntax**:
  ```bash
  ansible-playbook -i hosts playbook.yml --syntax-check
  ```
* **Dry-Run check execution**:
  ```bash
  ansible-playbook -i hosts playbook.yml -C
  ```
* **Running Playbook with Vault variables**:
  ```bash
  ansible-playbook -i hosts playbook.yml --ask-vault-pass
  ```
* **Interactive Vault decryption**:
  ```bash
  ansible-vault decrypt secrets.yml
  ```

---

## 4. Summary

Ansible is Red Hat's premier configuration management framework. By using human-readable YAML playbooks, agentless SSH connections, and idempotent modules, it allows engineers to manage VM clusters, automate application deployments, and enforce security policies consistently at scale.
```
