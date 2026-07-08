# 💻 Git Commands & Configuration Files Deep Dive

This document covers essential Git CLI commands (with syntax, options, and production examples) and explains Git internal configuration files.

---

## 1. Git Configurations & Metadata Files Explained

### A. The Git Configuration File (`.git/config`)

This local configuration file overrides global settings (`~/.gitconfig`) specifically for this repository.

```ini
[core]
	repositoryformatversion = 0
	# Line Explanation: Indicates the layout version of the git repository format. 0 is the standard default.

	filemode = true
	# Line Explanation: Instructs Git to track and record changes to file execution permissions (chmod +x).

	bare = false
	# Line Explanation: Indicates this is a standard working repository containing a working directory, not a bare shared server repository.

[remote "origin"]
	url = https://github.com/WebXWizard/AIM-2026.git
	# Line Explanation: The target remote repository URL where commits are pushed or fetched.

	fetch = +refs/heads/*:refs/remotes/origin/*
	# Line Explanation: Maps remote branches to local tracking branches under refs/remotes/origin/.

[branch "main"]
	remote = origin
	merge = refs/heads/main
	# Line Explanation: Configures local branch "main" to track and merge changes from "main" on the remote "origin".
```

### B. The HEAD Reference File (`.git/HEAD`)

This file contains a text pointer telling Git which branch is active in the working directory.

```text
ref: refs/heads/main
# Line Explanation: HEAD points to the local branch pointer "main". Switching branches updates this reference line.
```

---

## 2. Command Reference Guide

Every command below includes syntax, parameter options, and real production usage notes.

---

### A. Daily Workflow & Staging

#### 1. `git add` (Stage Changes)
* **Syntax**: `git add [options] <paths>`
* **Common Options**:
  * `.`: Stage all modified and new files recursively.
  * `-p`: Interactive staging. Displays hunks of changes and asks if they should be staged individually.
* **Command Example**:
  ```bash
  git add -p app.py
  ```
* **Production Use Case**: Staging only specific bugfix changes while leaving unrelated experiments unstaged.

#### 2. `git commit` (Record Repository Snapshots)
* **Syntax**: `git commit [options]`
* **Common Options**:
  * `-m "message"`: Commit with an inline description.
  * `--amend`: Modify the most recent local commit (amends files or changes commit messages).
* **Command Example**:
  ```bash
  git commit --amend -m "fix: update db configuration credentials"
  ```
* **Production Use Case**: Fixing typos or adding missing config files to the last commit before pushing to remote branches.

---

### B. Branching & Merging

#### 3. `git merge` (Combine Histories)
* **Syntax**: `git merge [options] <branch_name>`
* **Common Options**:
  * `--no-ff`: Force creation of a merge commit even if a Fast-Forward merge is possible.
  * `--abort`: Cancel an active merge conflict state, restoring files to pre-merge states.
* **Command Example**:
  ```bash
  git merge --no-ff feature/login-validation
  ```
* **Production Use Case**: Merging feature branches into `main` to generate a clear merge history point.

#### 4. `git rebase` (Re-play Commit History)
* **Syntax**: `git rebase [options] <target_branch>`
* **Common Options**:
  * `-i <commit-hash>`: Interactive rebase. Allows squashing, editing, reordering, or dropping commits.
* **Command Example**:
  ```bash
  git rebase -i HEAD~3
  ```
* **Production Use Case**: Squashing messy development commits ("wip", "fixed typo") into a single clean commit before submitting a Pull Request.

---

### C. Advanced Recovery

#### 5. `git reset` (Reset Branch Pointer)
* **Syntax**: `git reset [options] <commit>`
* **Common Options**:
  * `--soft`: Moves the pointer to the target commit, keeping modifications staged in index.
  * `--mixed` (default): Moves the pointer, unstages modifications, keeping files on disk.
  * `--hard`: Moves the pointer, clears staging, and discards all modifications on disk (destructive!).
* **Command Example**:
  ```bash
  git reset --hard origin/main
  ```
* **Production Use Case**: Discarding all local experimental changes and aligning your local branch to match the remote server state exactly.

#### 6. `git reflog` (Reference Log of HEAD moves)
* **Syntax**: `git reflog`
* **Command Example**:
  ```bash
  git reflog
  ```
* **Output**:
  ```text
  6d2d955 HEAD@{0}: reset: moving to temp_cleanup
  5452bd2 HEAD@{1}: cherry-pick: Adding Folders and Files
  1e7b004 HEAD@{2}: checkout: moving from main to origin/main
  ```
* **Production Use Case**: Locating the SHA-1 hash of a deleted branch or a lost commit after running a `git reset --hard` disaster, allowing recovery.
