# 📋 Linux Revision Notes & Cheat Sheet

A concise quick-reference resource containing core Linux commands, folder layouts, and key architectural summaries.

---

## 1. Quick Revision Notes

* **System Call Interface (SCI)**: The gateway separating user applications from accessing hardware devices directly.
* **Header Files & Kernel**: The brain controls system execution processes, virtual page indexing RAM, virtual file access, and network interfaces.
* **ヘッドレス (Headless) Mode**: Servers run without Graphical User Interfaces (GUIs) to conserve system memory.
* **Process Priority (Niceness)**: Niceness values range from `-20` (highest priority, least nice) to `19` (lowest priority, most nice).
* **SIGTERM (15) vs SIGKILL (9)**: SIGTERM asks the process to exit gracefully; SIGKILL tells the kernel to destroy the process thread instantly.

---

## 2. Command Quick Reference

### Navigation & Utilities
* `pwd` - Show current working directory.
* `ls -lah` - Show long format files, including hidden ones, with human-readable file sizes.
* `cd -` - Switch directory back to the last path.
* `mkdir -p /path/to/folder` - Create nested directories without error if they exist.

### Permissions & Security
* `chmod 755 script.sh` - Grant `rwx` to owner, `r-x` to group and others.
* `chmod 600 key.pem` - Grant `rw-` to owner, restrict others (needed for SSH private keys).
* `chown -R nginx:www-data /var/www` - Change ownership recursively.
* `getfacl file.txt` - Display Access Control List permissions of a file.

### Systems Diagnostics
* `df -h` - Show filesystem storage space metrics.
* `du -sh *` - Display total size of files and folders in active path.
* `free -h` - Display total physical RAM and Swap usage metrics.
* `top` / `htop` - Interactive real-time process list.
* `ps aux` - Static list of all running processes.
* `sudo ss -tulpn` - Show listening ports and bound process details.

---

## 3. Directory Cheat Sheet

* `/etc/` - Host-specific configuration files.
* `/var/log/` - Core system and application logs.
* `/proc/` - Real-time process configurations and statistics.
* `/dev/` - Storage devices and hardware channels.
* `/tmp/` - Temporary files (erased on restart).

---

## 4. Summary

Linux is a monolithic, highly stable, secure operating system. Its design utilizes file-based representations for all system features, making it the perfect platform for automation scripting. Mastering Linux directories, process controls, user groups, and networking is the first step to deploying robust systems in production cloud networks.
