# Module 1: Linux - 03: Process, Package & Systemd

This module covers Linux process management, init systems (systemd), service orchestration, and package management systems.

---

## STEP 1: THEORY

### 1. What are Processes, Package Managers, and Systemd?
- **Process**: A running instance of a program in execution, allocated memory, and CPU resources.
- **Package Manager**: A system utility that automates the installation, upgrading, configuration, and removal of software libraries (e.g., `apt` for Debian/Ubuntu, `yum`/`dnf` for RHEL/CentOS).
- **Systemd**: The modern initialization (init) system and service manager that bootstraps the user space and coordinates system processes after the kernel boots.

### 2. Why Were They Created?
- Before package managers, developers had to compile software from raw source code manually, resolving library version dependencies by hand.
- Before systemd, Linux used System V Init, which ran scripts sequentially, causing slow boot times and failing to restart crashed services automatically.

### 3. What Problem Do They Solve?
- Systemd runs services in parallel, dramatically improving system boot speed, and automatically restarts critical services (like web servers or databases) if they crash.
- Package managers solve dependency hell by downloading required dependencies automatically from central repositories.

### 4. Real-World Example
When Nginx crashes on a production server due to high traffic, systemd instantly restarts it in milliseconds, keeping the website online without human intervention.

### 5. Interview Explanation
> *"Systemd is the parent of all user-space processes (PID 1). It manages system daemons via 'unit files'. For package management, we use toolchains like Apt, which automatically query repository manifests, resolve dependencies, and download cryptographically verified packages. Processes inside the system cycle through states managed by the kernel scheduler."*

---

## STEP 2: ARCHITECTURE

Here is the transition states of a Linux Process:

```text
       +------------------------------------+
       |              Created               |
       +-----------------+------------------+
                         │
                         ▼
       +------------------------------------+
  ┌───>|        Ready / Running (R)         |
  │    +-----------------+------------------+
  │                      │
  │     Interrupt        │      Wait for
  │     received         │      Event / I/O
  │                      ▼
  │    +------------------------------------+
  │    |        Sleeping (S or D)           |
  │    +-----------------+------------------+
  │                      │
  │                      │ I/O Event Completes
  │                      ▼
  │    +------------------------------------+
  │    |            Stopped (T)             |
  │    +-----------------+------------------+
  │                      │
  │                      │ Process Terminates
  │                      ▼
  │    +------------------------------------+
  │    |            Zombie (Z)              |
  │    +-----------------+------------------+
  │                      │
  │                      │ Parent reads exit code
  │                      ▼
  └─────────────────── Terminated
```

### Process States Explanation:
- **Running (R)**: The process is currently executing on the CPU or is in the run queue ready to execute.
- **Interruptible Sleep (S)**: The process is waiting for an event (like user input or timer) and can be woken up by signals.
- **Uninterruptible Sleep (D)**: The process is waiting for direct hardware I/O (like reading from disk). It cannot be interrupted by signals.
- **Stopped (T)**: The process has been suspended by a signal (e.g. `Ctrl+Z`).
- **Zombie (Z)**: The process has finished executing but remains in the process table because the parent has not read its exit status code.

---

## STEP 3: HANDS-ON LAB

### 1. Manage Processes and Services

#### Search for running processes:
```bash
ps aux | grep nginx
```
* **ps aux**: Show all running processes on the system for all users.
* **grep**: Filter output to show only lines containing `nginx`.

#### Create a custom Systemd Service:
Create a simple python web service script:
```bash
mkdir -p ~/myapp
echo 'import http.server, socketserver
PORT = 8080
Handler = http.server.SimpleHTTPRequestHandler
with socketserver.TCPServer(("", PORT), Handler) as httpd:
    httpd.serve_forever()' > ~/myapp/server.py
```

Now, write a systemd service file to run it as a daemon. Create `/etc/systemd/system/myapp.service` (requires `sudo`):
```ini
[Unit]
Description=My Python Web Application
After=network.target

[Service]
ExecStart=/usr/bin/python3 /home/ubuntu/myapp/server.py
Restart=always
User=ubuntu

[Install]
WantedBy=multi-user.target
```

#### Control the custom service:
```bash
sudo systemctl daemon-reload
sudo systemctl start myapp.service
sudo systemctl enable myapp.service
sudo systemctl status myapp.service
```
* **systemctl daemon-reload**: Re-read systemd unit files to discover new or modified services.
* **start**: Launch the service immediately.
* **enable**: Configure the service to start automatically on system boot.
* **status**: Check if the service is running, its PID, and recent logs.

---

## STEP 4: DEEP DIVE

### 1. Zombie vs. Orphan Processes
- **Zombie Process**: A process that is dead but has not been cleaned up by its parent. It consumes no memory or CPU, but it does consume an entry in the system process table. If the table fills up, no new processes can start.
- **Orphan Process**: A running process whose parent has terminated. The system automatically orphans it to `systemd` (PID 1), which adopts it and manages its termination.

### 2. Process Niceness and Priority
Linux schedules CPU execution time based on priority values. You can influence scheduling using **Niceness** (value ranges from `-20` to `19`):
- A higher nice value (e.g. `19`) means the process is "very nice" and yields CPU cycles to other tasks (lower priority).
- A negative nice value (e.g. `-10`) is "not nice" and grabs more CPU runtime (higher priority, requires root access).

---

## STEP 5: TROUBLESHOOTING

### 1. Service Fails to Start
- **Error**: `Job for myapp.service failed because the control process exited with error code.`
- **Cause**: Script crash, path mismatch, or port configuration conflict.
- **Solution**: Run `journalctl` to view the service's raw standard error logs:
  ```bash
  journalctl -u myapp.service -n 50 --no-pager
  ```
  Check the path inside `ExecStart` and ensure the target port (e.g. 8080) is not already in use.

### 2. Zombie Process Accumulation
- **Error**: High process count, cannot launch new processes, `ps` shows state `Z`.
- **Cause**: Bad parent application code failing to call `wait()` to collect child exit codes.
- **Solution**: You cannot kill a zombie process directly using `kill -9` because it is already dead. You must kill the parent process instead, or restart the parent service to let PID 1 clean them up.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: How do you stop a running process with PID 1420?
  - **A**: Run `kill 1420` (sends SIGTERM) or `kill -9 1420` (sends SIGKILL if SIGTERM fails).
- **Q**: What systemd command configures a service to start on system boot?
  - **A**: `sudo systemctl enable <service_name>`.

### 2. Intermediate Questions
- **Q**: What is the difference between SIGTERM (15) and SIGKILL (9)?
  - **A**: SIGTERM asks the process to shut down gracefully (saving files, releasing resources). SIGKILL forces the process to terminate immediately and cannot be caught or ignored.
- **Q**: How do you view log events dynamically in real-time for Nginx?
  - **A**: `tail -f /var/log/nginx/access.log` or `journalctl -u nginx -f`.

### 3. Advanced Questions
- **Q**: Explain the role of the systemd daemon-reload command.
  - **A**: It instructs systemd to reload its configuration manager state, re-reading all unit files from disk so modifications are recognized before starting services.
- **Q**: What is the difference between an interruptible sleep state (S) and uninterruptible sleep state (D) in `ps`?
  - **A**: `S` is waiting for an event and can be woken up or killed immediately. `D` is typically waiting on disk device I/O and cannot be killed by signals; it will only wake up once the I/O operation finishes.

### 4. Scenario-Based Questions
- **Q**: *"Our Node.js API process starts leaking memory and becomes unresponsive. We need to kill it, restart it, and set it to run with low priority so it doesn't freeze the rest of the server during high load. How do you do this?"*
  - **A**: Run `kill -9 <PID>` to stop the stuck process. To restart it with low priority, run it with `nice -n 10 node server.js`. Alternatively, modify its systemd unit service file by setting `Nice=10` under the `[Service]` block.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Swiggy (Self-Healing Application Daemons)
Swiggy deploys microservices on container hosts. To ensure that order dispatch pipelines don't experience downtime if a script encounters an uncaught exception, they use systemd unit configurations with `Restart=always` and `RestartSec=5` to automatically recover and reboot the process instantly.

---

## STEP 8: PROJECT

Let's write a systemd service file configuration to host and manage a Node.js process:

```ini
[Unit]
Description=Production Node.js API Service
After=mongodb.service

[Service]
WorkingDirectory=/var/www/myapi
ExecStart=/usr/bin/node /var/www/myapi/index.js
Restart=always
RestartSec=5
Environment=PORT=5000 NODE_ENV=production
StandardOutput=syslog
StandardError=syslog
SyslogIdentifier=node-api

[Install]
WantedBy=multi-user.target
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Write a systemd service file that logs "Keep-Alive" to a text file every 10 seconds.
2. Find the PID of your system's systemd daemon.
3. Install the package `htop` via your system package manager.
4. Launch a command in the background using `&` and retrieve its job ID.
5. Change the niceness value of a running process using `renice`.

### Debugging Tasks (5)
1. **Scenario**: You run `systemctl start apache2` but it returns `Interactive authentication required`. *Fix*: Commands modifying system status require `sudo` privileges.
2. **Scenario**: A service fails to restart on system boot. *Fix*: Ensure the service was enabled via `systemctl enable` and check that its dependencies are loaded.
3. **Scenario**: You run `kill -9` on a process but it remains in the process list showing `[myapp] <defunct>`. *Fix*: The process is a zombie; kill its parent process.
4. **Scenario**: A package installation fails with `Could not get lock /var/lib/dpkg/lock-frontend`. *Fix*: Another instance of the package manager (Apt/dpkg) is running. Wait for it to finish or kill its process.
5. **Scenario**: You updated a service configuration file, but running `systemctl restart` does not load the new settings. *Fix*: Run `systemctl daemon-reload` first.

---

## STEP 10: REVISION NOTES

### Core Systemctl Commands
- `systemctl start <service>`: Start a service.
- `systemctl stop <service>`: Stop a service.
- `systemctl restart <service>`: Restart a service.
- `systemctl status <service>`: Check service details.
- `systemctl enable <service>`: Enable service on boot.
- `systemctl disable <service>`: Disable service on boot.

### Core Process Commands
- `ps aux`: Display all active processes.
- `top` or `htop`: Interactive live process monitoring.
- `kill -9 <PID>`: Force terminate a process.
- `killall <name>`: Kill all processes with a specific name.
- `lsof -i :<port>`: Find the process using a specific port.
