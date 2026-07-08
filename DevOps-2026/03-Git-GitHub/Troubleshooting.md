# 🐞 Git & GitHub Troubleshooting Runbook

This document describes common Git errors, explains why they occur, and details step-by-step diagnostic and resolution actions.

---

## 1. Merge Conflicts ("Merge conflict in <file>")

### Why the error occurs
Two branches contain different modifications to the same line(s) of a file, or one branch deleted a file that another modified. Git cannot determine which version to keep automatically.

### How to identify it
Running `git merge` outputs conflict blocks:
```text
CONFLICT (content): Merge conflict in main.py
Automatic merge failed; fix conflicts and then commit the result.
```

### How to resolve it
1. Open the conflicted file. Locate the conflict markers:
   ```text
   <<<<<<< HEAD
   Current active branch code
   =======
   Target merging branch code
   >>>>>>> branch-name
   ```
2. Manually edit the file to the desired final state, removing all conflict markers (`<<<<<<<`, `=======`, `>>>>>>>`).
3. Stage the resolved files:
   ```bash
   git add main.py
   ```
4. Conclude the merge:
   ```bash
   git commit -m "merge: resolve conflict in main.py"
   ```
5. If the merge is a mistake, abort it:
   ```bash
   git merge --abort
   ```

---

## 2. Detached HEAD State

### Why the error occurs
The `HEAD` pointer points directly to a specific commit hash rather than a local tracking branch pointer. Any new commits will not belong to any branch and will be lost if you switch branches.

### How to identify it
Switching commits or remote branches triggers warnings:
```text
Note: switching to '5452bd2'.
You are in 'detached HEAD' state. You can look around, make experimental changes...
```
Checking status:
```bash
git status
# HEAD detached at 5452bd2
```

### How to resolve it
1. Create a new branch immediately to save your work:
   ```bash
   git checkout -b feature/recovered-work
   ```
2. If the detached state was a mistake and you want to discard changes, switch back to your branch:
   ```bash
   git switch main
   ```

---

## 3. Git Push Rejected (Push Protection - Secrets Detected)

### Why the error occurs
The remote server (e.g. GitHub) has Push Protection enabled and detected sensitive secrets (like API tokens or webhook URLs) inside the commit history you are trying to push.

### How to identify it
`git push` fails with a rules violation error:
```text
remote: error: GH013: Repository rule violations found for refs/heads/main.
remote: - GITHUB PUSH PROTECTION
remote:   Push cannot contain secrets
```

### How to resolve it
You must remove the secret from the commit history.
1. If the secret was introduced in the last commit:
   * Remove the secret from the files on disk.
   * Amend the commit:
     ```bash
     git add .
     git commit --amend --no-edit
     ```
2. If the secret is further back in the local history, use interactive rebasing (`git rebase -i <commit-hash>`) or checkout a temporary branch to rewrite the history before pushing.
