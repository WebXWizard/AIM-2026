# 📘 DevOps Interview Bible - Volume 3: Git & GitHub (50 Questions)

> **Domain:** Git Internals, Branching Strategies, Rebase vs Merge, Troubleshooting & GitHub Workflows  
> **Target Audience:** Junior to Lead DevOps / SRE / Cloud Engineers  
> **Contents:** 50 Questions, Commands, Architecture Diagrams & Workflows

---

## 📑 Table of Contents
- [Section 1: Git Architecture & Internal Objects (Q1 - Q10)](#section-1-git-architecture--internal-objects-q1---q10)
- [Section 2: Basic & Intermediate Git Commands (Q11 - Q20)](#section-2-basic--intermediate-git-commands-q11---q20)
- [Section 3: Branching & Merging Strategies (Q21 - Q30)](#section-3-branching--merging-strategies-q21---q30)
- [Section 4: Advanced Git Diagnostics & Troubleshooting (Q31 - Q40)](#section-4-advanced-git-diagnostics--troubleshooting-q31---q40)
- [Section 5: GitHub Enterprise, PRs & Security (Q41 - Q50)](#section-5-github-enterprise-prs--security-q41---q50)

---

## Section 1: Git Architecture & Internal Objects (Q1 - Q10)

### Q1: What is Git and why is it called a Distributed Version Control System (DVCS)?
**Answer:**
Git is a **Distributed Version Control System (DVCS)** created by Linus Torvalds. Unlike centralized systems (SVN), every developer's local machine stores a complete, full-fledged repository clone including complete historical commit data, branches, and tags. Developers can commit, branch, and view logs completely offline.

---

### Q2: Explain the 4 States of files in Git architecture.
**Answer:**

```text
[ Working Directory ] ---> (git add) ---> [ Staging Area / Index ]
                                                  |
                                             (git commit)
                                                  v
[ Remote Repository ] <--- (git push) <--- [ Local Repository (.git) ]
```

1. **Untracked / Modified (Working Directory):** Files edited on local disk but not yet staged.
2. **Staged (Index):** Files marked with `git add` ready to be committed in the next snapshot.
3. **Committed (Local Repo):** Data safely stored in the local `.git` object database.
4. **Pushed (Remote Repo):** Commits synced to GitHub/GitLab.

---

### Q3: What are the 4 main Git Object Types stored in `.git/objects`?
**Answer:**
Git is a content-addressable key-value filesystem stored using SHA-1 / SHA-256 hashes:

1. **Blob (Binary Large Object):** Stores raw file contents (no metadata or filename).
2. **Tree:** Represents a directory structure. Points to blobs (files) and child trees (subdirectories) with filenames and permissions.
3. **Commit:** Stores metadata (Author, Date, Commit Message), pointer to the root **Tree**, and pointer to **Parent Commit(s)**.
4. **Annotated Tag:** Points to a specific commit object with tagger name, date, and GPG signature.

---

### Q4: What is `HEAD` in Git?
**Answer:**
`HEAD` is a reference pointer (`.git/HEAD`) pointing to the currently checked-out commit or branch in your working directory.
* **Normal State:** `HEAD` points to `refs/heads/main`.
* **Detached HEAD State:** `HEAD` points directly to a specific commit hash rather than a named branch.

---

### Q5: What is `.gitignore` and how do you untrack an already committed file?
**Answer:**
`.gitignore` specifies intentionally untracked files to ignore (e.g. `.env`, `node_modules/`, `build/`).

If a file was accidentally committed to Git previously, adding it to `.gitignore` will NOT stop tracking it. You must clear it from the index:
```bash
# Remove file from index while keeping it on local disk
git rm --cached .env
git commit -m "Remove sensitive .env from tracking"
```

---

### Q6: What is `.gitkeep` vs `.gitignore`?
**Answer:**
Git does NOT track empty directories. DevOps engineers place an empty `.gitkeep` file inside an empty directory (e.g. `logs/.gitkeep`) to force Git to track the directory structure in repository.

---

### Q7: What is `git index` / Staging Area under the hood?
**Answer:**
The Staging Area (`.git/index`) is a binary file containing a sorted list of pathnames, file permissions, and SHA-1 object hashes. It acts as a draft buffer to prepare exact commit snapshots.

---

### Q8: What is a Fast-Forward Merge in Git?
**Answer:**
A Fast-Forward merge occurs when the target branch has NO new commits since the feature branch was created. Git simply moves the target branch pointer forward to match the feature branch tip without creating a new merge commit.

---

### Q9: How does Git compute SHA-1 commit hashes?
**Answer:**
A commit hash is calculated by hashing the commit header, tree SHA, parent commit SHA, author name, timestamp, and commit message using SHA-1 algorithm ($40$ hexadecimal characters).

---

### Q10: What is `git gc` (Garbage Collection)?
**Answer:**
`git gc` cleans up unreachable orphan objects, compresses commit histories, and packs loose object files into efficient `.pack` files to shrink `.git` folder size and speed up commands.

---

## Section 2: Basic & Intermediate Git Commands (Q11 - Q20)

### Q11: Explain `git status`, `git log`, and `git diff`.
**Answer:**
```bash
# Show working tree status
git status

# Show clean, one-line graphical commit history
git log --oneline --graph --all --decorate

# Show un-staged changes in working directory
git diff

# Show staged changes ready for commit
git diff --staged
```

---

### Q12: How do you amend the last commit message or add missing files?
**Answer:**
```bash
# Stage missing file
git add config.json

# Amend last commit without creating a new commit entry
git commit --amend --no-edit

# Or amend commit message
git commit --amend -m "Updated production config"
```
*Warning: Do NOT amend commits that have already been pushed to shared public branches!*

---

### Q13: What is `git stash` and how do you use it?
**Answer:**
`git stash` temporarily shelves uncommitted local working changes so you can switch branches cleanly.

```bash
# Save uncommitted changes with descriptive message
git stash save "Work in progress on auth API"

# List stashed changes
git stash list

# Apply latest stash and remove it from list
git stash pop

# Apply specific stash (stash@{1}) keeping it in stash list
git stash apply stash@{1}
```

---

### Q14: How do you undo local uncommitted changes in your working directory?
**Answer:**
```bash
# Undo changes to a single file
git restore server.js

# Discard ALL uncommitted working directory changes
git restore .

# Remove untracked files and directories (-d) forcefully (-f)
git clean -fd
```

---

### Q15: What is the difference between `git fetch` and `git pull`?
**Answer:**
$$\text{git pull} = \text{git fetch} + \text{git merge}$$

* **`git fetch`:** Downloads latest commits, refs, and branches from remote repository into local `.git` without modifying your working directory code. Safe.
* **`git pull`:** Downloads remote changes AND automatically attempts to merge them into your active local working branch. May trigger merge conflicts.

---

### Q16: How do you create and switch branches in a single command?
**Answer:**
```bash
# Modern syntax (Git 2.23+)
git switch -c feature/login-page

# Legacy syntax
git checkout -b feature/login-page
```

---

### Q17: How do you delete local and remote branches?
**Answer:**
```bash
# Safe delete local branch (Fails if unmerged)
git branch -d feature/old-code

# Force delete local branch
git branch -D feature/old-code

# Delete remote branch on GitHub
git push origin --delete feature/old-code
```

---

### Q18: What is `git remote` and how do you update remote URLs?
**Answer:**
```bash
# List remote names and URLs
git remote -v

# Change remote repository origin URL
git remote set-url origin git@github.com:myorg/devops-app.git
```

---

### Q19: What is `git tag` and how do you push tags to GitHub?
**Answer:**
Tags create permanent release markers (e.g. `v1.0.0`) pointing to specific commits.

```bash
# Create annotated release tag with GPG signature / message
git tag -a v1.0.0 -m "Release Version 1.0.0 for Production"

# Push specific tag to GitHub
git push origin v1.0.0

# Push all local tags to GitHub
git push origin --tags
```

---

### Q20: How do you compare code differences between two branches?
**Answer:**
```bash
git diff main..feature/api
```

---

## Section 3: Branching & Merging Strategies (Q21 - Q30)

### Q21: Explain GitFlow vs Trunk-Based Development.
**Answer:**

```text
Trunk-Based:  main ======================================> (Short-lived feature branches < 1 day)
                 \-- feature 1 --/

GitFlow:      main ======================================> (Production Releases)
                \                             /
              develop ==================================> (Long-lived Dev Branch)
                         \-- feature A --/
```

* **Trunk-Based Development (Modern DevOps Standard):** Developers merge small, frequent commits directly into a single `main` branch daily. Requires feature flags and automated CI/CD unit testing. Enables fast shipping.
* **GitFlow:** Complex strategy with multiple long-lived branches (`main`, `develop`, `release/*`, `feature/*`, `hotfix/*`). Suitable for traditional enterprise software with rigid release cycles.

---

### Q22: What is `git merge` vs `git rebase`? When should you use which?
**Answer:**

```text
Merge:   creates a new 3-way Merge Commit (Preserves true historical timeline)
Rebase:  re-applies local commits on top of target branch (Clean linear history)
```

* **`git merge`:** Preserves non-destructive historical commit graph. Creates a merge commit.
* **`git rebase`:** Re-writes commit history by moving your feature branch base onto the tip of `main`. Produces a perfectly clean, linear history.

**Golden Rule of Rebase:** NEVER rebase commits that have been pushed to a shared public branch! Only rebase private feature branches before merging.

---

### Q23: How do you resolve a Merge Conflict step-by-step?
**Answer:**
1. Run `git status` to identify conflicting files.
2. Open conflicting files and locate conflict markers:
   ```text
   <<<<<<< HEAD (Current Change)
   const PORT = 5000;
   =======
   const PORT = 8080;
   >>>>>>> feature/port-change (Incoming Change)
   ```
3. Edit file to keep desired code, remove conflict markers.
4. Stage resolved file: `git add server.js`.
5. Complete merge commit: `git commit -m "Resolved merge conflict in server.js"`.

---

### Q24: What is Interactive Rebase (`git rebase -i`) and how do you squash commits?
**Answer:**
Interactive rebase allows combining (squashing), renaming, or deleting historical commits before merging a PR.

```bash
# Rebase last 4 commits interactively
git rebase -i HEAD~4
```

In the editor, change `pick` to `squash` (or `s`) for commits 2, 3, and 4 to combine them into commit 1.

---

### Q25: What is `git cherry-pick` and when do you use it in production?
**Answer:**
`git cherry-pick <commit-hash>` applies the exact changes from a specific commit on another branch onto your current active branch.

**DevOps Scenario:** A critical bug fix commit was applied on `develop` branch. You need to apply ONLY that specific hotfix to the production `main` branch immediately without merging unreleased features from `develop`.

```bash
git checkout main
git cherry-pick a1b2c3d
git push origin main
```

---

### Q26: What is `git reset`? Compare `--soft`, `--mixed`, and `--hard`.
**Answer:**

| Mode | Modifies HEAD Pointer? | Modifies Staging Area (Index)? | Modifies Working Directory? |
| :--- | :---: | :---: | :---: |
| **`git reset --soft HEAD~1`** | Yes | No (Changes remain Staged) | No |
| **`git reset --mixed HEAD~1`** | Yes | Yes (Changes un-staged) | No |
| **`git reset --hard HEAD~1`** | Yes | Yes | **YES (Destroys local code!)** |

---

### Q27: What is `git revert` vs `git reset`?
**Answer:**
* **`git reset`:** Moves branch pointer backward, rewriting history. Dangerous on shared branches.
* **`git revert <commit-hash>`:** Creates a brand-new commit that applies the exact inverse changes of a targeted commit. Safe for public branches because history is preserved.

---

### Q28: How do you rename a branch locally and remotely?
**Answer:**
```bash
# Rename current local branch to 'main'
git branch -m old-name new-name

# Delete old remote branch
git push origin --delete old-name

# Push new branch name and set tracking
git push -u origin new-name
```

---

### Q29: What is `git merge --no-ff` (No Fast Forward)?
**Answer:**
`git merge --no-ff feature` forces Git to create a dedicated merge commit even if a fast-forward merge was possible, preserving visual history that a feature branch existed.

---

### Q30: How do you view who modified each line of a file (`git blame`)?
**Answer:**
```bash
git blame -L 10,25 server.js
```

---

## Section 4: Advanced Git Diagnostics & Troubleshooting (Q31 - Q40)

### Q31: What is `git reflog` and how does it save your life when you lose code?
**Answer:**
`git reflog` (Reference Log) tracks every single movement of the `HEAD` pointer locally (including deleted commits, hard resets, and rebase actions) for 90 days.

**Recovery Scenario (Accidental `git reset --hard`):**
```bash
# 1. View reflog history to find missing commit hash before reset
git reflog
# Output: a1b2c3d HEAD@{1}: reset: moving to HEAD~1

# 2. Restore missing commit instantly
git reset --hard a1b2c3d
```

---

### Q32: What is `git bisect` and how do you automate bug finding?
**Answer:**
`git bisect` uses a binary search algorithm through commit history to find the exact commit that introduced a bug.

```bash
# 1. Start bisect
git bisect start

# 2. Mark current bad commit
git bisect bad

# 3. Mark last known good commit hash
git bisect good v1.0.0

# Git checks out middle commit automatically. Run automated test script:
git bisect run npm test
```

---

### Q33: What is Git Submodule vs Git Subtree?
**Answer:**
* **Git Submodule:** References a separate external Git repository at a fixed commit hash. Requires `git submodule update --init`.
* **Git Subtree:** Embeds the complete source code of an external repository directly into your repository.

---

### Q34: What is Git Worktree and why is it useful for DevOps?
**Answer:**
`git worktree` allows checking out multiple branches simultaneously in separate local directories without cloning the repository again!

```bash
# Create parallel working directory for hotfix while keeping feature branch open
git worktree add ../hotfix-dir hotfix/fix-db
```

---

### Q35: Real-world Scenario: You committed AWS Access Keys to GitHub. Step-by-step emergency remediation.
**Answer:**
1. **IMMEDIATE:** Revoke and delete the exposed AWS Access Key in AWS IAM Console!
2. Removing the file in a new commit does NOT delete secret from Git history. Use **BFG Repo-Cleaner** or `git filter-repo` to scrub history:
   ```bash
   git filter-repo --invert-paths --path .env
   git push origin main --force
   ```
3. Audit AWS CloudTrail logs for unauthorized API activity.

---

### Q36: What is Git LFS (Large File Storage)?
**Answer:**
Git LFS replaces large binary assets (videos, AI models, ZIP files) inside your repo with tiny pointer files, storing actual binary data on remote LFS servers (S3) to prevent `.git` bloat.

---

### Q37: How do you sign Git commits using GPG or SSH keys?
**Answer:**
```bash
# Enable automatic commit signing
git config --global commit.gpgsign true
git config --global user.signingkey <GPG_KEY_ID>

# Commit with signature
git commit -S -m "Signed secure release commit"
```

---

### Q38: What is `git patch` (`git format-patch` / `git apply`)?
**Answer:**
Exports commits as `.patch` plaintext diff files that can be emailed and applied using `git apply patchfile.patch`.

---

### Q39: How do you fix "Fatal: refusing to merge unrelated histories"?
**Answer:**
```bash
git pull origin main --allow-unrelated-histories
```

---

### Q40: How do you check if a commit is present in a specific branch?
**Answer:**
```bash
git branch --contains <commit-hash>
```

---

## Section 5: GitHub Enterprise, PRs & Security (Q41 - Q50)

### Q41: Explain GitHub Branch Protection Rules best practices.
**Answer:**
Enforce on `main` branch:
1. **Require Pull Request reviews** (Minimum 2 approvals).
2. **Require status checks to pass** (Automated CI unit tests / security scanners must pass before merge).
3. **Require Signed Commits**.
4. **Block Force Pushes (`git push -f`)** and branch deletions.

---

### Q42: What is a GitHub CODEOWNERS file?
**Answer:**
A `.github/CODEOWNERS` file defines individuals or team handles responsible for reviewing code in specific subdirectories:

```text
# DevOps team owns infrastructure code
/terraform/    @myorg/devops-team
/*.service     @myorg/sre-team
```

---

### Q43: What is GitHub Dependabot and secret scanning?
**Answer:**
* **Dependabot:** Scans `package.json`, `requirements.txt`, `pom.xml` for vulnerable dependencies and automatically creates PRs with security updates.
* **Secret Scanning:** Scans commits in real-time for exposed API tokens, AWS keys, or private SSH keys and alerts security teams instantly.

---

### Q44: What is the difference between Forking and Branching in GitHub?
**Answer:**
* **Branching:** Creating a new pointer within the *same* repository. Used by internal team members.
* **Forking:** Creating a personal, independent copy of an *external* repository under your GitHub account. Used for Open Source contributions.

---

### Q45: What is GitHub Webhook? How does it trigger CI/CD pipelines?
**Answer:**
A Webhook is an HTTP POST payload sent by GitHub to a configured URL (e.g. Jenkins / Webhook listener) whenever an event occurs (e.g. `push`, `pull_request_created`).

---

### Q46: Compare Merge PR methods on GitHub: Merge Commit, Squash and Merge, Rebase and Merge.
**Answer:**
* **Create Merge Commit:** Combines all commits from PR branch and adds a 3-way merge commit.
* **Squash and Merge:** Combines all PR commits into **1 single clean commit** on `main`. Best for clean history!
* **Rebase and Merge:** Re-applies individual PR commits line-by-line onto `main`.

---

### Q47: How do you configure SSH Authentication for GitHub?
**Answer:**
```bash
# Generate Ed25519 key
ssh-keygen -t ed25519 -C "user@email.com"

# Copy public key to clipboard and add to GitHub Settings -> SSH Keys
cat ~/.ssh/id_ed25519.pub

# Test connection
ssh -T git@github.com
```

---

### Q48: What is GitHub CLI (`gh`)?
**Answer:**
Official command-line tool to manage GitHub PRs, Issues, and Actions directly from terminal:

```bash
# Create PR from CLI
gh pr create --title "Feature login API" --body "Implements JWT auth"

# Check status of GitHub Actions run
gh run status
```

---

### Q49: How do you enforce conventional commit messages?
**Answer:**
Use Git **commit-msg hooks** or Husky to enforce rules like `feat: add auth API` or `fix: resolve memory leak`.

---

### Q50: How do you sync a forked GitHub repository with upstream main?
**Answer:**
```bash
git remote add upstream git@github.com:original-owner/repo.git
git fetch upstream
git checkout main
git merge upstream/main
git push origin main
```
