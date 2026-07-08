# ❓ Phase 3 Interview Questions: Git & GitHub (50+ Questions)

This compilation contains 50+ Git and GitHub interview questions and answers, covering internal storage mechanisms, branching strategies, and recovery operations.

---

## 📂 Section 1: Git Internals & Core Architecture (1–25)

#### 1. What does it mean that Git is a "content-addressable filesystem"?
It means that Git addresses (keys) objects in its database using cryptographic SHA-1 hashes of the content itself. If the content changes, the SHA-1 hash changes, creating a new object.

#### 2. Where does Git store its metadata and objects database?
In the hidden `.git/` folder at the root of the repository.

#### 3. What are the four types of objects Git stores in `.git/objects`?
- **Blob**: Stores file contents.
- **Tree**: Stores directory listings (linking names/permissions to blobs).
- **Commit**: Points to a root tree, parent commits, author, and commit message.
- **Tag**: Points to a commit, containing tag metadata.

#### 4. Does a Git blob store file permissions or filenames?
No. A blob only stores raw file content. Filenames, paths, and execution permissions are stored inside **Tree** objects.

#### 5. How does Git identify if a file has changed?
It computes the SHA-1 hash of the file's current contents. If the hash matches the stored blob key, the file is unchanged.

#### 6. What is the Git Index (or Staging Area)?
A binary file located at `.git/index` that lists all files in the active branch, their paths, permissions, and SHA-1 hashes, preparing the layout of the next commit.

#### 7. What is HEAD in Git?
`HEAD` is a reference pointer pointing to the current active branch or commit in your working directory. It is defined in `.git/HEAD` and usually references `.git/refs/heads/<branch-name>`.

#### 8. What is a "detached HEAD" state and how does it happen?
It occurs when `HEAD` points directly to a specific commit hash rather than a local branch pointer. It happens when you run `git checkout <commit-hash>` or `git checkout origin/main`. Any commits made in this state are orphan and will not belong to any branch.

#### 9. How do you fix a detached HEAD state if you made commits?
Create a new branch from your current detached HEAD location:
```bash
git checkout -b feature/recovered-work
```

#### 10. Explain the difference between `git pull` and `git fetch`.
* `git fetch`: Downloads all new commits, refs, and branches from the remote repository to your local `.git` directory, without merging them into your working files. It is safe and does not modify your active work.
* `git pull`: Performs a `git fetch` and then immediately runs a `git merge` to integrate remote changes into your active local branch.

#### 11. What is the difference between a Fast-Forward merge and a 3-way merge?
* **Fast-Forward Merge**: Happens when the target branch has no new commits since the feature branch was split off. Git simply moves the target branch pointer forward to the feature branch's latest commit. No new merge commit is created.
* **3-way Merge**: Happens when both the target and feature branches have progressed independently. Git uses a common ancestor commit and the two branch tips to merge histories, creating a new merge commit.

#### 12. What does `git merge --no-ff` do and why is it used?
Forces Git to create a merge commit even if a Fast-Forward merge is possible. This preserves the historical record of a branch's existence and groups its feature commits together.

#### 13. How does Git detect a merge conflict?
When merging two branches that have different modifications to the same line(s) of a file, or if one branch deleted a file that another modified. Git cannot determine which version to keep automatically and prompts the user to resolve it.

#### 14. What is the difference between `git merge` and `git rebase`?
* `git merge` combines branches by creating a new merge commit. It preserves the chronological order of commits but can clutter history.
* `git rebase` rewrites the feature branch commits on top of the target branch, creating a linear history without merge commits.

#### 15. What is the Golden Rule of Rebasing?
**Never rebase public/shared branches**. Rebasing rewrites commit histories, changing their SHA-1 hashes. If you rebase commits that others have pulled and are working on, it will break their local history and cause massive conflicts on push.

#### 16. What is git cherry-pick?
A command that applies the changes introduced by a specific commit from another branch onto your active branch as a new commit.

#### 17. What is an annotated tag and how is it different from a lightweight tag?
* **Lightweight Tag**: A simple pointer/alias pointing directly to a commit hash.
* **Annotated Tag**: Stored as a full object in the Git database. It contains its own creator info, date, message, and cryptographic GPG signature option.

#### 18. What is the purpose of the `.gitignore` file?
It lists filename glob patterns that Git should ignore, preventing build artifacts, log files, dependencies (e.g., `node_modules`), or secrets from being accidentally tracked and committed.

#### 19. How do you untrack a file that was already committed without deleting it from disk?
Remove it from the staging area:
```bash
git rm --cached filename
```

#### 20. What is git stash?
A utility that temporarily saves your modified working directory and index state, returning the workspace to a clean commit state. You can retrieve stashed work later using `git stash pop` or `git stash apply`.

#### 21. Explain the difference between `git stash pop` and `git stash apply`.
* `git stash pop` applies the latest stashed changes and deletes them from the stash stack.
* `git stash apply` applies the stashed changes but keeps them in the stash stack for reuse.

#### 22. What is the Git Reflog?
A local log that tracks every update to local refs (commits, branch checkouts, resets, pulls). It is a safety net because it keeps track of deleted commits or branches for a period (default 90 days).

#### 23. What is a commit message convention and why is it important?
Standard formats (like Conventional Commits: `feat: add login validation`) that help automate changelog generation, release tagging, and ease code reviews.

#### 24. What is GitHub Flow?
A lightweight, branch-based workflow:
1. Branch from `main`.
2. Commit changes.
3. Open a Pull Request.
4. Discuss/Review.
5. Merge to `main` and deploy.

#### 25. What is GitOps?
A software development methodology where Git repositories are the single source of truth for infrastructure and application configurations (e.g., Kubernetes files). Changes are applied to environments automatically via CD engines.

---

## 🛠️ Section 2: Advanced Commands & Scenario Questions (26–50+)

#### 26. How do you change the message of the most recent local commit?
Run `git commit --amend -m "New message"`.

#### 27. How do you squash multiple commits into a single commit?
Use interactive rebasing: `git rebase -i HEAD~N` (where N is the number of commits), then change `pick` to `squash` (or `s`) for the commits you want to combine.

#### 28. What does `git checkout -- filename` do?
Discards local unstaged changes in the target file, reverting it to the state of the last commit.

#### 29. What is the difference between `git reset --soft`, `git reset --mixed`, and `git reset --hard`?
* `--soft`: Resets the branch pointer to the target commit, leaving files modified and staged.
* `--mixed` (default): Resets the pointer and the staging area, leaving files modified but unstaged.
* `--hard`: Resets the pointer, staging area, and working directory, discarding all changes.

#### 30. How do you view a graphical commit history representation?
Run `git log --graph --oneline --all`.

#### 31. What is the difference between `git revert` and `git reset`?
* `git reset` rolls back the branch pointer to a previous commit, rewriting history (destructive).
* `git revert` creates a *new* commit that applies the exact opposite changes of a target commit, preserving history (non-destructive, safe for shared branches).

#### 32. How do you find which commit introduced a bug?
Use `git bisect`. It uses binary search between a known "good" commit and a "bad" commit to isolate the exact buggy commit by prompting you to test at each step.

#### 33. What are Git Hooks and where are they stored?
Scripts that run automatically before or after Git events (like `pre-commit`, `post-merge`). They are stored in `.git/hooks/` and are not committed to remote repositories by default.

#### 34. What is Git Large File Storage (LFS)?
An extension that replaces large files (like videos, datasets, binaries) in your repository with tiny text pointers, storing the actual large files on an external Git LFS server, reducing clone times.

#### 35. Explain what a Git Submodule is.
A feature that allows you to keep another Git repository as a subdirectory of your main repository, maintaining separate commit histories for both.

#### 36. How do you push a local branch with a different name to a remote repository?
Run `git push origin local-branch-name:remote-branch-name`.

#### 37. What is a fork on GitHub?
A personal copy of another user's repository created on your GitHub account, allowing you to make changes freely without affecting the original project.

#### 38. How do you sync a forked repository with the original upstream repository?
1. Add the upstream remote: `git remote add upstream <original-repo-url>`
2. Fetch upstream changes: `git fetch upstream`
3. Merge upstream/main: `git checkout main && git merge upstream/main`

#### 39. What is a Pull Request (PR)?
A GitHub feature that allows a developer to notify collaborators that they have completed a feature and want to merge their branch changes into the main codebase, enabling review and discussion.

#### 40. How do you delete a remote branch from a terminal?
Run `git push origin --delete branch-name`.

#### 41. What is the difference between origin and upstream?
* `origin` is the default name Git assigns to the remote repository you cloned from.
* `upstream` is a custom name typically assigned to the original parent repository that you forked from.

#### 42. How do you view the differences between your staging area and the last commit?
Run `git diff --staged` or `git diff --cached`.

#### 43. What is git blame?
A tool that annotates each line in a file with the commit hash, author, and timestamp of the last modification: `git blame filename`.

#### 44. What does the command `git clean -fd` do?
Deletes all untracked files (`-f`) and directories (`-d`) from your working directory.

#### 45. How do you check which remote repositories are associated with your local Git repo?
Run `git remote -v`.

#### 46. What happens if you run `git merge` and there is a conflict, but you want to abort the merge?
Run `git merge --abort`. This restores your files to their state before you ran the merge command.

#### 47. How do you rename a local branch?
Run `git branch -m old-name new-name`.

#### 48. What is the index file in Git?
A staging binary file that keeps track of the file paths, SHA-1 IDs, and permissions of all files to be included in the next commit.

#### 49. How do you search commit messages for a specific keyword?
Run `git log --grep="keyword"`.

#### 50. How does Git garbage collection work?
Git cleans up loose, unreferenced objects (e.g. from squashed commits or deleted branches) and packs references into single packfiles to optimize storage. It is executed via `git gc`.
