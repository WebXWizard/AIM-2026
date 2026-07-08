# 🏭 Production Operations & Best Practices: GitHub Actions

This document details how companies manage enterprise-scale GitHub Actions, configure secure cloud integrations using OIDC, optimize build times, and avoid common workflow configuration mistakes.

---

## 1. Production Example: Secure AWS Authentication using OpenID Connect (OIDC)

Storing long-lived AWS IAM access keys as repository secrets is a security risk. If a developer account is compromised, the keys can leak.
In production, we use **OpenID Connect (OIDC)** to acquire short-lived credentials dynamically for each workflow run:

```text
 [GitHub Actions Job] ──> [Requests OIDC Token] ──> [Exchanges Token with AWS Security Token Service (STS)] ──> [Receives 1-Hour Session Credentials]
```

### OIDC Configuration Steps
1. Configure an **Identity Provider** in the AWS IAM Console mapping to `token.actions.githubusercontent.com`.
2. Create an IAM Role with a trust policy allowing access only from your specific GitHub repository name.
3. Configure the workflow YAML to request short-lived credentials:
   ```yaml
   permissions:
     id-token: write # Required to request the OIDC JWT token
     contents: read

   steps:
     - name: Configure AWS Credentials
       uses: aws-actions/configure-aws-credentials@v4
       with:
         role-to-assume: arn:aws:iam::123456789012:role/github-actions-role
         aws-region: us-east-1
   ```

---

## 2. Real DevOps Scenario: Optimizing Build Cache & Docker Layer Storage

### Problem
An engineering team noticed that their Node.js application workflow took 5 minutes to run for every pull request. Most of the build time was spent running `npm install` and compiling image layers.

### Resolution
We resolved this by implementing npm package caching and Docker cache backends:

1. **Package Caching**:
   ```yaml
   - name: Setup Node
     uses: actions/setup-node@v4
     with:
       node-version: '18'
       cache: 'npm' # Automatically caches ~/.npm directory
   ```
2. **Docker Buildx GHA Cache Backend**:
   ```yaml
   - name: Build and Push Docker
     uses: docker/build-push-action@v5
     with:
       context: .
       push: true
       tags: my-image:latest
       cache-from: type=gha # Load cache from GitHub Actions cache storage
       cache-to: type=gha,mode=max # Save compiled cache back to GitHub Actions cache
   ```
3. **Result**: Build times dropped from 5 minutes to **45 seconds**, reducing computational runner hours.

---

## 3. Security Best Practices

1. **Pin Action Versions using Commit SHA**: Pin actions using their full 40-character commit SHA instead of branch tags (like `@v4`), preventing supply chain attacks if the action repository is compromised:
   ```yaml
   # Unsafe
   uses: actions/checkout@v4
   # Safe
   uses: actions/checkout@b4ffde65f46336ab88eb53be808477a3936bae11
   ```
2. **Restrict Secrets Exposure**: Never print secrets to console output or save them in debug log streams.
3. **Audit Third-Party Actions**: Only use actions published by verified creators or audited by internal security teams.

---

## 4. Performance Optimization

1. **Enforce Matrix Build Parallelism**: Run test suites across multiple Node.js versions or OS types in parallel using `strategy.matrix`.
2. **Clean Up Unused Cache Keys**: Keep cache stores compact to avoid hitting GitHub's 10GB-per-repository cache limit, which triggers automatic cache pruning.
3. **Limit Log Verbosity**: Avoid running compilers or linters in debug/verbose mode unless troubleshooting, reducing log file size and web browser render load.

---

## 5. Common Configuration Mistakes

* **Not setting Concurrency Limits**: Leaving multiple deployments workflows to run concurrently on the same target server, resulting in configuration conflicts.
* **Failing to restrict GITHUB_TOKEN Permissions**: Leaving the default token configured with broad read/write access, exposing the repository if a third-party dependency is compromised.
* **Using `latest` tag in composite actions**: Pinning dependencies to development tags instead of fixed releases, resulting in random failures when upstream packages update.
```
