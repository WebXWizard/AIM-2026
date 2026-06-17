# 🐙 Module 02: Git & GitHub

---

## 1. What is it?
Git is a distributed version control system (VCS) that tracks changes in source code files over time, allowing multiple developers to collaborate on a single codebase safely and efficiently. GitHub is a web-based hosting platform for Git repositories that integrates pull requests, issues, projects, and CI/CD pipelines.

---

## 2. Why is it used?
* **Decentralization:** Every developer has a complete copy of the code history on their local machine.
* **Safety & Version Tracking:** Every edit is recorded in a commit cryptographically signed (SHA-1 hash).
* **Parallel Workflows:** Teams can work on separate isolated features using branches.
* **Collaboration & Code Review:** Pull Requests (PRs) facilitate code inspection and approvals before changes are merged.
* **Integration Trigger:** Serves as the origin of all CI/CD pipelines (GitOps).

---

## 3. Real-world Examples
* **Feature Branches:** A team of 5 developers creating branches like `feature/billing-api` and merging them via PR reviews to the `develop` branch.
* **Hotfixing production:** Instantly branching from `main`, committing a patch for a security vulnerability, testing it, and merging it to production.
* **CI/CD Triggers:** Merging code into the `main` branch sends an automatic webhook event to Jenkins, starting a build pipeline.

---

## 4. Important Commands
| Command | Class | Description | Example |
| :--- | :--- | :--- | :--- |
| `git init` | Setup | Initialize a new local Git repository | `git init` |
| `git clone` | Setup | Clone an existing repository from a remote | `git clone https://git.com/r.git` |
| `git checkout -b` | Branching | Create and switch to a new branch | `git checkout -b feature/jwt-auth` |
| `git add` | Staging | Add file changes to the staging index | `git add app.py` |
| `git commit -m` | Committing | Commit staged changes to local history | `git commit -m "feat: add oauth2"` |
| `git push` | Remote | Upload local commits to remote repository | `git push origin feature/auth` |
| `git pull` | Remote | Fetch and merge changes from remote | `git pull origin main` |
| `git merge` | Integration | Merge a branch into the active branch | `git merge feature/auth` |
| `git rebase` | Integration | Reapply commits on top of another base | `git rebase main` |
| `git stash` | Management | Temporarily shelve uncommitted local changes | `git stash` / `git stash pop` |
| `git revert` | Rollback | Safe rollback; creates a new commit undoing a past one | `git revert <commit-id>` |
| `git reset --hard` | Rollback | Reset HEAD and working directory to a commit (destructive) | `git reset --hard <commit-id>` |

---

## 5. Interview Questions
### Q1: What is the difference between `git reset` and `git revert`?
* **`git reset`** rewrites history by moving the branch pointer back to a specific commit. `--hard` discards local changes; `--soft` keeps them in staging. It should **never** be used on shared remote branches because it rewrites commit history.
* **`git revert`** creates a new commit that applies the exact opposite changes of a specified commit, leaving previous history intact. It is safe for shared public/remote branches.

### Q2: What is a detached HEAD, and how do you resolve it?
* It occurs when Git points directly to a commit hash instead of a local branch reference. Any commits made in this state are orphan commits and will be garbage-collected when you switch branches.
* **Resolution**: Create a new branch from that commit to save your work:
  ```bash
  git checkout -b feature/saved-work
  ```

### Q3: What is the purpose of `git stash`?
* It takes your uncommitted modifications (staged and unstaged changes), saves them in a local stack, and clean-resets the working directory to match the HEAD commit. This allows you to quickly switch branches to work on something else and restore your work later using `git stash pop`.

---

## 6. Hands-on Lab: Merging and Conflicts
1. Initialize a test repo and commit a file:
   ```bash
   git init git-demo && cd git-demo
   echo "Original Line" > config.json
   git add config.json && git commit -m "initial commit"
   ```
2. Create `feature-a` branch and modify:
   ```bash
   git checkout -b feature-a
   echo "A modifies this configuration" > config.json
   git commit -am "modify config in A"
   ```
3. Return to `master`, modify the same line:
   ```bash
   git checkout master
   echo "Master modifies this configuration" > config.json
   git commit -am "modify config in master"
   ```
4. Trigger the conflict:
   ```bash
   git merge feature-a
   # Conflict! config.json needs manual resolution.
   ```
5. Resolve: Open `config.json`, decide which line to keep, delete conflict markers, stage, and commit:
   ```bash
   git add config.json
   git commit -m "Merge branch feature-a and resolve conflict"
   ```

---

## 7. Common Mistakes
* **Exposing Secrets in Git:** Committing `.env` files, SSH keys, or AWS tokens. Always maintain a robust `.gitignore` file and scan using `trivy` or `gitleaks`.
* **Force-Pushing to Main (`git push -f`):** Force pushing overwrites commits on the remote server, potentially erasing work pushed by other team members.

---

## 8. Troubleshooting: Undoing a Hard Reset
If you accidentally ran `git reset --hard` and lost commits:
1. Run `git reflog` to see a history of all actions, including HEAD shifts.
2. Locate the commit hash right before the bad reset.
3. Reset back to that safe commit:
   ```bash
   git reset --hard <commit-hash-from-reflog>
   ```

---

## 9. Mini Project: Branch Protection and Git Flow Setup
1. Create a repository on GitHub.
2. Add Branch Protection Rules for `main` and `develop`:
   * Require Pull Requests before merging.
   * Require linear history (optional).
   * Require review approvals.
3. Test locally by attempting to push directly to `main` (it should fail). Create a feature branch, push, and open a Pull Request to merge.

---

## 10. Resume Points
* "Configured enterprise Git branching strategies (Git Flow) and repository policies, improving build stability and codebase auditing."
* "Integrated pre-commit scripts and validation scans to prevent hardcoded secret leaks in source code repos."
