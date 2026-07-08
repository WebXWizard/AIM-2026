# 🧪 Phase 3 Labs: Branch Management & Conflict Resolution

Hands-on exercises to resolve merge conflicts, handle rebasing workflows, and perform cherry-picking.

---

## 🛠️ Lab 1: Simulating and Resolving Merge Conflicts

### Goal
Intentionally trigger a merge conflict and walk through the manual resolution process.

### Step-by-Step Instructions

1. **Initialize a Local Repository**:
   ```bash
   mkdir -p /tmp/git-lab
   cd /tmp/git-lab
   git init
   ```

2. **Create the Initial Commit**:
   - Create `app.py`:
     ```python
     # app.py
     print("Hello from Main")
     ```
   - Commit the file:
     ```bash
     git add app.py
     git commit -m "Initial commit on main"
     ```

3. **Create a Feature Branch and Make Changes**:
   - Create and check out `feature/updates`:
     ```bash
     git checkout -b feature/updates
     ```
   - Modify line 2 of `app.py`:
     ```python
     # app.py
     print("Hello from Feature Updates Branch")
     ```
   - Commit changes:
     ```bash
     git commit -am "Update print message on feature branch"
     ```

4. **Simulate a Parallel Change on Main Branch**:
   - Switch back to `main`:
     ```bash
     git checkout main
     ```
   - Edit the *same line* (line 2) of `app.py` differently:
     ```python
     # app.py
     print("Hello from Main Branch Modifications")
     ```
   - Commit changes:
     ```bash
     git commit -am "Update print message on main branch"
     ```

5. **Trigger the Conflict**:
   - Try to merge `feature/updates` into `main`:
     ```bash
     git merge feature/updates
     ```
   - *Git will block the merge, outputting: `CONFLICT (content): Merge conflict in app.py`.*

6. **Manually Resolve the Conflict**:
   - Open `app.py`. You will see Git's conflict markers:
     ```python
     <<<<<<< HEAD
     print("Hello from Main Branch Modifications")
     =======
     print("Hello from Feature Updates Branch")
     >>>>>>> feature/updates
     ```
   - Remove the conflict markers (`<<<<<<<`, `=======`, `>>>>>>>`) and edit the code to the desired final output:
     ```python
     # Resolved version
     print("Hello from Collaborating Developers")
     ```
   - Stage and commit the resolved file:
     ```bash
     git add app.py
     git commit -m "Resolve merge conflict between main and feature/updates"
     ```

---

## 🛠️ Lab 2: Interactive Rebasing & Commit Squash

### Goal
Clean up a messy commits history on a feature branch before making a Pull Request.

### Instructions

1. **Create Multiple Commits on a Branch**:
   - Check out a new branch:
     ```bash
     git checkout -b feature/clean-history
     ```
   - Add lines and commit three times:
     ```bash
     echo "line 1" >> doc.txt && git commit -am "Add line 1"
     echo "line 2" >> doc.txt && git commit -am "wip typo fix"
     echo "line 3" >> doc.txt && git commit -am "Add line 3 - final"
     ```

2. **Trigger Interactive Rebase**:
   - We want to squash the last 3 commits into a single commit:
     ```bash
     git rebase -i HEAD~3
     ```

3. **Configure Rebase Instructions**:
   - Your text editor will open listing the 3 commits:
     ```text
     pick a83f2b1 Add line 1
     pick 2f9c3a0 wip typo fix
     pick f1c9d82 Add line 3 - final
     ```
   - Change `pick` to `squash` (or `s`) for the second and third commits:
     ```text
     pick a83f2b1 Add line 1
     squash 2f9c3a0 wip typo fix
     squash f1c9d82 Add line 3 - final
     ```
   - Save and exit the editor.
   - Edit the final combined commit message (e.g., "Add document configurations and lines 1-3").

4. **Verify Clean History**:
   ```bash
   git log --oneline
   ```
   *Note that the 3 commits have been combined into 1 clean commit.*

---

## 📝 Assignments

### Assignment 1: Cherry-Pick Challenge
- Create a branch named `release-1.0`. Cherry-pick *only* a bugfix commit from the `feature` branch onto `release-1.0` without merging other feature commits. Document the exact commands.

### Assignment 2: Recovery via Reflog
- Perform a hard reset to the initial commit on `main`. Use `git reflog` to locate the commit hash before the reset, and restore the branch back to it. Document the commands.
