# 💻 Chapter 3 Projects: Git Hooks & History Recovery

This document details a mini project (Secret-Scanning Git Pre-Commit Hook) and an assignment (Git Reflog Recovery).

---

## 🚀 Mini Project: Automated Secret-Scanning Git Pre-Commit Hook

### Objective
Create a local `pre-commit` Git hook that scans staged files for potential secrets (like strings containing `password`, `aws_secret`, or `hooks.slack.com`) and aborts the commit if any are found, protecting your repository from security leaks.

### Script Code (`pre-commit`)
Save this file as `.git/hooks/pre-commit` inside your local repository:

```bash
#!/bin/bash
# ==============================================================================
# Script: pre-commit (Git Hook)
# Description: Scans staged files for sensitive keys before allowing commits.
# ==============================================================================

set -euo pipefail

# Regex patterns to catch credentials
SECRETS_REGEX="(password|aws_secret|slack.com|key|secret|token)"

# Find names of all staged files
STAGED_FILES=$(git diff --cached --name-only --diff-filter=ACM)

for FILE in $STAGED_FILES; do
    # Skip checking binary files or the hook script itself
    if git diff --cached "$FILE" | grep -qE '^Binary files'; then
        continue
    fi

    # Scan the staged diff for secrets matching our regex
    if git diff --cached "$FILE" | grep -E '^\+' | grep -iE "$SECRETS_REGEX" > /dev/null; then
        echo "[ERROR] Commit blocked! Potential credentials/secrets detected in: $FILE" >&2
        echo "Line matched: $(git diff --cached "$FILE" | grep -E '^\+' | grep -iE "$SECRETS_REGEX")" >&2
        echo "Remove the secret or rename the variable before committing." >&2
        exit 1
    fi
done

echo "[SUCCESS] No secrets detected. Committing changes..."
exit 0
```

### Installation & Test Steps

1. **Write and activate the hook**:
   Write the script directly to `.git/hooks/pre-commit` in your repository.
2. **Make the hook executable**:
   ```bash
   chmod +x .git/hooks/pre-commit
   ```
3. **Test blocking a secret**:
   - Create a file `secrets.txt` containing: `slack_webhook = "https://hooks.slack.com/services/T00/B00/X00"`.
   - Stage the file: `git add secrets.txt`.
   - Attempt to commit: `git commit -m "add: config logs"`.
   - *Verify that the commit is aborted, displaying the [ERROR] block message.*

---

## 📝 Assignment: Git Reflog Recovery

### Task Description
Simulate an accidental branch deletion and recover the lost commits using `git reflog`:

1.  Create a branch named `feature/secret-work` and make a commit adding a text file `secret_project.txt`.
2.  Switch back to `main`.
3.  Delete the branch `feature/secret-work` using force delete:
    ```bash
    git branch -D feature/secret-work
    ```
4.  Run `git reflog` to locate the commit hash of the commit made on `feature/secret-work`.
5.  Recreate the branch using the commit hash.

### Submission Guidelines
Submit the list of Git commands executed and paste the `git reflog` command line output showing the recovered commit hash.
