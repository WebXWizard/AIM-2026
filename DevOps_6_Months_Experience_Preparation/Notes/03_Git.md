# 🐙 Module 03: Git & Version Control

---

## 1. Concept
Git is a distributed version control system (VCS) that tracks changes in source code files over a timeline, enabling teams to safely collaborate, merge code, audit changes, and roll back deployments. GitHub is a remote hosting service for Git repositories, providing Pull Request workflows, user permissions, and integrations.

---

## 2. Why Companies Use It
* **Collaboration:** Dozens of engineers can work on different parts of a codebase simultaneously using branches without overwriting each other's changes.
* **Traceability & Auditing:** Every code change is linked to a commit, developer, timestamp, and signature.
* **Safe Rollbacks:** Easily revert commits or branches to a previous known stable state if a production issue is discovered.
* **Continuous Integration Engine:** Version control is the source of truth; updates to specific branches trigger automated pipelines.

---

## 3. Real-world Examples
* **PR Workflows:** A developer creates `feature/login-oauth`, pushes changes to GitHub, triggers a pull request, receives review approval, and merges to `develop`.
* **Hotfixing Outages:** Creating a branch from the production release (`main`), committing a patch, and deploying it immediately to resolve a critical bug.

---

## 4. Important Commands
| Command | Purpose | Example |
| :--- | :--- | :--- |
| `git clone` | Download a remote repository to your local system | `git clone https://git.com/repo` |
| `git checkout -b` | Create and switch to a new branch | `git checkout -b feature/cache` |
| `git commit -am` | Stage and commit all tracked changes with message | `git commit -am "fix: db close"` |
| `git push` | Upload local commits to remote repository | `git push origin feature/cache` |
| `git pull` | Fetch and merge changes from remote repository | `git pull origin main` |
| `git merge` | Merge branch changes into active branch | `git merge feature/cache` |
| `git rebase` | Reapply commits on top of another base branch | `git rebase main` |
| `git stash` | Temporarily save uncommitted work to a stack | `git stash` / `git stash pop` |
| `git reset --hard` | Discard commits and clean working directory to commit | `git reset --hard HEAD~1` |
| `git revert` | Create a new commit undoing the changes of a past commit | `git revert <commit-id>` |
| `git log --oneline` | View simplified commit history timeline | `git log --oneline` |
| `git reflog` | View history of local HEAD pointer updates | `git reflog` |

---

## 5. Common Interview Questions
### Q1: What is the difference between `git merge` and `git rebase`?
* **`git merge`** combines histories. It creates a special "merge commit" that ties together both branches, preserving chronological history. It is safe because it does not rewrite past commits.
* **`git rebase`** moves the base of your feature branch commits to the tip of the target branch, rewriting history. It results in a clean, linear commit timeline. However, you should **never** rebase public shared branches because it rewrites history and can cause major synchronization issues for other team members.

### Q2: What is the difference between `git reset` and `git revert`?
* **`git reset`** rewrites branch history. It moves the branch pointer backward to a target commit, discarding subsequent commits (or keeping them unstaged with `--soft`). Avoid using this on remote shared branches.
* **`git revert`** creates a *new* commit that applies the exact opposite changes of a target commit. History is not altered, making it safe for shared public branches.

### Q3: What is a detached HEAD?
* It occurs when you checkout a specific commit hash rather than a named branch. Any commits you make in this state do not belong to any branch.
* **Resolution:** Save your commits by creating a new branch from that commit: `git checkout -b saved-branch-name`.

---

## 6. Scenario-based Questions
### Scenario 1: Git push is rejected. How do you resolve?
1. **Identify Cause:** Read the error message. Common causes include:
   * Remote branch has commits that you do not have locally (out of sync).
   * Direct push to a protected branch (e.g. `main` or `master`) is blocked by repository rules.
2. **Resolution for Out of Sync:**
   * Pull and merge remote changes: `git pull origin <branch>`.
   * Resolve any merge conflicts, commit the merge, and push.
3. **Resolution for Protected Branch:**
   * Push your changes to a new feature branch instead: `git checkout -b feature/work && git push origin feature/work`. Then open a PR.

### Scenario 2: How do you resolve a Merge Conflict?
1. **Trigger:** Git halts merge/rebase when modifications occur on the same line in both branches.
2. **Locate Conflicts:** Run `git status` to find files marked "both modified".
3. **Open Files:** Find conflict markers (`<<<<<<< HEAD`, `=======`, `>>>>>>>`).
4. **Choose Changes:** Edit the file, keep the correct code, and delete the Git markers.
5. **Finalize:** Stage and commit the resolved files: `git add <file> && git commit -m "Resolved conflicts"`.

---

## 7. Troubleshooting Steps
1. **Locate lost commits:** Run `git reflog` to trace all HEAD movements. Find the hash of the lost commit and create a branch: `git checkout -b restore <hash>`.
2. **Undo unstaged local changes:** Discard modifications in a file using `git checkout -- <filename>`.
3. **Check changes history:** Run `git diff` to view modifications before staging.

---

## 8. Hands-on Project: Pre-Commit Hook Configuration
Automate security scanning before commits:
1. Navigate to `.git/hooks/` in your repository.
2. Create a file named `pre-commit` (no extension).
3. Add code to block commits containing files with `password` or `secret` inside them:
   ```bash
   #!/bin/sh
   # Block committing files containing sensitive keywords
   if git diff --cached | grep -Ei "password|secret|aws_key" >/dev/null; then
       echo "[ERROR] Detected potential credentials in code! Commit blocked."
       exit 1
   fi
   exit 0
   ```
4. Make hook executable:
   ```bash
   chmod +x .git/hooks/pre-commit
   ```

---

## 9. Resume Points
* "Configured pre-commit Git hooks to automate local code styling and prevent credential leakage before code commits."
* "Implemented Git repository protection rules, branch strategies, and linear commit histories, improving codebase structure."

---

## 10. Common Mistakes
* **Pushing `.env` files and API credentials:** Storing secrets in code repos. Always list credentials in a `.gitignore` file.
* **Running `git push --force` on shared branches:** Overwrites remote commits, potentially erasing other developers' work. Always use `--force-with-lease` which halts if the remote has commits you haven't fetched.
