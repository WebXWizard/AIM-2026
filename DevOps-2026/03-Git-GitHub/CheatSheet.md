# 📋 Git & GitHub Revision Notes & Cheat Sheet

A concise quick-reference resource containing daily Git commands, branch operations, and history recovery.

---

## 1. Quick Revision Notes

* **Content-Addressable**: Git references directories and files using 40-character SHA-1 hashes of content, not file paths.
* **Objects**: `Blobs` store file data; `Trees` store directory files lists; `Commits` store trees pointers, author metadata, and parent links.
* **Three Areas**: Working Directory (files on disk) -> Staging Index (git add cache) -> Local Repository (.git database).
* **Golden Rule of Rebase**: Do *not* rebase branches that have been shared or pushed to public remote repositories.
* **Reflog**: Local reference audit tracking all movements of HEAD, enabling recovery of reset commits or deleted branches.

---

## 2. Command Quick Reference

### Daily Workflow
* `git init` - Initialize a new local Git repository.
* `git status` - Show modified, untracked, and staged files.
* `git add .` - Stage all modifications in the current directory.
* `git commit -m "msg"` - Record a local snapshot of staged files.
* `git commit --amend` - Modify the last commit (files or message).

### Branches & Sharing
* `git checkout -b <name>` - Create and switch to a new branch.
* `git branch -d <name>` - Delete a local branch (use `-D` to force delete).
* `git push origin <branch>` - Upload local commits to remote repository.
* `git pull origin <branch>` - Fetch remote modifications and merge them locally.

### History & Recovery
* `git log --oneline --graph --all` - Visual tree timeline of commits.
* `git reset --soft HEAD~1` - Undo last commit, keeping modifications staged.
* `git reset --hard origin/main` - Discard all local files modifications, matching remote state.
* `git revert <commit>` - Create a new commit undoing target changes.
* `git reflog` - List all HEAD movements to recover lost commits.
* `git stash` - Temporarily save changes to a clean index cache.

---

## 3. Summary

Git is the industry-standard version control system for software development. It tracks changes using cryptographic file signatures, enabling developers to manage branches, resolve merge conflicts, and collaborate using pull requests on GitHub.
