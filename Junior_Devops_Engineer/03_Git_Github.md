# DevOps Master Curriculum: Module 03 - Git & GitHub

This module provides a production-grade, deep-dive guide to Git and GitHub for aspiring platform and DevOps engineers, structured according to SRE mentoring guidelines.

---

## 1. Beginner Fundamentals

### What is it?
Git is an open-source, distributed version control system (DVCS) designed to track changes in source code files over time. GitHub is a cloud-based hosting platform built around Git that provides collaboration tools, pull request workflows, access control, and automation (GitHub Actions).

### Why is it used?
In modern software engineering, code changes constantly. Without a version control system, multiple developers editing the same codebase would overwrite each other's changes. Git allows teams to work on features in parallel, track who made what change and when, and roll back code to previous versions instantly.

### What problem does it solve?
1. **Code Overwrites**: Prevents collision between developers modifying the same files.
2. **Loss of History**: Records a permanent log of all historical changes.
3. **Monolithic Coding**: Allows code containment via branches, separating unstable work from production code.

### Real-World Analogy
Think of Git as a video game save-point system. The **Working Directory** is the game environment you are playing in. The **Staging Area** is the screen where you select which inventory items you want to keep. The **Commit** is the actual save slot on your memory card. If your character dies or you make a bad decision, you can reload the game from the last save-point (restore a commit). **GitHub** is the cloud network where you upload your save files so your friends can download them and play co-op.

### Basic Architecture

```text
  [ Local Machine ]                                                [ Remote Server ]
 ┌────────────────────────────────────────────────────────┐       ┌─────────────────┐
 │                                                        │       │                 │
 │  Working Directory ──(git add)──► Staging Area         │       │                 │
 │         │                               │              │       │                 │
 │         │ (edit code)                   │ (git commit) │       │                 │
 │         ▼                               ▼              │       │   GitHub/GitLab │
 │  Uncommitted Files               Local Repository ─────┼──────►│   Remote Repo   │
 │                                                        │ (push)│                 │
 │  Remote Tracking ◄─────────────────────────────────────┼───────┤                 │
 │  Branches                                       (fetch)│       │                 │
 └────────────────────────────────────────────────────────┘       └─────────────────┘
```

---

## 2. Internal Working

### Git Object Types
Inside the `.git/objects/` database, Git stores all code history using four basic object types, each identified by a unique 40-character SHA-1 hash (derived from their content):
1. **Blob**: Stores raw file contents (no filenames, metadata, or directories).
2. **Tree**: Represents directories. It links filenames and permissions to their corresponding blob or child tree hashes.
3. **Commit**: References a specific top-level Tree hash, the parent commit hash(es), author info, committer info, and the commit message.
4. **Tag**: Points to a specific commit hash, providing a friendly name (e.g., `v1.0.0`) and metadata.

```text
                   ┌─────────────────┐
                   │  Commit Object  │
                   │  - Message      │
                   │  - Author/Date  │
                   │  - Tree Hash ───┼────────┐
                   └─────────────────┘        ▼
                                     ┌─────────────────┐
                                     │   Tree Object   │
                                     │   - main.py ────┼────────┐
                                     │   - src/ ───────┼──┐     │
                                     └─────────────────┘  │     ▼
                                                          │  ┌───────────────┐
                                                          │  │  Blob Object  │
                                                          │  │  (main code)  │
                                                          ▼  └───────────────┘
                                                 ┌─────────────────┐
                                                 │   Tree Object   │
                                                 │   - helper.py ──┼────► [ Blob ]
                                                 └─────────────────┘
```

### Commit Directed Acyclic Graph (DAG)
Git tracks history as a Directed Acyclic Graph (DAG), where each node is a commit pointing backwards to its parent(s). A branch in Git is simply a lightweight, mutable pointer to a specific commit hash. The `HEAD` pointer designates your current active checkout branch or commit.

### File State Lifecycle
Files inside a Git repository traverse four states:
* **Untracked**: New files not yet added to the Git index.
* **Modified**: Tracked files that have been changed but not staged.
* **Staged**: Modified files flagged in the index, ready to be included in the next commit.
* **Committed**: Changes recorded in the local `.git/` database.

### Internal Request Flows
* **`git add`**: Copies file contents from the Working Directory to the `.git/` objects directory as a Blob, then registers the filepath and blob SHA-1 hash in the Staging index file.
* **`git commit`**: Creates a Tree object representing the current Staging index, and writes a Commit object pointing to that Tree and the parent commit. It then moves the active branch pointer to this new commit hash.
* **`git push`**: Compares the local branch commits against the remote ref, packs the missing Git objects, uploads them to the remote server, and updates the remote branch pointer.
* **`git pull`**: Performs a `git fetch` (downloads remote objects and updates remote tracking branches like `origin/main`), followed by a `git merge` (joins remote changes into the current checked-out branch).

---

## 3. Production Usage

### Branching Architectures
DevOps teams utilize specific branching strategies depending on deployment frequency:

```text
1. TRUNK-BASED DEVELOPMENT (Recommended for CI/CD)
   main  ──────────────────────────────────────────────────────────► (Deployable)
          └─ feature/A ─► [PR] ──┘    └─ feature/B ─► [PR] ──┘

2. GITFLOW WORKFLOW (Recommended for Scheduled Releases)
   main     ─────────────────────── v1.0 ────────────────────────► (Production)
              ▲                             ▲
   develop  ──┴───[Feature branches]────────┴───[Release branches]► (Integration)
```

* **Trunk-Based Development**: Developers work in short-lived feature branches (`1-2 days`) and merge directly into `main`. CI/CD pipelines run on every commit to keep the trunk deployable. This minimizes integration pain.
* **GitFlow**: Uses separate persistent branches for `develop` and `main`, with temporary branches for features, hotfixes, and releases. Highly structured, but introduces significant merge debt.

### Scaling Git in Monorepos
For enterprise monorepos containing gigabytes of code, Git can become slow:
* **Git LFS (Large File Storage)**: Replaces large binary assets (images, zip files) with tiny pointer files in the repo, downloading the actual asset on checkout to avoid bloated commit graphs.
* **Sparse Checkouts**: Tells Git to only download specific directories of a repository instead of checkout out all folders.
* **Shallow Clones**: In automated pipelines, run `git clone --depth 1` to only download the latest commit snapshot, reducing CI clone durations.

---

## 4. Hands-On Labs

### Beginner Lab: Local Repository Lifecycle
Set up a repository, track changes, and perform basic branch merges.

1. **Initialize and configure local repo**:
   ```bash
   git init my-project
   cd my-project
   git config user.name "Junior SRE"
   git config user.email "sre@company.com"
   ```
2. **Create and stage a file**:
   ```bash
   echo "# Product API" > README.md
   git status
   git add README.md
   ```
3. **Commit changes**:
   ```bash
   git commit -m "docs: initialize readme file"
   ```
4. **Create a branch and merge**:
   ```bash
   git checkout -b feature/auth
   echo "auth_token = ''" > auth.py
   git add auth.py
   git commit -m "feat: add template authentication modules"
   
   # Return to main and merge (Fast-Forward)
   git checkout main
   git merge feature/auth
   ```

### Intermediate Lab: Conflict Resolution & Interactive Rebase
1. **Simulate a Merge Conflict**:
   ```bash
   # Create a file on main
   echo "Initial line" > config.txt
   git add config.txt && git commit -m "init config"
   
   # Create a branch and modify config.txt
   git checkout -b feature/conf1
   echo "Line changed in conf1" > config.txt
   git add config.txt && git commit -m "conf1 edit"
   
   # Return to main and modify the same line
   git checkout main
   echo "Line changed in main" > config.txt
   git add config.txt && git commit -m "main edit"
   
   # Attempt merge
   git merge feature/conf1
   # Git prints: CONFLICT (content): Merge conflict in config.txt
   ```
2. **Resolve Conflict**:
   Open `config.txt` and resolve the markers:
   ```text
   <<<<<<< HEAD
   Line changed in main
   =======
   Line changed in conf1
   >>>>>>> feature/conf1
   ```
   Edit to the desired final output:
   ```text
   Line changed in main and conf1 unified
   ```
   Complete the merge:
   ```bash
   git add config.txt
   git merge --continue
   ```
3. **Interactive Rebase (Squashing commits)**:
   Combine 3 minor commits into a single descriptive commit:
   ```bash
   git rebase -i HEAD~3
   # In the editor, change "pick" to "squash" (or "s") for the 2nd and 3rd commits:
   # pick d1234ef commit 1
   # s e56789f commit 2
   # s f01234a commit 3
   # Save and exit to combine messages.
   ```

### Advanced Lab: Disaster Recovery & Hooks Automation
1. **Recover deleted commits using Reflog**:
   ```bash
   # Simulate a mistake
   git reset --hard HEAD~1
   # The commit appears lost. Check the local reference history:
   git reflog
   
   # Locate the hash prior to the reset (e.g., HEAD@{1})
   git reset --hard HEAD@{1}
   # Commit recovered successfully.
   ```
2. **Automate linting with Git Hooks**:
   Create a local pre-commit hook that prevents committing credentials:
   Create file `.git/hooks/pre-commit`:
   ```bash
   #!/bin/bash
   # pre-commit - Prevent credentials commits
   
   # Scan staged files for secret patterns
   if git diff --cached | grep -E -i "password|api_key|private_key|token" > /dev/null; then
       echo "❌ ERROR: Secrets detected in staged changes! Commit aborted."
       exit 1
   fi
   ```
   Make it executable:
   ```bash
   chmod +x .git/hooks/pre-commit
   ```

---

## 5. DevOps Perspective

### Integration with CI/CD
GitHub triggers CI/CD pipelines (like GitHub Actions) on event payloads (`push`, `pull_request`, `tag`). Pipelines fetch the source files, check out the specific commit SHA, and execute compile jobs.

### Integration with Docker
DevOps engineers tie container tagging policies directly to Git commits to guarantee auditability:
```bash
# Extract the short Git commit SHA
GIT_COMMIT_SHA=$(git rev-parse --short HEAD)

# Build and tag the Docker image with the hash
docker build -t container-registry.com/app:${GIT_COMMIT_SHA} .
```

### Integration with Kubernetes (GitOps)
Git acts as the absolute single source of truth for cluster state. Continuous Delivery tools like **ArgoCD** monitor Git repos containing Kubernetes YAML files. If the cluster state drifts from the state defined in Git, ArgoCD automatically syncs (applies) the Git configuration changes to the cluster.

---

## 6. Troubleshooting

### Real-World Incident: Leaked Secret Key to Public Git History
* **Symptom**: Cloud security scans alert that a production AWS Access Key has been committed to a GitHub repository. Merely deleting the file in a new commit does not remove the secret from the historical commit logs.
* **Root Cause**: A developer forgot to update `.gitignore` and committed an active `.env` file containing secrets.
* **Recovery & Debugging Steps**:
  1. Revoke the leaked cloud access key credentials immediately.
  2. Install `git-filter-repo` (safer than old `git filter-branch`) or use `BFG Repo-Cleaner`.
  3. Purge the secret from history:
     ```bash
     git filter-repo --path-match .env --invert-paths
     ```
  4. Force push the cleaned repository back to GitHub:
     ```bash
     git push origin --force --all
     ```

### Triage Commands Cheat Sheet
* `git log --graph --oneline --all`: Visualize the commit DAG and branch paths.
* `git status --ignored`: List all ignored files in the working directory.
* `git fsck`: Check the database directory for corrupt or disconnected objects.
* `git checkout -- <file>`: Discard local changes in a specific file.
* `git reset --soft HEAD~1`: Undo the last local commit but keep staged modifications intact.

---

## 7. Best Practices

* **Write Atomic Commits**: Keep commits small and focused on a single change. Do not bundle refactoring, bug fixes, and configuration changes into a single commit.
* **Descriptive Commit Messages**: Follow conventional commits naming structures (e.g. `feat: add api key auth` or `fix: handle null values`).
* **Enforce Branch Protection**: Protect the `main` branch. Require pull request reviews, pass status checks (CI tests), and explicitly disable force pushing.
* **Keep `.gitignore` updated**: Ensure logs, builds, database exports, and credential files are registered before initial commits.

---

## 8. Security

### Secrets Scanners
To prevent human error, implement automated scanning tools:
* **TruffleHog**: Scans the git repository history and commits recursively for API keys and secrets.
* **GitHub Secret Scanning**: A built-in service that scans public and private repositories for known token patterns and alerts administrators.

### Hardening Branch Protection Configurations
Example of a YAML definition of GitHub Branch Protection Rules (simulated policy):
```yaml
# branch-protection-policy.yml
pattern: "main"
rules:
  required_status_checks:
    strict: true
    contexts:
      - "build-and-test-pipeline"
  required_approving_review_count: 1
  dismiss_stale_reviews: true
  require_code_owner_reviews: true
  enforce_admins: true
  allows_force_pushes: false
  allows_deletions: false
```

---

## 9. Interview Preparation

### Beginner Questions (10)

1. **What is the difference between Git and GitHub?**
   - *Answer*: Git is the local version control software tool. GitHub is a remote web hosting platform that hosts Git repositories online and provides collaboration tools.
   - *Follow-up*: Name two alternatives to GitHub. (Answer: GitLab, Bitbucket).

2. **What does `git status` do?**
   - *Answer*: Displays the state of the working directory and staging index, listing which files are modified, staged, or untracked.
   - *Follow-up*: How do you check differences in modifications? (Answer: `git diff`).

3. **What is the staging area in Git?**
   - *Answer*: A buffer space (the index) where modifications are gathered and indexed before being committed to history.
   - *Follow-up*: Which command adds files to the staging area? (Answer: `git add`).

4. **What is the difference between `git clone` and `git fork`?**
   - *Answer*: `git clone` copies a remote repository to your local machine. `git fork` is a GitHub action that creates a duplicate copy of a repository under your own GitHub account.
   - *Follow-up*: How do you contribute changes back after forking? (Answer: Open a Pull Request).

5. **What is a branch in Git?**
   - *Answer*: A branch is a lightweight pointer that references a specific commit hash.
   - *Follow-up*: What happens to files on disk when you switch branches? (Answer: Git updates files in the working directory to match the target branch commit state).

6. **What is the difference between `git pull` and `git fetch`?**
   - *Answer*: `git fetch` downloads remote objects and updates tracking branches without changing local code. `git pull` fetches remote updates and immediately merges them into your current local branch.
   - *Follow-up*: Why is `git fetch` safer? (Answer: It lets you inspect changes before modifying your local files).

7. **How do you discard local unstaged changes?**
   - *Answer*: Run `git checkout -- <filename>` (older syntax) or `git restore <filename>` (newer syntax).
   - *Follow-up*: How do you discard all unstaged changes in the directory? (Answer: `git restore .`).

8. **What is the purpose of the `.gitignore` file?**
   - *Answer*: It lists file patterns, folders, and extensions that Git should completely ignore and not track.
   - *Follow-up*: Does editing `.gitignore` automatically untrack files that were already committed? (Answer: No, you must remove them using `git rm --cached`).

9. **What does `git commit -m` accomplish?**
   - *Answer*: Saves the staged changes as a new commit in the database, with a message flag specifying the changes.
   - *Follow-up*: What happens if you run `git commit` without the `-m` flag? (Answer: Git opens the default terminal text editor, e.g., Vim, prompting you to write a message).

10. **What is a Merge Conflict?**
    - *Answer*: A conflict that occurs when Git tries to merge two branches that modified the exact same lines of code in a file, preventing automatic resolution.
    - *Follow-up*: How do you abort a merge conflict mid-way? (Answer: `git merge --abort`).

### Intermediate Questions (10)

11. **Explain the difference between `git merge` and `git rebase`.**
    - *Answer*: `git merge` joins the history of two branches by creating a new "merge commit," preserving the original timeline. `git rebase` moves the base commit of your current branch onto the target branch tip, rewriting history for a clean, linear timeline.
    - *Follow-up*: When should you avoid using rebase? (Answer: On public shared branches, as it rewrites commit hashes and breaks history for others).

12. **What is `git stash` and when do you use it?**
    - *Answer*: It temporarily shelves (stashes) uncommitted modifications, leaving a clean working directory so you can switch branches quickly without committing incomplete work.
    - *Follow-up*: How do you restore and delete a stash? (Answer: `git stash pop`).

13. **What is the difference between `git reset` and `git revert`?**
    - *Answer*: `git reset` alters history by moving the branch pointer backwards (removing commits). `git revert` creates a new commit that applies the exact opposite changes of a target commit, preserving history safely.
    - *Follow-up*: Which one is preferred for public branches? (Answer: `git revert`, because it does not overwrite history).

14. **What is a "Detached HEAD" state?**
    - *Answer*: A state that occurs when `HEAD` points directly to a specific commit hash rather than a local branch pointer.
    - *Follow-up*: How do you save changes made in this state? (Answer: Create a new branch immediately using `git switch -c new-branch-name`).

15. **Explain the difference between soft, mixed, and hard resets.**
    - *Answer*:
      * `--soft`: Moves the HEAD pointer; keeps changes staged.
      * `--mixed` (default): Moves HEAD and unstages changes; keeps files in the working directory.
      * `--hard`: Moves HEAD, unstages changes, and discards all modifications in the working directory.
    - *Follow-up*: Can you recover files after a `reset --hard`? (Answer: Yes, using `git reflog` to locate the old commit, provided it was previously committed).

16. **What is `git reflog`?**
   - *Answer*: A local system log that records every movement of the HEAD pointer and branch refs, tracking checkouts, resets, and commits.
   - *Follow-up*: Does the remote repository store reflog history? (Answer: No, it is strictly local to your machine).

17. **What is a "Three-Way Merge"?**
    - *Answer*: A merge technique used when two branches have diverged. Git uses a common ancestor commit and the two branch tips to create a unified merge commit.
    - *Follow-up*: How does this differ from a Fast-Forward merge? (Answer: Fast-Forward simply moves the branch pointer forward because there is no divergence in history).

18. **What does `git cherry-pick <commit-hash>` do?**
    - *Answer*: Copies a specific commit from one branch and applies it as a new commit on your current checked-out branch.
    - *Follow-up*: What happens if cherry-picking encounters conflict? (Answer: You resolve conflicts and run `git cherry-pick --continue`).

19. **How do you configure Git to use SSH instead of HTTPS for remotes?**
    - *Answer*: Set remote URLs to SSH format:
      `git remote set-url origin git@github.com:user/repo.git`
    - *Follow-up*: What is the default port for SSH Git connections? (Answer: Port 22).

20. **What is the difference between `git clean -n` and `git clean -f`?**
    - *Answer*: `git clean -n` performs a dry-run showing which untracked files will be deleted. `git clean -f` actually deletes those untracked files permanently.
    - *Follow-up*: How do you clean untracked directories as well? (Answer: Add the `-d` flag: `git clean -fd`).

### Advanced Questions (21-30)

21. **How does Git store data internally? What is the index?**
    - *Answer*: Git uses content-addressable storage inside `.git/objects/`. The index (or staging area) is a binary format file at `.git/index` that tracks working directory file paths and their staged object hashes.
    - *Follow-up*: How does Git optimize storage for similar files? (Answer: Via packfiles, which compress objects using delta-compression).

22. **Explain the Git garbage collection (`git gc`) process.**
    - *Answer*: It optimizes the database by compressing loose object files into packfiles and removing unreachable commits (orphaned commits not referenced by any branch or tag).
    - *Follow-up*: How often does Git run this automatically? (Answer: During common commands like `git pull` or `git commit` if object thresholds are crossed).

23. **What is Git's merge base, and how do you find it?**
    - *Answer*: The merge base is the best common ancestor commit between two branches. You find it running `git merge-base branch-A branch-B`.
    - *Follow-up*: Why is this useful for debugging? (Answer: It helps pinpoint where branches diverged).

24. **Explain how `git bisect` works.**
    - *Answer*: A binary search tool used to find the specific commit that introduced a bug. You mark a "bad" commit and a "good" commit, and Git checks out intermediate commits for validation.
    - *Follow-up*: Can you automate `git bisect`? (Answer: Yes, by passing a test script: `git bisect run ./test.sh`).

25. **What are Git Hooks, and where are they stored?**
    - *Answer*: Scripts that run automatically on specific lifecycle events (e.g., `pre-commit`, `post-merge`). They are stored in `.git/hooks/`.
    - *Follow-up*: Are Git hooks shared when push/cloned? (Answer: No. To share hooks, you must use tools like `husky` or configure a custom hooks path via `git config core.hooksPath`).

26. **What is a "Detached HEAD" under the hood?**
    - *Answer*: Under the hood, `.git/HEAD` normally contains a reference string (e.g., `ref: refs/heads/main`). In detached HEAD state, it directly contains the 40-character SHA-1 hash of a commit instead of a reference.
    - *Follow-up*: How do you check where HEAD points? (Answer: `cat .git/HEAD`).

27. **What is a "Squash and Merge"?**
    - *Answer*: A GitHub merge option that takes all commits from a pull request, combines (squashes) them into a single commit, and adds it to the target branch.
    - *Follow-up*: What are its pros and cons? (Answer: Pro: Keeps target branch history clean. Con: Loses granular commit history of feature development).

28. **How does Git track file renames?**
    - *Answer*: Git does not store rename metadata. It deduces renames dynamically during operations by comparing file content similarity scores between deleted and added paths.
    - *Follow-up*: What is the default similarity threshold? (Answer: Usually 50% match).

29. **What is the difference between `git merge --no-ff` and standard merges?**
    - *Answer*: `--no-ff` forces Git to create a merge commit even if a Fast-Forward merge is possible. This preserves the branch's historical boundary context.
    - *Follow-up*: Why is this useful in production? (Answer: It groupings all commits belonging to a single feature feature branch under one merge node).

30. **Explain dynamic configuration overrides in Git.**
    - *Answer*: You can override config settings on-the-fly when running commands using the `-c` flag (e.g., `git -c user.email="alt@mail.com" commit`).
    - *Follow-up*: What is the configuration evaluation order? (Answer: System config, Global user config, Local repository config, Command-line overrides).

### Scenario-Based Questions (31-40)

31. **You ran a hard reset and lost local work. How do you recover?**
    - *Answer*: Run `git reflog` to locate the commit hash before the reset, then reset back to that commit: `git reset --hard <hash>`.
    - *Follow-up*: What if the changes were never committed? (Answer: Uncommitted modifications are lost permanently on hard reset).

32. **A push is rejected with "non-fast-forward" updates. How do you resolve this?**
    - *Answer*: The remote repository has commits that your local repository lacks. Fetch changes, rebase or merge them, and then push again.
    - *Follow-up*: Is force-pushing a good fix here? (Answer: Only if you are the sole developer on a feature branch; never do this on public trunks).

33. **How do you configure Git to ignore files that have already been committed?**
    - *Answer*: Add the file to `.gitignore`, then remove it from the staging index: `git rm --cached <file>`.
    - *Follow-up*: Does this delete the file locally? (Answer: No, it remains in the working directory but is no longer tracked).

34. **You committed changes but realized you forgot to include a file. How do you add it to the same commit?**
    - *Answer*: Stage the file and amend the commit:
      ```bash
      git add file.txt
      git commit --amend --no-edit
      ```
    - *Follow-up*: Can you amend a commit that has already been pushed? (Answer: Yes, but you must force-push to update the remote reference).

35. **Your pipeline fails because of a submodule checkout error. How do you fix it?**
    - *Answer*: The submodule reference in the main repo is pointing to a commit hash that does not exist in the submodule's remote repository.
    - *Fix*: Go to the submodule directory, pull updates, commit the new pointer in the parent repository, and push.

36. **How do you find which developer deleted a specific line of code?**
    - *Answer*: Use `git blame -L <start>,<end> <filename>` to check authorship line-by-line, or use `git log -S "deleted string"` to find the commit that deleted the text.
    - *Follow-up*: What is the `-S` flag called? (Answer: The pickaxe search).

37. **A merge conflict occurs in a binary file. How do you resolve it?**
    - *Answer*: You cannot merge binary modifications line-by-line. You must choose either your version or their version.
    - *Fix*: Use `git checkout --ours <file>` (keeps your branch version) or `git checkout --theirs <file>` (keeps incoming version).

38. **How do you check out a branch from a remote repository that doesn't exist locally?**
    - *Answer*: Run `git fetch`, then run `git checkout <branch-name>`. Git automatically creates a local tracking branch linked to the remote.
    - *Follow-up*: How do you check remote branch mappings? (Answer: `git branch -a`).

39. **Your commit log is cluttered with test commits. How do you clean it up before a PR merge?**
    - *Answer*: Run an interactive rebase against the branch origin:
      `git rebase -i main`
      And squash intermediate test commits into one target feature commit.

40. **How do you restore a single file from another branch without changing branches?**
    - *Answer*: Run `git checkout <branch-name> -- <filepath>` or `git restore --source=<branch-name> <filepath>`.

### Real Production Questions (41-50)

41. **How do you authenticate a CI/CD pipeline to push tags back to GitHub?**
    - *Answer*: Use GitHub secrets to store a Personal Access Token (PAT) or deploy keys with write permissions, and load them in the workflow environment.

42. **What happens if two developers force-push to the same branch simultaneously?**
    - *Answer*: The last push wins, overwriting the first developer's commits. To prevent this, use `git push --force-with-lease` which aborts if remote refs have updated since your last fetch.

43. **How do you debug an SSL certificate error during a git clone?**
    - *Answer*: Disable SSL validation temporarily:
      `git -c http.sslVerify=false clone <url>`
      *Note*: Fix the underlying system certificate store for permanent security.

44. **How do you migrate a repository from Bitbucket to GitHub with all history?**
    - *Answer*: Mirror clone the repository and push to the new remote destination:
      ```bash
      git clone --mirror <bitbucket-url>
      cd repo.git
      git remote set-url origin <github-url>
      git push --mirror
      ```

45. **What is a detached HEAD state, and why is it dangerous in CI/CD?**
    - *Answer*: Sockets are detached. In CI/CD, if you run build scripts that write files and commit them, they will not belong to any branch and will be lost on container exit unless pushed to a branch reference explicitly.

46. **How do you test a pull request locally before merging?**
    - *Answer*: Fetch the pull request ref branch:
      `git fetch origin pull/<PR_ID>/head:pr-branch-local`
      `git checkout pr-branch-local`

47. **What is the purpose of GPG signing in GitHub?**
   - *Answer*: Cryptographically signs commits using a private key, verifying the committer's identity and adding a "Verified" badge on GitHub.

48. **How does Git handle file permissions?**
    - *Answer*: Git only tracks the executable bit (`0755` vs `0644`). Other permissions are ignored.

49. **How do you configure a repository to run automatic checks before pull requests can be merged?**
    - *Answer*: Set up GitHub branch protection rules for the target branch, requiring status checks (e.g., GitHub Actions workflows) to pass before merge.

50. **How do you download only a specific branch to save disk space?**
    - *Answer*: Run `git clone --single-branch --branch <name> <url>`.

---

## 10. Real-World Scenarios

### 1. Accidentally Committed API Keys
1. Revoke the key immediately to stop abuse.
2. Use `trufflehog` or `git-filter-repo` to clean history.
3. Install `git-filter-repo` via pip: `pip install git-filter-repo`.
4. Run: `git filter-repo --invert-paths --path secrets.txt`.
5. Force push: `git push origin --force --all`.

### 2. Main Branch Broken Due to Direct Push
1. Lock main branch settings in branch protection immediately to require PR approvals.
2. Revert the broken commit:
   `git revert <commit-sha> -m 1` (if it was a merge commit).
3. Push the revert commit to restore production stability.

### 3. Lost Commits after hard reset
1. Run `git reflog`.
2. Find the commit before the reset (e.g., `c123456 HEAD@{1}`).
3. Restore it: `git checkout -b recovery-branch c123456`.

### 4. Merged Wrong Branch to Main
1. Reset main to the commit before the merge if not yet pushed:
   `git reset --hard <commit-before-merge>`
2. If already pushed, revert the merge:
   `git revert -m 1 <merge-commit-sha>`

### 5. Merge Conflict Loop on Pull
1. Abort the current merge: `git merge --abort`.
2. Fetch changes: `git fetch origin`.
3. Rebase your changes: `git rebase origin/main`.
4. Resolve conflicts one by one and run `git rebase --continue`.

### 6. Git Push Blocked by Large File
1. Identify the large file hash: `git status`.
2. Remove it from cache: `git rm --cached path/to/large_file.zip`.
3. Add it to `.gitignore`.
4. Amend commit: `git commit --amend --no-edit`.

### 7. Stuck in Detached HEAD State
1. Check state: `git status`.
2. Create a temporary branch to save changes: `git branch temp-save`.
3. Switch back to your main branch: `git checkout main`.
4. Merge if necessary: `git merge temp-save`.

### 8. CI/CD SSH Authentication Failure
1. Check the runner configuration.
2. Verify that the private SSH key is stored correctly in GitHub Secrets.
3. Ensure the public key is registered in the target repository deploy keys.

### 9. Restoring Deleted Remote Branch
1. Find the branch deletion details in GitHub activity or reflog: `git reflog`.
2. Locate the last commit of that branch (e.g., `d789012`).
3. Recreate it locally: `git checkout -b <branch-name> d789012`.
4. Push it to remote: `git push origin <branch-name>`.

### 10. Splitting a Monolithic Commit
1. Reset the commit: `git reset HEAD~1`.
2. Stage only the first set of modifications: `git add file1.py` and commit: `git commit -m "part 1"`.
3. Stage the rest: `git add file2.py` and commit: `git commit -m "part 2"`.

---

## 11. Mini Projects

### Beginner Project: Multi-Branch Local & Remote Setup
Configure local repository tracking multiple upstream environment branches.

### Intermediate Project: Pre-Commit Linting & Git Hook Pipeline
Deploy a local repository configured with Husky and lint-staged to run auto-formatting and code scans before commits.

### Production Project: Trunk-Based Development with Branch Protection & Automerge CI/CD
A complete repository layout setup with GitHub Actions workflows validating checks, requesting approvals, and auto-merging feature branches.

---

## 12. Notes & Cheat Sheets

### Commands Cheat Sheet
* `git commit --amend`: Modify the latest commit.
* `git reflog`: View all reference changes.
* `git reset --hard HEAD`: Discard all uncommitted changes.
* `git push -u origin branch`: Push branch and set default upstream tracking.

---

## 13. Documentation & Resources

* [Pro Git Book (Free)](https://git-scm.com/book/en/v2)
* [GitHub Actions Documentation](https://docs.github.com/en/actions)
* YouTube: *Git and GitHub for Beginners* by FreeCodeCamp.

---

## 14. Interviewer Mindset

* **Why they ask**: To test if you understand how to collaborate in teams, resolve branch histories, recover from mistakes safely, and implement version control automation.
* **Red Flags**: Suggesting `rm -rf .git` to solve conflicts, force-pushing to public trunks without communication, or committing configuration secrets.

---

## 15. Resume Perspective

* **ATS Keywords**: Git, GitHub, GitFlow, Trunk-Based Development, Branch Protection, Git Reflog, Rebase, Interactive Rebase, Merge Conflicts, Git Hooks, GitHub Actions.
* **Resume Bullet Points**:
  - *"Configured pre-commit Git hooks scanning staged changes for hardcoded secrets, eliminating secret leakage incidents by 100%."*
  - *"Standardized trunk-based development branching workflows across engineering teams, reducing PR review cycles and integration times."*

---

## 16. Company-Level Expectations

* **DevOps Intern**: Standard commands (`clone`, `add`, `commit`, `pull`, `push`), branching.
* **Junior DevOps (1 Year)**: Interactive rebasing, hooks configuration, merge conflict resolutions, and branch protection configurations.

---

## 17. Final Assessment

### 25 MCQs

1. **Which Git command shows the movement of HEAD pointer over time?**
   - A) git log
   - B) git status
   - C) git reflog
   - D) git show
   - *Answer*: C (git reflog)

2. **Where does Git store all its database objects locally?**
   - A) .git/config
   - B) .git/objects/
   - C) .git/index
   - D) .git/hooks/
   - *Answer*: B (.git/objects/)

3. **Which reset option moves HEAD and discards all changes in the working directory?**
   - A) --soft
   - B) --mixed
   - C) --hard
   - D) --keep
   - *Answer*: C (--hard)

4. **What Git object stores file folder hierarchies and filenames?**
   - A) Blob
   - B) Tree
   - C) Commit
   - D) Tag
   - *Answer*: B (Tree)

5. **Which command copies a specific commit from one branch to another?**
   - A) git merge
   - B) git rebase
   - C) git cherry-pick
   - D) git checkout
   - *Answer*: C (git cherry-pick)

6. **What is the configuration file for local Git repositories?**
   - A) .git/config
   - B) .gitignore
   - C) .gitattributes
   - D) .git/index
   - *Answer*: A (.git/config)

7. **Which merge type creates a unified merge commit even if fast-forward is possible?**
   - A) git merge --ff-only
   - B) git merge --no-ff
   - C) git merge --squash
   - D) git merge --rebase
   - *Answer*: B (git merge --no-ff)

8. **Which file is used to map specific file attributes like end-of-line characters?**
   - A) .gitignore
   - B) .gitattributes
   - C) .gitconfig
   - D) .git/info/exclude
   - *Answer*: B (.gitattributes)

9. **What command removes untracked files from the working directory?**
   - A) git reset
   - B) git rm
   - C) git clean
   - D) git checkout
   - *Answer*: C (git clean)

10. **How does Git track directories?**
    - A) Via directory blobs
    - B) By tracking empty directory entries
    - C) Git only tracks files, not empty directories
    - D) Inside .git/dirs
    - *Answer*: C (Git only tracks files, not empty directories)

11. **Which reflog entry represents the checkout before the current one?**
    - A) HEAD@{0}
    - B) HEAD@{1}
    - C) HEAD@{2}
    - D) HEAD@{last}
    - *Answer*: B (HEAD@{1})

12. **Which command downloads remote changes without merging them?**
    - A) git pull
    - B) git checkout
    - C) git fetch
    - D) git remote update
    - *Answer*: C (git fetch)

13. **Which hook runs immediately before a commit is created?**
    - A) post-commit
    - B) pre-commit
    - C) prepare-commit-msg
    - D) commit-msg
    - *Answer*: B (pre-commit)

14. **What does git revert do under the hood?**
    - A) Removes commits from history
    - B) Deletes files from the disk
    - C) Creates a new commit that undoes the target changes
    - D) Resets staging index
    - *Answer*: C (Creates a new commit that undoes the target changes)

15. **Which command updates tracking branches for a remote repository?**
    - A) git remote prune origin
    - B) git fetch -p
    - C) git fetch origin --prune
    - D) Both B and C
    - *Answer*: D (Both B and C)

16. **How do you squash commits interactively?**
    - A) git commit --squash
    - B) git merge --squash
    - C) git rebase -i
    - D) git reset
    - *Answer*: C (git rebase -i)

17. **What is a fast-forward merge?**
    - A) A merge that resolves conflicts automatically
    - B) Moving the branch pointer to the target tip without creating a merge commit
    - C) Squashing all commits during merge
    - D) Reversing commit order
    - *Answer*: B (Moving the branch pointer to the target tip without creating a merge commit)

18. **Which command shows commit differences between the working tree and the index?**
    - A) git diff --staged
    - B) git diff
    - C) git diff HEAD
    - D) git status
    - *Answer*: B (git diff)

19. **What is the command to view staged changes vs the HEAD commit?**
    - A) git diff
    - B) git diff --cached
    - C) git diff --staged
    - D) Both B and C
    - *Answer*: D (Both B and C)

20. **Which command shows the graph of commit history?**
    - A) git log --all
    - B) git log --graph
    - C) git show-branch
    - D) git graph
    - *Answer*: B (git log --graph)

21. **What does the command `git checkout -b <branch>` do?**
    - A) Deletes a branch
    - B) Creates a new branch and switches to it
    - C) Merges a branch
    - D) Configures origin
    - *Answer*: B (Creates a new branch and switches to it)

22. **What hash algorithm did older Git versions use by default?**
   - A) MD5
   - B) SHA-1
   - C) SHA-256
   - D) SHA-512
   - *Answer*: B (SHA-1)

23. **What happens during a git merge --abort?**
    - A) All files are deleted
    - B) The merge process is stopped, and files revert to pre-merge state
    - C) The branch is reset to initial checkout
    - D) Commits are squashed
    - *Answer*: B (The merge process is stopped, and files revert to pre-merge state)

24. **How do you rename a local branch?**
    - A) git branch -m <new-name>
    - B) git branch -r <new-name>
    - C) git branch -d <new-name>
    - D) git checkout -b <new-name>
    - *Answer*: A (git branch -m <new-name>)

25. **How do you view list of stashed changes?**
    - A) git stash show
    - B) git stash list
    - C) git stash pop
    - D) git stash apply
    - *Answer*: B (git stash list)

### 10 Practical Questions
1. How do you inspect a commit message, date, and changes for a specific hash? (Answer: `git show <hash>`).
2. Write the command to configure your git global username to "devops-engineer". (Answer: `git config --global user.name "devops-engineer"`).
3. Write the command to check all remote repositories mapped to your local copy. (Answer: `git remote -v`).
4. How do you delete a branch named `feature/test` locally? (Answer: `git branch -d feature/test`).
5. Write the command to remove a remote tracking branch branch reference that no longer exists on remote. (Answer: `git remote prune origin` or `git fetch -p`).
6. How do you apply a specific stash index (e.g. index 2) without deleting it? (Answer: `git stash apply stash@{2}`).
7. Write the command to view all files currently ignored by Git. (Answer: `git status --ignored`).
8. How do you check which branch pointers contain a specific commit hash? (Answer: `git branch --contains <commit-hash>`).
9. How do you change your last commit message? (Answer: `git commit --amend -m "new message"`).
10. Write the command to create an empty commit (useful for triggering CI/CD pipelines). (Answer: `git commit --allow-empty -m "trigger ci"`).

### 10 Scenario Questions
1. A developer has pushed code and realized they committed a database root password. What is the immediate first action?
2. You run `git pull` and get an error stating: "Your local changes to the following files would be overwritten by merge." How do you proceed safely?
3. How do you recover a deleted file from a commit that occurred three revisions ago?
4. A production release pipeline fails due to line-ending format differences (LF vs CRLF). How do you resolve this at the repository level?
5. You want to debug code dynamically but don't want to commit changes. How do you stash unstaged files including untracked ones?
6. You notice history has diverged and you have duplicate merge commits. What workflow changes would you suggest?
7. A branch has been merged into main, but you want to find the commit message list associated with that specific pull request. How do you list them?
8. You have modified files but want to reset them to match the remote branch state exactly, discarding local changes. How do you do this?
9. Git status shows a file is modified, but running `git diff` shows no output. What is the cause?
10. A pipeline checkout fails because the size of the repository clone takes too long. How do you optimize the git checkout step in the runner config?

### 1 Real-World Assignment
* **Task**: Create a Git repository. Write a Python helper script. Create a branch and add a feature. Implement a pre-commit hook that triggers formatting checks. Attempt to commit code with trailing spaces to verify the hook blocks the commit, then resolve and commit successfully.

---

## Deliverables & Cheat Sheets

### One-Page Summary
Git is a content-addressable key-value store using SHA hashes to manage commit history as a DAG of trees and blobs. Effective version control requires standardizing workflows (Trunk-Based vs GitFlow), enforcing branch protection configurations on GitHub, and preventing credential exposure via scanning tools.

### Interview Revision Sheet
* `HEAD`: Active checkout marker pointing to current branch or commit.
* `Staging`: The index file representing the pending commit layout.
* `Rebase`: Rewrites history by re-applying commits onto a new base.
* `Reflog`: SRE disaster-recovery log tracing HEAD modifications.
