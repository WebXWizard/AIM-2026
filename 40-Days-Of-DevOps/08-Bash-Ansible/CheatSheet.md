# 📋 Ansible Cheat Sheet (One-Page Reference)

A collection of essential Ansible commands, configuration files, ad-hoc execution patterns, and vault utilities.

---

## 💻 Ad-Hoc Commands
Ad-hoc commands let you execute single tasks instantly on target servers without writing full playbooks:

* **`ansible all -m ping -i hosts.ini`** - Tests SSH connectivity to all inventory hosts.
* **`ansible webservers -m shell -a "df -h" -i hosts.ini`** - Executes shell commands on the `webservers` host group.
* **`ansible all -m apt -a "name=nginx state=present" -b -i hosts.ini`** - Installs Nginx on all hosts (`-b` runs as root / become).
* **`ansible database -m service -a "name=postgresql state=restarted" -b`** - Restarts PostgreSQL database service on database host group.
* **`ansible all -m copy -a "src=index.html dest=/var/www/html/" -b`** - Copies local file to target destinations.

---

## 🔒 Ansible Vault Secrets Management
Encrypt and decrypt sensitive playbooks/variables files:

* **`ansible-vault create secret.yml`** - Creates a new encrypted variables file.
* **`ansible-vault encrypt secret.yml`** - Encrypts an existing variables file.
* **`ansible-vault decrypt secret.yml`** - Decrypts an encrypted file back to plain text.
* **`ansible-vault edit secret.yml`** - Edits an encrypted file in place.
* **`ansible-playbook playbook.yml --ask-vault-pass`** - Prompts for password to run a playbook containing vaulted secrets.
* **`ansible-playbook playbook.yml --vault-password-file ~/.vault_pass`** - Runs playbook using a password file to automate decryption.

---

## ⚙️ Ansible Configuration (`ansible.cfg`)
Place this file at your project root to override default settings:

```ini
[defaults]
inventory = ./hosts.ini
remote_user = ubuntu
private_key_file = ~/.ssh/id_rsa
host_key_checking = False # Disable host key checking prompts
```

---

## 📂 Static Inventory File (`hosts.ini`)
```ini
[webservers]
web1.example.com ansible_host=10.0.1.20 ansible_user=ubuntu
web2.example.com ansible_host=10.0.1.21

[dbservers]
db1.example.com ansible_host=10.0.2.50

[production:children]
webservers
dbservers
```
