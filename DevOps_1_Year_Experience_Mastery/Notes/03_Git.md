# 🐙 Module 03: Git & GitHub (1-Year Mastery)

---

## 1. Concept Explanation
Git is a distributed version control system (VCS) that tracks changes in source code files, allowing teams of developers to collaborate on a single codebase safely and efficiently. GitHub hosting adds Pull Request workflows, issue tracking, and GitHub Actions (CI/CD).

---

## 2. Architecture
Git manages code modifications across three local states and a remote hosting repository:

```
+-------------------+      +-------------------+      +-------------------+
| Working Directory | ---> |   Staging Index   | ---> | Local Repository  |
| (Modified files)  |      |   (Stage index)   |      |   (Committed)     |
+-------------------+      +-------------------+      +-------------------+
        |                          |                          |
        |  git add                 |  git commit -m           |  git push
        +------------------------->+------------------------->+---------> [Remote]
```

---

## 3. Hands-on Practical
### Key Commands
```bash
git checkout -b feature/cache   # Fork and switch to new branch
git commit -am "feat: db cache" # Stage and commit tracked modifications
git rebase master               # Replay feature commits on top of master
git cherry-pick <commit-hash>   # Apply a specific commit from another branch
git stash && git stash pop      # Shelve and restore local changes
git reflog                      # Track HEAD pointer movements locally
```

---

## 4. Production Scenario
### Incident: "A developer ran `git push --force` on the shared `develop` branch, overwriting others' work."
* **Resolution:**
  1. Have a developer run `git reflog` to identify the commit hash of the branch head before the force push.
  2. Restore the branch locally: `git reset --hard <commit-hash>`.
  3. Push the restored branch safely using `--force-with-lease` to prevent overwriting new remote changes.
  4. Enable **Branch Protection Rules** on GitHub for the `develop` and `main` branches to block direct force pushing.

---

## 5. Interview Preparation
### Q1: What is the difference between `git merge` and `git rebase`?
* `git merge` combines branches by creating a merge commit, preserving chronological history. `git rebase` moves the base of your feature branch to the tip of the target branch, rewriting history to create a clean, linear commit timeline. Never rebase shared remote branches.

### Q2: What is the difference between `git reset` and `git revert`?
* `git reset` moves the branch pointer backward, rewriting history. It should not be used on remote shared branches. `git revert` creates a new commit that undoes the changes of a target commit, preserving history.

---

## 6. Resume Preparation
* **Resume Point:** "Established branch protection policies, Git hooks, and PR approval gates, reducing integration conflicts."
* **Project Idea:** GitHub Actions workflow validating commit message formatting before accepting PRs.

---

## 7. Common Mistakes
* **Committing secrets:** Exposing API keys or database passwords in code repos. Use `.gitignore` and tools like `gitleaks` to prevent leaks.
* **Vague commit messages:** Committing changes with messages like "fixed bug" or "changes." Use semantic commit messages (e.g., `feat: login page`, `fix: database crash`).

---

## 8. DevOps Engineer Perspective
* **Monitoring:** Use tools like `gitleaks` in CI pipelines to scan code commits for hardcoded secrets.
* **Security:** Require PR reviews and status check approvals before code can be merged into production branches.
* **Scalability & HA:** Keep code repositories modular using microservice patterns to avoid massive, monolithic repositories.

---

## 9. Mini Project: Git Hook Credential Scanner
Create `.git/hooks/pre-commit` to prevent committing files containing secrets:
```bash
#!/bin/sh
if git diff --cached | grep -Ei "password|secret|aws_key" >/dev/null; then
    echo "[ERROR] Detected potential credentials in code! Commit blocked."
    exit 1
fi
exit 0
```
Make the hook executable: `chmod +x .git/hooks/pre-commit`.

---

## 10. Cheat Sheet
* `git log --oneline --graph`: Visual commit timeline graph.
* `git reset --hard HEAD~1`: Discard the last local commit and its changes.
* `git checkout -- <file>`: Discard modifications in a file.
