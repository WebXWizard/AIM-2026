# 🧪 Chapter 3 Labs: Version Control & History Rewriting

Hands-on exercises to resolve merge conflicts, squash commits, and restore deleted commits using the Git CLI.

---

## 🛠️ Lab 1: Simulating and Resolving Merge Conflicts

### Goal
Trigger a merge conflict and walk through the manual resolution process.

---

### Step-by-Step Instructions

#### Step 1: Initialize a local repository
```bash
mkdir -p /tmp/git-conflict-lab
cd /tmp/git-conflict-lab
git init
```

#### Step 2: Create the initial commit
Create a file named `app.py`:
```python
# app.py
print("Hello from Main Branch")
```
Commit the file:
```bash
git add app.py
git commit -m "initial: add main script"
```

#### Step 3: Create a feature branch and modify the file
Create and check out a new branch:
```bash
git checkout -b feature/conflict-test
```
Modify line 2 of `app.py` as follows:
```python
# app.py
print("Hello from Feature Branch Changes")
```
Commit the change:
```bash
git commit -am "feat: update print message on feature branch"
```

#### Step 4: Make a conflicting change on Main
1. Switch back to the `main` branch:
   ```bash
   git checkout main
   ```
2. Edit the *same line* (line 2) of `app.py` differently:
   ```python
   # app.py
   print("Hello from Main Branch Modifications")
   ```
3. Commit the change:
   ```bash
   git commit -am "fix: update print message on main branch"
   ```

#### Step 5: Trigger the Conflict
Try to merge `feature/conflict-test` into `main`:
```bash
git merge feature/conflict-test
```
*Observe that the merge fails, displaying the error:*
```text
CONFLICT (content): Merge conflict in app.py
Automatic merge failed; fix conflicts and then commit the result.
```

#### Step 6: Manually Resolve the Conflict
1. Open `app.py`. Locate the conflict markers:
   ```python
   <<<<<<< HEAD
   print("Hello from Main Branch Modifications")
   =======
   print("Hello from Feature Branch Changes")
   >>>>>>> feature/conflict-test
   ```
2. Delete the markers and resolve the code manually:
   ```python
   print("Hello from Resolved Collaboration Code")
   ```
3. Stage and commit the resolved file:
   ```bash
   git add app.py
   git commit -m "merge: resolve merge conflict with feature/conflict-test"
   ```

---

## 🛠️ Lab 2: Interactive Rebasing & Commit Squashing

### Goal
Squash multiple commits on a feature branch into a single clean commit.

---

### Step-by-Step Instructions

#### Step 1: Create a feature branch with multiple small commits
```bash
git checkout -b feature/messy-history
echo "line 1" >> test.txt && git add test.txt && git commit -m "wip: add line 1"
echo "line 2" >> test.txt && git commit -am "wip: add line 2"
echo "line 3" >> test.txt && git commit -am "wip: fix typos on line 3"
```

#### Step 2: Trigger Interactive Rebase
We want to squash the last 3 commits:
```bash
git rebase -i HEAD~3
```

#### Step 3: Configure Rebase instructions
Your editor will open with options:
```text
pick a1b2c3d wip: add line 1
pick e5f6g7h wip: add line 2
pick i9j0k1l wip: fix typos on line 3
```
Change `pick` to `squash` (or `s`) for the second and third commits:
```text
pick a1b2c3d wip: add line 1
squash e5f6g7h wip: add line 2
squash i9j0k1l wip: fix typos on line 3
```
Save and exit. Edit the final commit message to: `feat: add lines 1-3 to test configuration`.

#### Step 4: Verify Clean History
```bash
git log --oneline
```
*Verify the 3 commits have been squashed into 1 clean commit.*
