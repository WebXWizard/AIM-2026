# 🧪 Chapter 1 Labs: System Administration & Access Control

This document contains step-by-step practical labs to master user directories management, access control lists (ACLs), SSH daemon lockdowns, and disk diagnostic tools.

---

## 🛠️ Lab 1: User, Group, and Permission Security Lockdown

### Goal
Configure a multi-user, multi-group directory layout where:
- A directory `/opt/secure_project` is created.
- The `lead_developer` has full read/write access.
- The group `developers` has read/write access.
- The group `auditors` has read-only access.
- No other users have any access.

---

### Step-by-Step Instructions

#### Step 1: Create groups and users
```bash
# Create target group categories
sudo groupadd developers
sudo groupadd auditors

# Create users and assign to primary/secondary groups
sudo useradd -m -s /bin/bash -g developers lead_developer
sudo useradd -m -s /bin/bash -g developers dev_member
sudo useradd -m -s /bin/bash -g auditors auditor_member
sudo useradd -m -s /bin/bash rogue_user # User outside groups
```

#### Step 2: Create the directory and configure default permissions
```bash
# Create directory path
sudo mkdir -p /opt/secure_project

# Set directory owner to lead_developer and group to developers
sudo chown -R lead_developer:developers /opt/secure_project

# Standard permissions: Owner (rwx), Group (r-x), Others (none)
sudo chmod 750 /opt/secure_project
```

#### Step 3: Apply Fine-Grained Permissions using POSIX ACLs
Standard permissions only support one owner and one group. To give the `auditors` group read-only access and the `developers` group read-write access recursively, we configure ACLs:
```bash
# Grant developers group read/write/execute rights
sudo setfacl -m g:developers:rwx /opt/secure_project

# Grant auditors group read/execute rights
sudo setfacl -m g:auditors:r-x /opt/secure_project

# Block others completely
sudo setfacl -m o::- /opt/secure_project
```

#### Step 4: Verify the ACL Configurations
```bash
getfacl /opt/secure_project
```
*Verify output maps groups to correct access settings.*

---

## 🛠️ Lab 2: Secure SSH Daemon Configurations

### Goal
Configure a secure SSH connection setup using key-based authentication, disabling password logins, and customizing ports.

---

### Step-by-Step Instructions

#### Step 1: Generate SSH Keypair locally
```bash
# Run this on your workstation (client machine)
ssh-keygen -t ed25519 -f ~/.ssh/id_handbook -C "devops-handbook"
```

#### Step 2: Transfer the Public Key to the Server
```bash
# Transfer public key to target server
ssh-copy-id -i ~/.ssh/id_handbook.pub ubuntu@<server-ip>
```

#### Step 3: Modify Server SSH Daemon configuration
```bash
# Open configuration file on the server
sudo vi /etc/ssh/sshd_config
```
Modify or append the following values:
```text
Port 2222                 # Use non-standard port
PermitRootLogin no        # Disable root login
PasswordAuthentication no # Disable password logins
```
Save and exit.

#### Step 4: Test SSH Syntax and Restart Service
```bash
# Test configuration syntax
sudo sshd -t

# Restart the SSH daemon
sudo systemctl restart sshd
```

#### Step 5: Connect using the Key on port 2222
```bash
ssh -i ~/.ssh/id_handbook -p 2222 ubuntu@<server-ip>
```
