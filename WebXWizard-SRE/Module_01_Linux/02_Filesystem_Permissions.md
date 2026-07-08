# Module 1: Linux - 02: File System & Permissions

This module covers the Linux Filesystem Hierarchy Standard (FHS), inode mapping, file operations, permissions, and Access Control Lists (ACLs).

---

## STEP 1: THEORY

### 1. What is the Linux File System?
Linux uses a single directory tree structure starting from the root directory `/`. Unlike Windows, which has drive letters (`C:`, `D:`), Linux represents all storage drives, networks, processes, and connected devices as files under this single tree.

### 2. Why was the Filesystem Hierarchy Standard (FHS) Created?
To ensure consistency across different Linux distributions (RedHat, Ubuntu, CentOS, Debian), the FHS was created to define standard paths where specific types of files must reside (e.g., configurations always live in `/etc`).

### 3. What Problem Does It Solve?
Without a standardized layout, system tools, package managers, and software developers would not know where to install libraries, store runtime data, or place configurations. Standardizing this saves developers from creating custom configs for each operating system version.

### 4. Real-World Example
When Nginx or Apache loads its configuration, it naturally looks inside `/etc/nginx/` because `/etc` is the standardized location for configuration files.

### 5. Interview Explanation
> *"Linux follows a strict single-tree directory structure defined by the Filesystem Hierarchy Standard. Every resource in Linux—including files, folders, hard drives, and memory statistics—is represented as a file. Access to these resources is controlled by read, write, and execute bits assigned to owner, group, and other users."*

---

## STEP 2: ARCHITECTURE

Here is the structural tree of the Linux Filesystem Hierarchy:

```text
                                    / (Root)
                                    │
    ┌──────────┬──────────┬─────────┼──────────┬──────────┬──────────┐
    │          │          │         │          │          │          │
  /bin       /sbin      /etc      /var       /home      /proc      /dev
  (User      (System    (Config   (Variable  (User      (Kernel    (Physical
  Binaries)  Binaries)  Files)    Data)      Home)      Processes) Devices)
                                    │
                                ┌───┴───┐
                                │       │
                              /log    /tmp
```

### Key Directory Explanations:
- `/bin`: Essential commands needed in single-user mode (e.g., `ls`, `cp`, `mv`).
- `/sbin`: Essential system binaries reserved for administration (e.g., `iptables`, `reboot`).
- `/etc`: Holds static configuration files.
- `/var`: Contains variable data such as log files (`/var/log`) and cache directories.
- `/home`: User home directories where non-root users store files.
- `/proc`: Virtual filesystem providing kernel status and process IDs.
- `/dev`: Special files representing physical hardware devices (e.g., `/dev/sda` for hard drive).
- `/tmp`: Temporary files deleted on system reboot.

---

## STEP 3: HANDS-ON LAB

### 1. View and Modify File Permissions

#### Create a test folder and file:
```bash
mkdir -p ~/devops_lab
cd ~/devops_lab
touch app.conf
```
* **mkdir -p**: Create a directory. `-p` creates parent folders if they do not exist.
* **touch**: Create an empty file.

#### Inspect default permissions:
```bash
ls -l app.conf
```
* **ls -l**: List directory contents in long format showing permissions.
* *Expected Output*: `-rw-r--r-- 1 ubuntu ubuntu 0 Jun 24 21:20 app.conf`

#### Modify permissions using absolute (numeric) modes:
```bash
chmod 640 app.conf
```
* **chmod**: Change file mode bits.
* **640**: Owner can read/write (6), Group can read (4), Others have no access (0).

#### Modify ownership:
```bash
sudo chown root:ubuntu app.conf
```
* **chown**: Change file owner and group.
* **root:ubuntu**: Sets owner to `root` and group to `ubuntu`.

#### Set custom ACLs (Access Control Lists):
```bash
setfacl -m u:ubuntu:rwx app.conf
getfacl app.conf
```
* **setfacl -m**: Modify Access Control Lists. `u:ubuntu:rwx` gives user `ubuntu` read, write, and execute permissions specifically.
* **getfacl**: Read the special ACL configurations from a file.

---

## STEP 4: DEEP DIVE

### 1. Inodes (Index Nodes)
Every file in Linux has an associated **inode**. An inode is a data structure on disk containing metadata about the file (file size, owner ID, permissions, creation time, pointer to actual data blocks).
- **The File Name** is NOT stored in the inode; it is stored inside the directory file mapping.
- If you run out of inodes, you cannot create new files even if you have gigabytes of free disk space.

### 2. Hard Links vs. Soft (Symbolic) Links
- **Hard Link**: A pointer sharing the exact same inode. If you delete the original file, the hard link still retains the data blocks. Cannot span across different filesystems.
- **Soft Link (Symlink)**: A text pointer containing the path to another file. If the original file is deleted, the symlink breaks (pointing to nothing). Can cross filesystems.

```text
[Hard Link] ──────> [ Inode 12345 ] <────── [Original File]
                                                 ▲
[Soft Link] ─────────────────────────────────────┘
```

---

## STEP 5: TROUBLESHOOTING

### 1. Out of Inodes Error
- **Error**: `No space left on device` (but running `df -h` shows 50% storage available).
- **Cause**: The filesystem has run out of allocated Inode entries (typically caused by thousands of tiny temporary files or session tokens).
- **Verification**: Run `df -i` to check Inode usage.
- **Solution**: Find and delete folders containing millions of small files:
  ```bash
  find /var/tmp -type f -delete
  ```

### 2. Broken Symlinks
- **Error**: `No such file or directory` when trying to read/run a symlink.
- **Cause**: The source file was moved or deleted, causing the link to point to a dead path.
- **Fix**: Re-link using `ln -sf <target_path> <link_name>` or delete the dangling link.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What does `chmod 755 filename` do?
  - **A**: It gives Read/Write/Execute (7) to the owner, Read/Execute (5) to the group, and Read/Execute (5) to others.
- **Q**: What is the difference between `/bin` and `/sbin`?
  - **A**: `/bin` contains binaries for general users. `/sbin` contains binaries for system administrative tasks.

### 2. Intermediate Questions
- **Q**: If a directory has permissions `drwxr-xr-x`, what does the leading `d` stand for?
  - **A**: The leading `d` represents that the entry is a directory. (Other common indicators: `-` for regular file, `l` for symlink).
- **Q**: How does the kernel process a write instruction to a file with a sticky bit set?
  - **A**: The sticky bit (e.g. on `/tmp`) ensures that only the file owner or root can delete or rename files inside that directory, even if other users have write permissions.

### 3. Advanced Questions
- **Q**: Describe what SUID (Set Owner User ID) does when configured on an executable file.
  - **A**: It causes the file to run with the permissions of the file owner (e.g., root) rather than the user calling it. An example is the `passwd` command.
- **Q**: How would you find files in the system with permissions set to `777` using a single command?
  - **A**: `find / -type f -perm 0777`.

### 4. Scenario-Based Questions
- **Q**: *"A developer says they cannot write logs to `/var/log/app/` despite belonging to the group assigned to the folder. How do you resolve this?"*
  - **A**: Check both folder and parent directory permissions. Ensure write permissions (`w`) are enabled on the `/var/log/app/` folder for the group. If permissions look correct, check if SELinux or AppArmor is blocking the write, or if the filesystem is mounted read-only.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Stripe (Restricting Access to Configurations)
Stripe uses strict security access standards. They enforce explicit Unix groups and file permissions on API credential directories, using Access Control Lists (ACLs) to ensure only authorized service accounts can read raw certificates while blocking root operations.

---

## STEP 8: PROJECT

Let's write a shell script to scan a directory and alert on files that have insecure public permissions (e.g., 777 or write access for others):

```bash
#!/bin/bash
# audit_permissions.sh - Audit files with unsafe permissions

TARGET_DIR=${1:-/var/www}

echo "=== PERMISSION AUDIT FOR: $TARGET_DIR ==="
if [ ! -d "$TARGET_DIR" ]; then
    echo "Directory does not exist."
    exit 1
fi

# Find files with other-write permissions (last octal digit is 2, 3, 6, 7)
find "$TARGET_DIR" -type f -perm -o+w -exec ls -lh {} \;
echo "========================================="
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Create a hard link and soft link of a file, then run `ls -i` to verify their inodes.
2. Change the group of a folder recursively using the `-R` flag.
3. Configure the sticky bit on a custom folder `~/sandbox`.
4. Use `setfacl` to grant read-only access to a specific user on `app.conf`.
5. Remove all ACL configurations from a file with a single command.

### Debugging Tasks (5)
1. **Scenario**: You run a script and it fails with `chown: changing ownership of 'x': Operation not permitted`. *Fix*: Only root (`sudo`) can change file ownership.
2. **Scenario**: You cannot access a directory despite having read (`r`) permissions on it. *Fix*: You need execute (`x`) permissions to enter/traverse a directory.
3. **Scenario**: You set a directory to write-only for a group, but group members cannot see the list of files. *Fix*: Add read (`r`) permission to the directory.
4. **Scenario**: A symlink shows red color in terminal. *Fix*: The target file it points to was deleted. Delete or update the symlink.
5. **Scenario**: An application throws `Disk Full` errors, but `df -h` shows plenty of space. *Fix*: Run `df -i` to check for inode exhaustion and delete excessive files.

---

## STEP 10: REVISION NOTES

### Octal Permission Guide
- **Read (r)** = 4
- **Write (w)** = 2
- **Execute (x)** = 1
- *Example*: Owner (rwx = 7), Group (r-x = 5), Others (r-- = 4) => `chmod 754`

### Cheat Sheet Commands
- `chmod <perms> <file>`: Modify file access permissions.
- `chown <owner>:<group> <file>`: Modify file owner and group.
- `ln -s <target> <link>`: Create a symbolic (soft) link.
- `df -i`: Display system inode usage statistics.
- `setfacl -m u:<user>:<perms> <file>`: Add an Access Control List rule.
