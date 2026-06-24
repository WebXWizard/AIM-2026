# Module 3: Git & GitHub - 01: Git Architecture & Workflows

This module covers Git’s internal storage models, workspace stages, branching strategies, merge conflicts, stashing, and collaborative pull request workflows.

---

## STEP 1: THEORY

### 1. What is Git & GitHub?
- **Git**: A distributed version control system that tracks file changes across multiple developers, ensuring history is preserved and code changes can merge seamlessly.
- **GitHub**: A cloud-hosting service that hosts Git repositories and adds collaboration tools like Pull Requests, Issue tracking, and automated CI/CD runners (Actions).

### 2. Why Was It Created?
Before Git, teams used centralized version control tools (like SVN or CVS). Developers had to connect to a central server to commit changes or view file histories. If the server crashed or went offline, all work stopped, and history was lost. Linus Torvalds created Git in 2005 to make version control fully distributed.

### 3. What Problem Does It Solve?
Git allows every developer to store a full copy of the repository history locally on their computer. It handles concurrent code changes to the same files, allowing devs to merge conflicts systematically instead of accidentally overwriting each other's work.

### 4. Real-World Example
A team of 40 backend developers at a financial tech company are all working on the same microservice repository. Git permits them to work on separate features concurrently in branches without blocking each other.

### 5. Interview Explanation
> *"Git is a distributed version control system that models history as a Directed Acyclic Graph (DAG) of commit nodes. It utilizes three primary local areas: the Working Directory, the Staging Area, and the local `.git` Repository. Commits represent snapshots of the codebase rather than delta diffs, which makes branching and merging fast and lightweight."*

---

## STEP 2: ARCHITECTURE

Here is Git’s 3-Tree Architecture showing how changes move through local states to remote repositories:

```text
  [ Working Directory ]
          │
          │ (1. git add)
          ▼
   [ Staging Area (Index) ]
          │
          │ (2. git commit)
          ▼
    [ Local Repository (.git) ] ── (HEAD points to current commit)
          │
          │ (3. git push)
          ▼
   [ Remote Repository (GitHub) ]
```

---

## STEP 3: HANDS-ON LAB

### 1. Initialize, Branch, and Resolve Conflicts

#### Initialize a local repository:
```bash
mkdir -p ~/git_lab
cd ~/git_lab
git init
```
* **git init**: Create an empty Git repository (creates a hidden `.git` folder tracking metadata).

#### Add and Commit Files:
```bash
echo "Hello World" > main.txt
git status
git add main.txt
git commit -m "feat: Add main landing text"
```
* **git status**: Show working tree status (untracked, modified, or staged files).
* **git add**: Add file contents to the staging area.
* **git commit -m**: Save the staging area snapshot to the local repository history with a message.

#### Create a Branch and Trigger Merge Conflict:
```bash
# Create and switch to new branch
git checkout -b feature-a
echo "Feature A updates" >> main.txt
git commit -a -m "feat: Add updates on feature-a branch"

# Switch back to main and edit same line
git checkout main
echo "Main branch conflicting updates" >> main.txt
git commit -a -m "feat: Edit line on main branch"

# Merge feature-a into main (this triggers a conflict)
git merge feature-a
```
* **git checkout -b**: Create a new branch and switch to it immediately.
* **git merge**: Combine branch histories.
* *Expected Output*: `CONFLICT (content): Merge conflict in main.txt. Automatic merge failed; fix conflicts and then commit the result.`

#### Resolve the conflict:
Open `main.txt`. You will see merge markers:
```text
<<<<<<< HEAD
Main branch conflicting updates
=======
Feature A updates
>>>>>>> feature-a
```
Edit the file to resolve the text, remove the conflict markers, then execute:
```bash
git add main.txt
git commit -m "merge: Resolve conflicts between main and feature-a"
```

---

## STEP 4: DEEP DIVE

### 1. Git's Internal Objects
Git stores files in a simple key-value database inside `.git/objects/`. It uses 4 type objects:
- **Blob (Binary Large Object)**: Stores raw file content (does not store file name or metadata).
- **Tree**: Acts like a directory, mapping filenames to blob hashes or other sub-trees.
- **Commit**: Points to a specific root Tree hash, and stores parent commit hashes, author, timestamp, and message.
- **Annotated Tag**: A reference that points to a specific commit hash.

### 2. Git Merge vs. Git Rebase
- **Merge**: Creates a new "merge commit" uniting both branch lines. This preserves the absolute history of when commits occurred, but makes the git commit graph look complex and messy (railroad tracks).
- **Rebase**: Rewrites the commit history of your branch by placing your new commits on top of the target branch. This makes the commit graph flat and linear, but alters the commit SHA hashes.

---

## STEP 5: TROUBLESHOOTING

### 1. Purging Credentials from History
- **Error**: You accidentally committed AWS credentials (`credentials.json`) and pushed them to GitHub.
- **Cause**: Adding sensitive files to staging without a `.gitignore`.
- **Fix**: Running `git rm` only deletes it from the latest commit; it remains in past history. You must rewrite history using `git-filter-repo` or `BFG Repo-Cleaner`:
  ```bash
  bfg --delete-files credentials.json
  git push origin --force --all
  ```

### 2. Detached HEAD State
- **Error**: `You are in 'detached HEAD' state.`
- **Cause**: You ran `git checkout <commit-hash>` directly instead of checking out a branch name.
- **Fix**: To save work created in this state, create a new branch immediately using `git checkout -b rescue-branch`.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is the difference between `git reset` and `git revert`?
  - **A**: `git reset` alters history by moving the branch pointer back (destructive). `git revert` creates a new commit that applies opposite changes, keeping history intact (safe for shared branches).
- **Q**: What is the purpose of `git stash`?
  - **A**: It temporarily saves your uncommitted changes (working directory and staged changes) to a dirty state, letting you switch branches without losing your work.

### 2. Intermediate Questions
- **Q**: Explain the difference between `git pull` and `git fetch`.
  - **A**: `git fetch` downloads metadata and commits from the remote repository to your local machine but does not merge them. `git pull` executes `git fetch` followed by `git merge`, updating your current branch immediately.
- **Q**: What is the Git Reflog?
  - **A**: The reference log. It records every change made to local branch tips and the HEAD pointer (including deletes and rebases), enabling you to recover deleted branches or undo faulty resets.

### 3. Advanced Questions
- **Q**: What happens internally when you create a new branch in Git?
  - **A**: Git creates a simple text file inside `.git/refs/heads/<branch-name>` containing the 40-character SHA-1 commit hash of the commit you are currently on. It is a lightweight pointer, taking under 41 bytes.
- **Q**: How does Git resolve three-way merges?
  - **A**: It finds the Common Ancestor (merge base) commit shared by both branches. It compares the changes in both branches relative to the common ancestor to identify conflicts and perform automatic merges.

### 4. Scenario-Based Questions
- **Q**: *"A developer made a commit on a staging branch, but we only need that single commit moved onto the production branch. How do you accomplish this without merging the staging branch?"*
  - **A**: Use `git cherry-pick <commit-hash>`. This finds the diff of that specific commit and applies it as a new commit on your current branch.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Google (Monorepo & Custom VCS)
Google uses a massive unified monorepo. Because Git struggles with performance when repositories exceed terabytes in size, Google uses a custom virtual file system that lazily loads files as developers edit them, showing the scale limits of standard Git architectures.

---

## STEP 8: PROJECT

Let's write a script to automatically check for uncommitted changes or untracked files and report repository status:

```bash
#!/bin/bash
# check_repo.sh - Validate clean git working tree

if [ ! -d ".git" ]; then
    echo "CRITICAL: Not a git repository."
    exit 1
fi

if git diff-index --quiet HEAD --; then
    echo "SUCCESS: Git working tree is clean."
else
    echo "WARNING: Uncommitted changes detected in working tree!"
    git status -s
fi
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Initialize a repo, create a file, stage it, and then unstage it using `git restore`.
2. Delete a commit locally using `git reset --hard HEAD~1` and recover it using `git reflog`.
3. Save changes in progress using `git stash`, list stash entries, and apply them.
4. Rename a branch locally using a git flag.
5. Generate a patch output file showing differences between two branches.

### Debugging Tasks (5)
1. **Scenario**: You committed code but typed the wrong ticket number in the message. *Fix*: Run `git commit --amend -m "new message"` to update the latest commit message.
2. **Scenario**: You run a push and it fails with `rejected - non-fast-forward`. *Fix*: Run `git pull` or `git fetch && git merge` first to sync remote changes before pushing.
3. **Scenario**: You modified `README.md` but running `git checkout main` warns that changes will be overwritten. *Fix*: Stash your changes using `git stash` before switching branches.
4. **Scenario**: You added a pattern to `.gitignore` but Git is still tracking files matching it. *Fix*: Run `git rm --cached <file>` to stop tracking the file.
5. **Scenario**: A merge conflict has occurred and you want to abort the merge completely. *Fix*: Run `git merge --abort`.

---

## STEP 10: REVISION NOTES

### Core Cheat Sheet Commands
- `git init`: Create local repo.
- `git add <file>`: Stage changes.
- `git commit -m "<msg>"`: Save commit snapshot.
- `git checkout -b <branch>`: Create and enter branch.
- `git merge <branch>`: Merge branch into current.
- `git rebase <branch>`: Rebase current on top of target.
- `git log --oneline --graph`: View visual commit history.
- `git reflog`: View pointer history.
