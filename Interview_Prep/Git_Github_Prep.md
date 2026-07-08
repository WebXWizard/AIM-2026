# DevOps Interview Prep: Git & GitHub

This module covers essential interview questions, answers, and scenarios on version control, branching strategies, stashing, merge conflicts, and collaboration workflows.

---

## 🐧 LEVEL 1: BEGINNER QUESTIONS (0-6 MONTHS)

### Q1: What is the difference between Git and GitHub?
- **Answer**: Git is a local, distributed version control system tool that runs on your local machine to track code modifications. GitHub is a cloud-based hosting service that acts as a remote repository for sharing and collaborating on Git repositories.

### Q2: What is the purpose of the Git staging area (Index)?
- **Answer**: The staging area is a middle-ground repository cache where changes are formatted and prepared using `git add` before they are permanently recorded into the local repository database via `git commit`.

### Q3: How do you undo your last local commit if you haven't pushed it yet?
- **Answer**: You use `git reset`.
  - **Soft Reset**: `git reset --soft HEAD~1` (removes the commit but keeps your modifications staged).
  - **Hard Reset**: `git reset --hard HEAD~1` (completely deletes the commit and discards all changes in your working files).

### Q4: What is the purpose of `git status` and `git diff`?
- **Answer**: `git status` shows the current state of the working directory (which files are untracked, modified, or staged). `git diff` shows the exact line-by-line additions and deletions made to unstaged files compared to your last commit.

---

## 🚀 LEVEL 2: JUNIOR QUESTIONS (6-12 MONTHS)

### Q5: What is the difference between `git merge` and `git rebase`?
- **Answer**:
  - `git merge` takes changes from one branch and merges them into another by creating a new **merge commit**. It preserves history exactly as it happened chronologically.
  - `git rebase` moves the entire base of your branch onto another branch, modifying the commit hashes. It creates a clean, linear git commit history with no merge commits.

### Q6: Explain what `git stash` is and when you would use it.
- **Answer**: `git stash` temporarily saves (or shelves) your local uncommitted modifications (both staged and unstaged) so you can work on a clean directory. You use it when you are in the middle of a feature and need to switch branches quickly to fix an urgent production bug:
```bash
# Save changes to stash
git stash -m "WIP on auth service"
# Switch and fix bug...
git checkout -
# Restore stashed changes
git stash pop
```

### Q7: What is a Cherry-Pick in Git?
- **Answer**: `git cherry-pick <commit-hash>` is a command that allows you to select a single specific commit from any branch and apply it as a new commit onto your current active branch. This is useful for copying hotfixes from dev to prod without merging the entire dev branch.

---

## 🛠️ LEVEL 3: SCENARIO-BASED QUESTIONS

### Scenario 1: A pull request shows a "Merge Conflict". How do you resolve this locally step-by-step?
- **Answer**:
  1. Checkout your feature branch: `git checkout feature-branch`
  2. Fetch and merge the latest main branch changes: `git pull origin main`
  3. Git will mark conflict zones in the files with markers (`<<<<<<<`, `=======`, `>>>>>>>`).
  4. Open the files, coordinate with the team to choose the correct code blocks, and delete the git markers.
  5. Stage the resolved files: `git add <file-name>`
  6. Finalize the merge: `git commit -m "Resolve merge conflict with main"`
  7. Push to the remote repository: `git push origin feature-branch`

### Scenario 2: A developer committed a database password into a public GitHub repository. How do you fix this safely?
- **Answer**:
  1. **Revoke the credential immediately** (rotate the database password) because once pushed, it must be assumed compromised.
  2. Use a specialized tool like **git-filter-repo** or **BFG Repo-Cleaner** to purge the password and rewrite commit history across all historical commits.
  3. Force push the rewritten history back to GitHub: `git push origin main --force`
  4. Instruct the team to delete their local clones and re-clone the repository to prevent syncing the password back.
