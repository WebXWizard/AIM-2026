# ❓ Chapter 3 Interview Questions: Git & GitHub

This document compiles interview preparation assets, including mock interview QA, multiple-choice questions, theoretical questions, hands-on terminal tasks, and scenario-based troubleshooting questions.

---

## 1. Professional Interview Questions & Answers

### A. Basic Level

#### Q1. Explain the difference between `git reset` and `git revert`.
**Answer**:
* **`git reset`**: Moves the current branch pointer back to a specific commit, modifying history (destructive). Depending on the flags (`--soft`, `--mixed`, `--hard`), it unstages or discards files. Since it rewrites history, pushing reset changes requires force-pushing, which can break workflows for other developers on shared branches.
* **`git revert`**: Creates a **new** commit that applies the exact opposite changes of a target commit, preserving history. It is safe for shared/public branches since it does not rewrite history or require force-pushing.

#### Q2. What is the git staging area (index)?
**Answer**: The staging area is a binary cache file located at `.git/index` that prepares the content and layout of the next commit. Running `git add` copies files from the working directory into this index, allowing you to build clean, modular commits.

---

### B. Intermediate Level

#### Q3. What is a "detached HEAD" state and how do you resolve it?
**Answer**:
* **What it is**: A detached HEAD state occurs when the `HEAD` pointer points directly to a specific commit hash rather than a local branch pointer. Any new commits made in this state are orphaned and not associated with any branch, leaving them vulnerable to git garbage collection.
* **How it happens**: Running `git checkout <commit-hash>` or checking out a remote branch directly.
* **How to resolve**: Create a new branch at your current location to capture the commits:
  ```bash
  git checkout -b feature/recovered-work
  ```

#### Q4. Explain the difference between a Fast-Forward merge and a 3-way merge.
**Answer**:
* **Fast-Forward Merge**: Occurs when the target branch has no new commits since the feature branch was split off. Git simply moves the target branch pointer forward to the feature branch's latest commit. No merge commit is created.
* **3-way Merge**: Occurs when both the target and feature branches have progressed independently. Git uses the common ancestor commit and the two branch tips to merge histories, creating a new merge commit.

---

### C. Advanced Level

#### Q5. How does Git compress and store files under `.git/objects`?
**Answer**: Git uses a content-addressable storage model:
1. It hashes file contents using SHA-1, producing a unique 40-character hexadecimal key.
2. It compresses the file using zlib.
3. It stores the compressed data under `.git/objects/`, using the first 2 characters of the hash as the subdirectory name and the remaining 38 characters as the filename.
4. Git optimizes space via garbage collection (`git gc`), packfiles, and delta compression (storing differences between similar file versions instead of full duplicates).

#### Q6. Explain how `git reflog` acts as a safety net.
**Answer**: Git Reflog (reference log) tracks every local movement of the `HEAD` pointer, including resets, reverts, commit amendments, pulls, and branch switches. Unlike `git log`, which only shows active commit paths, `reflog` maintains an audit trail of even deleted commits and branches for a retention period (default 90 days), allowing you to recover lost code by checking out the commit hash.

---

### D. HR & Scenario Level

#### Q7. A developer ran a `git reset --hard HEAD~3` and deleted their work. How do you recover it?
**Answer**:
1. Run `git reflog` to view the history of `HEAD` movements.
2. Locate the state before the reset (e.g. `HEAD@{1}`).
3. Note the commit hash (e.g. `5452bd2`).
4. Recreate the branch at that commit:
   ```bash
   git checkout -b feature/recovered-branch 5452bd2
   ```

---

## 2. Self-Assessment Questions

### A. 10 Multiple-Choice Questions (MCQs)
1. Which Git object type stores raw file content?
   * A) Commit
   * B) Tree
   * C) Blob (Correct)
   * D) Tag
2. Where does Git store its configuration and metadata database?
   * A) `.git/` (Correct)
   * B) `/etc/git`
   * C) `/var/lib/git`
   * D) `.gitignore`
3. What happens if you run `git reset --soft HEAD~1`?
   * A) The last commit is undone, and changes are discarded
   * B) The last commit is undone, and changes remain staged (Correct)
   * C) The last commit is undone, and changes are unstaged
   * D) A new merge commit is created
4. Which command shows a chronological log of all HEAD movements?
   * A) `git log`
   * B) `git status`
   * C) `git reflog` (Correct)
   * D) `git show`
5. Which file directs Git to ignore specific build artifacts?
   * A) `.git/config`
   * B) `.gitignore` (Correct)
   * C) `.git/HEAD`
   * D) `.gitattributes`
6. What does `git commit --amend` do?
   * A) Reverts the last commit
   * B) Modifies the last commit (Correct)
   * C) Creates a merge commit
   * D) Starts an interactive rebase
7. What merges changes from another branch by rewriting history to create a linear log?
   * A) Merge
   * B) Rebase (Correct)
   * C) Revert
   * D) Stash
8. Which command shelves uncommitted changes to create a clean workspace?
   * A) `git checkout`
   * B) `git stash` (Correct)
   * C) `git clean`
   * D) `git reset`
9. What command applies a single specific commit from another branch?
   * A) `git merge`
   * B) `git cherry-pick` (Correct)
   * C) `git rebase`
   * D) `git pull`
10. What does `git clean -fd` do?
    * A) Deletes all tracked directories
    * B) Deletes all untracked files and directories (Correct)
    * C) Cleans up the Git index
    * D) Runs garbage collection

### B. 10 Theory Questions
1. Describe the difference between centralized and distributed version control systems.
2. Explain the monolithic structure of a Git Commit object.
3. How does Git detect a merge conflict?
4. What is the Golden Rule of Rebasing and why is it important?
5. Explain the difference between lightweight tags and annotated tags.
6. What is the role of the staging index file in Git workflows?
7. Explain what a merge abort does.
8. How does Git garbage collection (`git gc`) clean up loose objects?
9. Explain GitHub Flow branching policies.
10. How does Git LFS (Large File Storage) handle binary assets?

### C. 10 Practical Terminal Tasks
1. Initialize a new local Git repository.
2. Configure a local repository override username.
3. Stage only lines 10-15 of a file.
4. Amend the last commit message to "docs: update handbook guide".
5. Run an interactive rebase to squash the last 3 commits.
6. Temporarily save uncommitted changes to a named stash slot.
7. Recover the last stashed item and apply it, deleting it from the stack.
8. Resolve a merge conflict manually and commit the result.
9. Perform a hard reset to match the remote origin branch state.
10. View the commit log using a graphical graph line interface.

### D. 5 Scenario Questions
1. **Scenario**: You committed code, but forgot to include an asset image. How do you add it to the commit without creating a new commit?
2. **Scenario**: A developer force-pushed changes to `main`, breaking historical logs on other machines. How do you recover and align the branch?
3. **Scenario**: You are midway through coding a feature, and your manager asks you to apply a hotfix commit immediately on `main`. How do you save your progress and switch branches safely?
4. **Scenario**: You want to merge a feature branch, but prevent fast-forward merging to preserve branch history. What command do you use?
5. **Scenario**: You accidentally added a database password file `.env` to a commit and pushed it to GitHub. How do you completely remove the file from history?
