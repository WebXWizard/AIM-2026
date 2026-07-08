# 📋 Git & GitHub Cheat Sheet (One-Page Reference)

A collection of essential Git commands for day-to-day repository management, remote sharing, and history rewriting.

---

## 🛠️ Configuration & Setup
* `git config --global user.name "John Doe"` - Sets global username.
* `git config --global user.email "john@example.com"` - Sets global email.
* `git init` - Initializes a new local Git repository in the current folder.
* `git clone <url>` - Downloads an existing remote repository to local storage.

---

## 📝 Daily Workflows
* `git status` - Shows modified files, untracked files, and staged changes.
* `git add <file>` - Stages a file for the next commit.
* `git add .` - Stages all modified and new files.
* `git commit -m "Message"` - Commits staged changes with a descriptive message.
* `git commit -am "Message"` - Stages and commits tracked files in a single step.
* `git push origin <branch>` - Pushes local commits to a remote repository branch.
* `git pull origin <branch>` - Fetches remote changes and merges them into the active local branch.

---

## 🔀 Branching & Merging
* `git branch` - Lists all local branches.
* `git branch -a` - Lists all local and remote branches.
* `git checkout -b <name>` - Creates and checks out a new branch.
* `git switch <name>` - Switches to an existing branch.
* `git merge <branch>` - Merges the target branch into the current active branch.
* `git branch -d <name>` - Deletes a local branch (use `-D` to force delete).
* `git push origin --delete <name>` - Deletes a branch on the remote repository.

---

## 🔄 Undoing Changes & History
* `git reset --soft HEAD~1` - Undoes the last commit, keeping changes staged.
* `git reset --mixed HEAD~1` - Undoes the last commit, keeping changes unstaged (default).
* `git reset --hard HEAD~1` - Undoes the last commit and discards all changes.
* `git checkout -- <file>` - Discards local edits in a file, restoring it to the last commit state.
* `git revert <commit-hash>` - Creates a new commit that undoes the changes of a target commit.
* `git reflog` - Shows a chronological log of all HEAD movements (used to recover lost commits).

---

## 📦 Stashing & Utilities
* `git stash` - Saves modified, untracked changes to a temporary storage stack.
* `git stash list` - Lists all stashed changes.
* `git stash pop` - Applies the latest stashed changes and deletes it from the stack.
* `git cherry-pick <commit-hash>` - Applies a specific commit from another branch to the active branch.
* `git log --oneline --graph --all` - Displays a visual history graph of all branches.
