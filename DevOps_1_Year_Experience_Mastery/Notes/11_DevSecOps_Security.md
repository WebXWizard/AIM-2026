# 🛡️ Module 11: Security & DevSecOps (1-Year Mastery)

---

## 1. Concept Explanation
DevSecOps integrates security practices directly into the DevOps lifecycle. Instead of auditing security checks manually at the end of a release, security scanning is automated inside the CI/CD pipeline (shifting security left) to catch bugs, dependency vulnerabilities, and credential leaks early.

---

## 2. Architecture
Security scanning tools are integrated directly into the automated build pipeline stages:

```
[Git Push] ---> [Code Scan: SonarQube] ---> [Dependency Scan: OWASP] ---> [Image Scan: Trivy] ---> [Secure Deploy]
```

---

## 3. Hands-on Practical
### Key Security Commands
* **Vulnerability Scanning (Trivy):**
  ```bash
  trivy image nginx:alpine              # Scan Docker image for CVEs
  trivy fs /path/to/project             # Scan directory files for vulnerabilities
  ```
* **Credential Scanner (Gitleaks):**
  ```bash
  gitleaks detect --source=. --verbose  # Scan directory for hardcoded secrets
  ```

---

## 4. Production Scenario
### Incident: "Security team flags a critical CVE vulnerability in production containers."
* **Resolution:**
  1. Use Trivy to identify the vulnerable package inside the image.
  2. Update the Dockerfile base image to a patched version (e.g. update Alpine tag version).
  3. Re-run the automated CI/CD pipeline.
  4. Ensure Trivy scans are integrated into the pipeline build stage to fail builds if vulnerabilities breach a designated severity threshold (e.g. Critical).

---

## 5. Interview Preparation
### Q1: How do you secure Docker images?
* Use minimal base images (like Alpine or distroless), run containers using a non-root `USER`, scan images for vulnerabilities using Trivy, and avoid storing secrets in Dockerfiles.

### Q2: What is SonarQube and how is it used?
* SonarQube is an open-source static code analyzer. It integrates with pipelines to inspect code quality, security hotspots, code coverage, and bugs before code merges.

---

## 6. Resume Preparation
* **Resume Point:** "Integrated automated security scans (Trivy, SonarQube) in GitHub Actions pipelines, shifting security left and catching code vulnerabilities before staging deployments."
* **Project Idea:** Pipeline automatically scanning Node dependencies for CVEs and blocking builds on critical alerts.

---

## 7. Common Mistakes
* **Committing plain-text secrets:** Pushing `.env` or configurations containing DB keys to public repositories. Use Vault or Secret Managers instead.
* **Ignoring security gate alerts:** Allowing pipelines to succeed despite vulnerability alerts. Configure pipeline steps to exit with status code 1 if critical issues are found.

---

## 8. DevOps Engineer Perspective
* **Monitoring:** Audit logs, trace unauthorized IAM policy changes, and trace security alarms via AWS CloudTrail.
* **Security:** Limit access to systems using Least Privilege Access policies.
* **Scalability & HA:** Keep secure databases in private subnets, routing traffic through NAT Gateways for outbound access.

---

## 9. Mini Project: Local Trivy Scanner Setup
Scan a local Dockerfile directory for security vulnerabilities:
1. Install Trivy (or use its Docker container image to scan):
   ```bash
   docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v $(pwd):/src aquasec/trivy fs /src
   ```
2. Inspect the scan output report for dependency warnings and configuration recommendations.

---

## 10. Cheat Sheet
* `Shift Left`: Integrating security checks early in the development lifecycle rather than after deployment.
* `Trivy`: A simple, comprehensive vulnerability scanner for containers and filesystems.
* `SonarQube`: Static application security testing (SAST) tool evaluating code quality metrics.
