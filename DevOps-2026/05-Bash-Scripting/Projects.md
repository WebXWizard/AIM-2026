# 💻 Chapter 5 Projects: Systems Backups & Logs Rotation

This document details a mini project (Automated Configuration Backup script) and an assignment (Log Rotation automation).

---

## 🚀 Mini Project: Automated Configuration Backup Tool

### Objective
Create a shell script `auto_backup.sh` that bundles `/etc/nginx/` and `/etc/ssh/` configuration folders into a timestamped tarball, generates an MD5 verification checksum, and logs backup telemetry data directly to a JSON file.

### Script Code (`auto_backup.sh`)
Save this file as `auto_backup.sh`:

```bash
#!/bin/bash
# ==============================================================================
# Script: auto_backup.sh
# Description: Compresses, hashes, and logs configuration backups.
# ==============================================================================

set -euo pipefail

# Directories & Settings
BACKUP_DIR="/opt/backups"
TARGETS="/etc/nginx /etc/ssh"
TIMESTAMP=$(date '+%Y-%m-%d_%H-%M-%S')
ARCHIVE_NAME="config_backup_${TIMESTAMP}.tar.gz"
ARCHIVE_PATH="${BACKUP_DIR}/${ARCHIVE_NAME}"
METADATA_JSON="${BACKUP_DIR}/backup_history.json"

# Ensure user is root
if [ "$EUID" -ne 0 ]; then
    echo "[ERROR] This script must run as root." >&2
    exit 1
fi

# Ensure backup directory exists
mkdir -p "$BACKUP_DIR"

echo "Initializing backup process..."

# 1. Compress Targets
if tar -czf "$ARCHIVE_PATH" $TARGETS 2>/dev/null; then
    echo "Archive created successfully: $ARCHIVE_PATH"
else
    echo "[ERROR] Tar compression failed." >&2
    exit 1
fi

# 2. Generate SHA-256 Checksum
CHECKSUM=$(sha256sum "$ARCHIVE_PATH" | awk '{print $1}')
FILE_SIZE=$(du -b "$ARCHIVE_PATH" | awk '{print $1}')

# 3. Log Telemetry to JSON database
# Ensure file exists with a JSON array start
if [ ! -f "$METADATA_JSON" ]; then
    echo "[]" > "$METADATA_JSON"
fi

# Append JSON log entry
TMP_JSON=$(mktemp)
jq --arg date "$(date --iso-8601=seconds)" \
   --arg file "$ARCHIVE_NAME" \
   --arg size "$FILE_SIZE" \
   --arg sha "$CHECKSUM" \
   '. += [{"timestamp": $date, "file": $file, "size_bytes": $size, "sha256": $sha}]' \
   "$METADATA_JSON" > "$TMP_JSON"

mv "$TMP_JSON" "$METADATA_JSON"

echo "Backup complete. Telemetry appended to $METADATA_JSON"
exit 0
```

### Installation Requirements
This script requires `jq` installed on the host to process JSON updates:
```bash
sudo apt-get install -y jq
```
Execute script:
```bash
sudo ./auto_backup.sh
```

---

## 📝 Assignment: Dynamic Log Rotator Script

### Task Description
Write a script `rotate_app_log.sh` that checks the size of `/var/log/app.log`:
1.  Verify the script runs as root.
2.  If `/var/log/app.log` exceeds 10MB (10,000,000 bytes):
    *   Compress the log: `/var/log/app.log` -> `/var/log/app.log.1.gz`.
    *   Truncate the original file `/var/log/app.log` to 0 bytes without deleting it.
    *   Implement rotation up to 3 files (e.g. `.1.gz`, `.2.gz`, `.3.gz`).
3.  If less than 10MB, log: "Log size within limits. Current size: X bytes."

### Submission Guidelines
Submit your code, prove it executes, and show the stdout logging trace output of the size-checking logic.
