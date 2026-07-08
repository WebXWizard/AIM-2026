# 📋 Linux Cheat Sheet (One-Page Reference)

A hand-crafted quick reference guide for essential Linux operations, shortcuts, permissions, and network analysis tools.

---

## 📂 File System & Navigation
* `pwd` - Print current working directory path.
* `ls -lah` - Show files, including hidden ones, in a detailed, human-readable list.
* `cd -` - Switch back to the previous working directory.
* `mkdir -p /path/to/dir` - Create nested directories without error.
* `rm -rf /path` - Delete directories and files recursively (Caution!).
* `cp -rp src/ dest/` - Copy folders recursively preserving permissions.
* `mv src dest` - Rename or relocate a folder/file.

---

## 🔑 Permissions & Ownership
* `chmod 755 file` - Owner: `rwx`, Group/Others: `r-x`.
* `chmod 600 file` - Owner: `rw-`, Group/Others: `---` (standard for private SSH keys).
* `chown -R user:group dir` - Recursively change file owner and group.
* `getfacl file` - View Access Control List (ACL) configurations.
* `setfacl -m u:username:rwx file` - Set custom permissions for a specific user.

---

## ⚙️ Process & System Monitoring
* `ps aux` - List all running processes on the system.
* `htop` / `top` - Interactive real-time process list and resource monitor.
* `kill -15 <PID>` - Send standard exit request (SIGTERM) to a process.
* `kill -9 <PID>` - Force-terminate a process instantly (SIGKILL).
* `df -h` - Show disk space metrics for all mounted systems.
* `du -sh *` - Display total disk space usage of files in current folder.
* `free -h` - Check available physical RAM and swap memory.

---

## 🌐 Network Operations
* `ip addr show` - Check IP addresses bound to network interfaces.
* `ss -tulpn` - View active listening TCP and UDP sockets with PIDs.
* `ping -c 4 google.com` - Send 4 ICMP packets to test internet connection.
* `curl -I https://example.com` - Fetch HTTP headers from a URL.
* `wget -c URL` - Resumable file downloader.
* `nslookup google.com` - Map hostnames to IP addresses using default DNS.

---

## 📜 Logs & System Services
* `systemctl start name` - Start a systemd background service.
* `systemctl enable name` - Configure service to run on boot.
* `systemctl status name` - Verify service health metrics and configuration status.
* `journalctl -u name -f` - Stream live logging output of a service.
* `journalctl -p err -n 100` - Show the 100 most recent system error logs.
