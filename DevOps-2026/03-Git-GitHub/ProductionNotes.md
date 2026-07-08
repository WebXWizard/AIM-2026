# 🏭 Production Operations & Best Practices: Git & GitHub

This document details how companies manage code repositories in production environments, enforce branching permissions, optimize clone speeds, and avoid common version control mistakes.

---

## 1. Production Example: Corporate Branching Protection Policies

In enterprise settings, the main branch (`main` or `master`) is **protected**. This prevents developers from pushing code changes directly to production without checks.

### Standard Protection Policies
1. **Require Pull Request Review**: At least one senior engineer must review and approve the PR before the code can be merged.
2. **Require Status Checks**: Automated CI/CD pipelines (e.g. GitHub Actions, Jenkins) must run tests and report a "success" status check to GitHub. If tests fail, the merge is blocked.
3. **Restrict Force Pushes**: Disabling `git push --force` on `main` to prevent developers from overwriting commit history.

---

## 2. Real DevOps Scenario: Removing Secrets from History

### Problem
A junior developer accidentally committed an AWS access key inside `config.json` and pushed it to a public GitHub repository. Simply deleting the file in a new commit and pushing again was insufficient because the secret remained visible in the repository's commit history.

### Resolution
The security team used **`git-filter-repo`** to scrub the secret from the entire commit history:

1. Install git-filter-repo:
   ```bash
   pip install git-filter-repo
   ```
2. Rewrite the repository history, replacing the secret string across all commits:
   ```bash
   git filter-repo --replace-text <(echo "aws_secret_key_value==>SCRUBBED")
   ```
3. Force-push the clean history back to GitHub:
   ```bash
   git push origin main --force
   ```
4. Revoke the compromised AWS access key immediately in the IAM console, generating a new pair of credentials.

---

## 3. Security Best Practices

1. **Use SSH Keys for Authentication**: Avoid HTTPS password prompts. Use SSH deploy keys or personal access tokens (PATs) with minimal scopes.
2. **Implement `.gitignore` templates**: Ensure local environment configurations (`.env`), package modules (`node_modules`), and build targets (`dist/`) are ignored by default.
3. **Enable Secret Scanning**: Turn on GitHub's built-in Secret Scanning and Push Protection to block commits containing API keys automatically.

---

## 4. Performance Optimization

1. **Shallow Clones for CI/CD Pipelines**: In automated environments, you do not need the full repository commit history. Use shallow clones to download only the latest commit:
   ```bash
   git clone --depth 1 <repository-url>
   # Cuts download times by up to 90% in large codebases
   ```
2. **Configure Sparse Checkout**: If you only need access to a specific subfolder of a monorepo, enable sparse checkout to download only those paths.
3. **Run Garbage Collection periodically**: Clean up dangling objects to compress database size:
   ```bash
   git gc --prune=now
   ```

---

## 5. Common Design & Operations Mistakes

* **Force-Pushing Shared Branches**: Running `git push --force` on shared development branches (like `develop` or `main`), overwriting other developers' local commits.
* **Committing Large Binary Files**: Committing videos, database dumps, or PDF books to Git repositories. This inflates repository sizes permanently. Use Git LFS instead.
* **Vague Commit Messages**: Writing messages like "wip" or "fix". Always follow conventional commit standards (`feat: add login page` or `fix: resolve db timeout`).
