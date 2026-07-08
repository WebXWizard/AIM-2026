# 🏭 Production Operations & Best Practices: Linux

This document details how companies manage Linux fleets in production, optimize resources, secure servers, and avoid common configuration mistakes.

---

## 1. Production Example: Headless Enterprise Deployments

In corporate cloud deployments (like AWS EC2 or Google Cloud VM instances), we provision Linux in **Headless Mode** (no GUI).
* We use minimal AMIs (e.g. `Ubuntu minimal` or `Alpine Linux` for Docker containers).
* System administration is performed entirely via secure CLI terminals using SSH or AWS Systems Manager (SSM) Session Manager.
* Configuration changes are never applied manually on target servers. Instead, we use Infrastructure as Code (Terraform) and Configuration Management (Ansible) to guarantee environment parity across staging and production.

---

## 2. Real DevOps Scenario: Log Files Pruning automation

### Problem
A production application server crashed repeatedly because its root volume ran out of space. Developers logged verbose debug statements to `/var/log/app.log`, filling up 50GB of storage within a week.

### Solution
We resolved this by setting up `/etc/logrotate.d/app` configuration to automatically rotate, compress, and delete old logs:

Create the logrotate configuration file `/etc/logrotate.d/app`:
```text
/var/log/app.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    copytruncate
}
```
* **`daily`**: Rotate logs every 24 hours.
* **`rotate 7`**: Keep only 7 compressed archives, automatically deleting older files.
* **`compress`**: Use gzip to compress historical logs.
* **`copytruncate`**: Truncate the original log file in-place instead of creating a new file descriptor, allowing active applications to write without interruption.

---

## 3. Security Best Practices

1. **Disable Password Authentication**: Force SSH key-based logins inside `/etc/ssh/sshd_config` (`PasswordAuthentication no`).
2. **Apply Principle of Least Privilege**: Run application container services (like Node.js or Java APIs) as dedicated, unprivileged system users (e.g. `appuser`) rather than the root superuser.
3. **Configure Firewalls**: Enable UFW or configure AWS Security Groups to deny all inbound traffic by default, whitelisting only ports 80/443 (HTTP/S) and port 22/2222 (SSH).
4. **Audit Commands**: Track administrative actions by enforcing session logs via `/var/log/secure` or `/var/log/auth.log`.

---

## 4. Performance Optimization

1. **Optimize Page Cache**: Adjust kernel swappiness to control how aggressively the kernel writes pages to swap space.
   Modify `/etc/sysctl.conf`:
   ```ini
   vm.swappiness = 10
   ```
   *Lower swappiness values (like 10) tell the kernel to keep pages in physical RAM as long as possible, improving performance.*
2. **Increase File Descriptors Limits**: High-concurrency servers (like Nginx reverse proxies) require handling thousands of open sockets simultaneously. Raise the limit inside `/etc/security/limits.conf`:
   ```text
   * soft nofile 65535
   * hard nofile 65535
   ```
3. **Use `noatime` Mounting**: Prevent disk access time updates during read operations to reduce disk writes (configure in `/etc/fstab`).

---

## 5. Common Configuration Mistakes

* **Running commands as Root**: Using `sudo` for everyday navigation. This can result in system files being owned by root, causing subsequent application crashes.
* **Deleting Open Log Files Directly**: Running `rm /var/log/syslog` instead of truncating it (`> /var/log/syslog`). The disk space will remain allocated because the process descriptor is still open.
* **Not configuring Logrotate**: Leaving new applications to log to standard output or unmanaged files without configuring rotation schedules, leading to disk space exhaustion.
* **Modifying `/etc/passwd` manually**: Deleting or editing user records using standard editors like `vi` instead of `userdel` or `usermod`, which can corrupt accounts tables.
