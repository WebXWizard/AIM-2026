# 🐙 Phase 3: Git & GitHub (Days 9–10)

This phase covers version control mechanics, branching strategies, and collaboration workflows in Git and GitHub.

---

## 🏗️ Git Internals & Data Architecture

Git is not a delta-based version control system; it is a **content-addressable filesystem** that takes snapshots of your codebase.

### The Three Objects in `.git/objects`
Git stores all data under the `.git/objects` directory, utilizing SHA-1 hashes of file content as keys:
1. **Blob**: Stores raw file contents (metadata like filename or permissions are *not* stored in the blob).
2. **Tree**: Represents a directory. It maps filenames and permissions to blob SHA-1 hashes or other sub-trees.
3. **Commit**: A record pointing to a root `Tree` object, a parent commit hash (or multiple parents for merges), author details, timestamps, and commit message.

```mermaid
graph TD
    Commit["Commit Object (SHA: 4a2d8...)"] --> Parent["Parent Commit (SHA: 1c5f3...)"]
    Commit --> Tree["Tree Object (Root Directory)"]
    Tree --> Blob1["Blob: main.py (SHA: 8e2b...)"]
    Tree --> SubTree["Tree Object: utils/"]
    SubTree --> Blob2["Blob: helper.py (SHA: f9c0...)"]
    
    style Commit fill:#ff7f0e,stroke:#333,stroke-width:2px,color:#fff
    style Tree fill:#1f77b4,stroke:#333,stroke-width:2px,color:#fff
    style SubTree fill:#1f77b4,stroke:#333,stroke-width:2px,color:#fff
    style Blob1 fill:#2ca02c,stroke:#333,stroke-width:2px,color:#fff
    style Blob2 fill:#2ca02c,stroke:#333,stroke-width:2px,color:#fff
```

### The Three Git Areas
```mermaid
graph LR
    WS["Working Directory (Edited Files)"] -->|git add| Staging["Staging Area (Index)"]
    Staging -->|git commit| Local["Local Repo (.git directory)"]
    Local -->|git push| Remote["Remote Repo (GitHub)"]
    
    Remote -->|git clone / pull| WS
    Local -->|git checkout| WS
```

---

## 🔀 Branching: Merge vs. Rebase

### Merge (Preserves History Structure)
Combines two branches by creating a new **merge commit** that has both branches as parent histories.
* **Pros**: Non-destructive; maintains the chronological order of commits exactly as they occurred.
* **Cons**: Can result in cluttered commit histories with many trivial "Merge branch..." commits.

```text
A ─── B ─── C (main)
      └─── D ─── E (feature) ─── F (Merge Commit) [main]
```

### Rebase (Rewrites History)
Moves or "re-plays" feature branch commits on top of the tip of the target branch, creating a completely linear history.
* **Pros**: Extremely clean, linear commit logs without merge commits.
* **Cons**: **Rewrites history**. Changing commit hashes of shared/pushed commits violates safety guidelines and causes conflicts for collaborators.

```text
A ─── B ─── C (main)
            └─── D' ─── E' (feature)
```

---

## 🛠️ Advanced Operations

### Git Stash
Temporarily shelves uncommitted changes (both staged and unstaged) to clear the working directory without committing.
* `git stash save "work in progress"`
* `git stash list`
* `git stash pop` (applies the latest stashed changes and deletes it from the stash stack).

### Cherry-Pick
Applies the change introduced by an existing commit from another branch onto your active branch.
* `git cherry-pick <commit-hash>`

### Tags
Annotates points in history as important (typically release versions like `v1.0.0`).
* **Lightweight Tag**: Just a pointer to a specific commit.
* **Annotated Tag**: Stored as a full object in the Git database, complete with tagger name, email, date, and message.
  ```bash
  git tag -a v1.0.0 -m "Production release 1.0.0"
  git push origin v1.0.0
  ```

---

## 🚀 GitHub Flow & Branching Policies

For stable continuous deployments, teams follow **GitHub Flow**:
1. Create a branch from `main` with a descriptive name (e.g., `feature/login-validation`).
2. Commit changes locally and push to GitHub.
3. Open a **Pull Request (PR)** for review.
4. Merge PR to `main` branch once approved and tests pass.

### Branch Protection Policies
- Require pull request reviews before merging.
- Require status checks (CI tests) to pass before merging.
- Restrict who can push directly to protected branches (e.g. `main` or `release/*`).

---

## 🐞 Common Git Disasters & Fixes

### 1. Undo the Last Local Commit (Keep Changes)
You committed code but forgot to add a file or made a typo in the commit message.
```bash
# Undo the commit, keeping your changes in the Staging area
git reset --soft HEAD~1
```

### 2. Discard Local Changes Entirely
You want to discard all uncommitted edits in your working directory.
```bash
# Reverts working directory and index back to last commit state
git reset --hard HEAD
```

### 3. Recover a Deleted Branch or Commit
You accidentally deleted a branch or ran a hard reset that deleted commit history.
```bash
# 1. View log of all HEAD movements (even deleted commits/resets)
git reflog

# 2. Identify the commit hash before the disaster, and check it out
git checkout <commit-hash>
```
