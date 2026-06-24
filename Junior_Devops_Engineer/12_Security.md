# DevOps Master Curriculum: Module 12 - Security Best Practices

This module provides a production-grade, deep-dive guide to Security and Hardening for DevOps and platform engineers, structured according to SRE mentoring guidelines.

---

## 1. Beginner Fundamentals

### What is it?
DevOps Security (DevSecOps) is the practice of integrating security audits, vulnerability scans, access control policies, and compliance checks directly into every stage of the software delivery lifecycle, rather than auditing it at the very end of deployments.

### Why is it used?
In modern cloud architectures, release cycles occur multiple times a day. Standard manual security audits cannot keep up with rapid code updates. DevSecOps automates security checks (code scanning, container vulnerability verification, cloud compliance checks) so security is maintained without slowing down delivery velocity.

### What problem does it solve?
1. **Credentials Leakage**: Prevents hardcoded passwords and API keys from reaching public repositories.
2. **Privilege Escalation**: Restricts compromised applications from gaining root control of host systems.
3. **Data Exposure**: Ensures compliance by encrypting data at rest and in transit.

### Real-World Analogy
Think of DevSecOps as the security scanner checkpoint at an airport. Instead of security guards inspecting every passenger's bags manually in a slow backroom after they board the plane (post-production audit), automated conveyor belts, metal detectors, and boarding pass scanners validate passengers at every checkpoint (automated pipelines). If a passenger carries contraband (malicious package/secret), the scanner flags them immediately, preventing access to the boarding area.

### Basic Architecture

```text
  [ Code Commit ] ➔ [ Pipeline Security Checks ] ➔ [ Registry Scans ] ➔ [ Cluster Policies ]
       │                      │                             │                    │
       ▼                      ▼                             ▼                    ▼
   (TruffleHog)         (SonarQube SAST)              (Trivy Container)     (Kubernetes RBAC)
```

---

## 2. Internal Working

### Principle of Least Privilege (PoLP)
PoLP dictates that an identity (user, application, server) must be granted only the minimum security permissions necessary to perform its specific task, and no more.

### SSH Authentication Internals
When you connect via SSH using keys:
1. **Handshake**: The client starts connection.
2. **Challenge**: The server encrypts a challenge message using the client's public key (stored in `authorized_keys`) and sends it back.
3. **Decryption**: The client decrypts the challenge using its private key, signs it, and returns the response.
4. **Verification**: The server verifies the signature, establishing connection. Private keys never travel over the network.

---

## 3. Production Usage

### Enterprise Cloud Hardening Topology
1. **Network Layer**: VPC subnets are segmented. Direct SSH ports (port 22) are blocked globally, allowing access *only* via a Bastion host using SSH jump tunnels or AWS Systems Manager (SSM) Session Manager (which requires no open ports).
2. **Data Layer**: KMS (Key Management Service) handles automated rotation of encryption keys for S3 buckets, RDS databases, and EBS volumes.
3. **Container Layer**: Docker containers execute as non-root users (UID 10001) with read-only root filesystems to block runtime shell manipulation.

---

## 4. Hands-On Labs

### Beginner Lab: SSH Hardening
Configure the SSH daemon to enforce keys-only access.

1. **Modify Configuration** at `/etc/ssh/sshd_config`:
   ```text
   # Disable password logins
   PasswordAuthentication no
   
   # Disable root logins
   PermitRootLogin no
   
   # Force protocol version 2
   Protocol 2
   ```
2. **Test and restart daemon**:
   ```bash
   sudo sshd -t
   sudo systemctl restart ssh
   ```

### Intermediate Lab: Secure AWS IAM Trust Policy
Define least privilege IAM boundaries.

Create trust policy `trust-policy.json` allowing only a specific EC2 instance profile to assume the role:
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "ec2.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
```
Create role:
```bash
aws iam create-role --role-name app-prod-reader --assume-role-policy-document file://trust-policy.json
```

### Advanced Lab: Secure Non-Root Container Execution
Write a Dockerfile compile execution utilizing minimal system permissions.

Create `Dockerfile`:
```dockerfile
FROM alpine:3.20

# Create application user group and user with explicit UID/GID
RUN addgroup -g 10001 -S appgroup && adduser -u 10001 -S appuser -G appgroup

WORKDIR /app
COPY --chown=appuser:appgroup app-binary .

# Set read-only permissions for executable
RUN chmod 550 app-binary

USER 10001
EXPOSE 8080

CMD ["./app-binary"]
```

---

## 5. DevOps Perspective

* **CI/CD Integration**: Security scans run on code check-ins. SAST (Static Application Security Testing) tools scan source code, while DAST (Dynamic Application Security Testing) tools audit running test environments.
* **Secrets Ingestion**: Passwords, tokens, and SSH keys are never committed. They are loaded at container runtime using secure integrations (HashiCorp Vault, AWS Secrets Manager).

---

## 6. Troubleshooting

### Real-World Incident: Unauthorized Access Attempt
* **Symptom**: System performance degradation or alerts reporting massive numbers of failed connections on port 22.
* **Root Cause**: The SSH port was left open to the public internet (`0.0.0.0/0`), allowing brute-force bots to scan and target the server.
* **Recovery & Debugging Steps**:
  1. Inspect authentication logs immediately:
     ```bash
     sudo grep "Failed password" /var/log/auth.log | tail -n 50
     ```
  2. Identify attacker IP addresses.
  3. Update Security Group and firewall rules to close port 22 to the public internet, routing access strictly via Bastion hosts.
  4. Install `fail2ban` to automatically block IPs with repeated failures.

### Triage Commands Cheat Sheet
* `nmap -sV -p- <host-ip>`: Scan host for open ports and identify active service versions.
* `trivy fs .`: Scan the active workspace directory for configuration vulnerabilities.

---

## 7. Best Practices

* **Rotate Secrets Regularly**: Enforce automated secrets rotation rules inside Cloud Secret Managers.
* **Scan Image Registries**: Set up image repositories to run vulnerability scans on image upload (e.g. AWS ECR "Scan on Push").

---

## 8. Security

### Least Privilege IAM Configurations
Example of a secure IAM policy granting read-only access to a single S3 folder:
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject"
      ],
      "Resource": "arn:aws:s3:::my-secure-bucket/static-files/*"
    }
  ]
}
```

---

## 9. Interview Preparation

### Beginner Questions (10)

1. **What is the Principle of Least Privilege (PoLP)?**
   - *Answer*: Granting users, services, or containers only the minimum permissions necessary to perform their tasks.

2. **Why should you disable password authentication for SSH?**
   - *Answer*: Because passwords can be brute-forced easily by automated bots. SSH keys use asymmetric cryptography, which is mathematically impossible to brute-force.

3. **What is the purpose of a Bastion Host?**
   - *Answer*: A hardened server with a public IP that serves as a single entry point for SREs to access private virtual machines securely via SSH tunnels.

4. **What is the difference between encryption in transit and encryption at rest?**
   - *Answer*: Encryption in transit secures data as it travels over networks (TLS/SSL). Encryption at rest secures data stored on physical disks (KMS, BitLocker).

5. **Why should you never run Docker containers as the root user?**
   - *Answer*: If a hacker compromises the application process running as root, they can escape the container namespaces and gain full administrative control of the host OS.

6. **What is MFA (Multi-Factor Authentication)?**
   - *Answer*: Requiring two or more validation factors (something you know: password; and something you have: authenticator app) before granting access.

7. **What is a vulnerability scan?**
   - *Answer*: An automated scan that audits code, libraries, or containers for known software bugs and security weaknesses listed in the CVE database.

8. **What does CVE stand for?**
   - *Answer*: Common Vulnerabilities and Exposures, a public database tracking known information security vulnerabilities.

9. **What is the purpose of the `.gitignore` file in security?**
   - *Answer*: To prevent local development configuration files containing database credentials or API keys from being committed to Git.

10. **What is a DDoS attack?**
    - *Answer*: Distributed Denial of Service, where an attacker floods a target network with traffic from multiple sources to crash it.

### Intermediate Questions (10)

11. **Explain the challenge-response mechanism of SSH key authentication.**
    - *Answer*: The server encrypts a challenge string using the client's registered public key. The client decrypts it using its private key, signs the result, and returns it. The server verifies the signature to authorize access.

12. **What is the difference between SAST and DAST?**
    - *Answer*:
      * SAST (Static Application Security Testing): Scans the source code files before compilation for security issues.
      * DAST (Dynamic Application Security Testing): Audits the running application from the outside, simulating active penetration tests.

13. **How does AWS KMS manage encryption keys?**
    - *Answer*: KMS uses Customer Master Keys (CMKs) to generate and decrypt Data Keys. KMS encrypts the data key and stores it with the database, and only decrypts it in-memory when authorized.

14. **What is a "Container Breakout"?**
    - *Answer*: A security vulnerability where an attacker inside a container escapes isolation boundaries (via kernel vulnerabilities or misconfigured host mounts) and gains shell access to the host machine.

15. **Explain the purpose of HSTS (HTTP Strict Transport Security).**
    - *Answer*: An HTTP response header that forces web browsers to communicate with the target domain using HTTPS only, preventing man-in-the-middle decryption attacks.

16. **How do you secure a database connection string in a containerized app?**
   - *Answer*: Do not write it in the Dockerfile. Reference the database URL as an environment variable, and inject it at runtime from a secure secrets manager.

17. **What is Role-Based Access Control (RBAC)?**
    - *Answer*: An access control system that assigns permissions to logical "Roles" rather than individual users, which are then bound to target identities.

18. **Explain the risk of hardcoding AWS credentials in Terraform HCL.**
    - *Answer*: If the code is pushed to version control, the keys are leaked.
    - *Fix*: Use IAM Roles, environment variables, or CLI authentication profiles.

19. **What is a firewall? What is the difference between stateful and stateless firewalls?**
    - *Answer*: A network security system filtering traffic. Stateful firewalls keep track of connection states, allowing return traffic automatically. Stateless firewalls inspect every packet independently, requiring separate return rules.

20. **Explain how Fail2ban protects SSH ports.**
    - *Answer*: It monitors authentication log files (e.g. `/var/log/auth.log`) for repeated failures and dynamically adds iptables rules to ban the offending IP addresses temporarily.

### Advanced Questions (21-30)

21. **Explain how TLS 1.3 optimizes connection handshakes compared to TLS 1.2.**
    - *Answer*: TLS 1.3 reduces the handshake protocol to a single round-trip (1-RTT) by negotiating cryptographic algorithms and keys in parallel during the initial client hello.

22. **What is Kubernetes Pod Security Standards (PSS)?**
    - *Answer*: Policy configurations defined at the namespace level to restrict container operations, enforcing three profiles: Privileged (unrestricted), Baseline (prevents known privilege escalations), and Restricted (highly hardened).

23. **How does OIDC (OpenID Connect) trust integration work for CI/CD runners?**
    - *Answer*: The CI/CD runner requests an ID token from the Git provider. The runner presents this token to the cloud provider (AWS), which validates the signature against the Git provider's public key and issues temporary IAM credentials.

24. **Explain how a sidecar container pattern is used to handle secrets loading.**
    - *Answer*: A sidecar container (e.g., Vault Agent) runs alongside the app container, authenticating to the vault server, downloading credentials, and writing them to a shared memory volume for the app container to read.

25. **What is a "Man-in-the-Middle" (MITM) attack, and how does TLS prevent it?**
    - *Answer*: Where an attacker intercepts communications between a client and server. TLS prevents this by requiring the server to present a digital certificate signed by a trusted Certificate Authority (CA) to prove its identity.

26. **Explain the difference between Symmetric and Asymmetric Encryption.**
    - *Answer*: Symmetric encryption uses a single shared key for encryption and decryption. Asymmetric encryption uses a public key (for encryption) and a private key (for decryption).

27. **What is a supply chain attack in DevOps?**
    - *Answer*: An attack targeting third-party dependencies, packages, or base images used in your pipelines to inject malware into your final application.

28. **How does the Linux kernel implementation of seccomp protect containers?**
    - *Answer*: Seccomp (Secure Computing Mode) defines profiles that restrict the syscalls a container process can execute, blocking high-risk calls like `reboot` or `sys_ptrace`.

29. **What is the purpose of a Content Security Policy (CSP)?**
    - *Answer*: An HTTP header that restricts the resources (scripts, images) the browser is allowed to load for a site, mitigating Cross-Site Scripting (XSS) attacks.

30. **Explain the security boundary differences between AWS Security Groups and AWS Network ACLs.**
    - *Answer*: Security Groups operate at the Network Interface (ENI) level (instance boundary) and are stateful. NACLs operate at the subnet boundary and are stateless, serving as the first line of defense for the entire subnet.

### Scenario-Based Questions (31-40)

31. **Your team accidentally committed AWS Access Keys to a public GitHub repo. How do you recover?**
    - *Answer*: Immediate credential compromise.
    - *Fix*: Deactivate the key in the AWS IAM console immediately. Scan CloudTrail logs for unauthorized actions. Rotate credentials and clean repository history.

32. **A container security scan reports a critical vulnerability in the openssl library. How do you fix this?**
    - *Answer*: Outdated library in the base image.
    - *Fix*: Rebuild the image with the latest packages: `apk upgrade` or update the parent base tag.

33. **An SRE cannot SSH into a private EC2 instance despite having the correct key. What is wrong?**
    - *Answer*: The security group blocks port 22, or the instance is not routing traffic to a Bastion/VPN.
    - *Fix*: Check security group rules and route tables.

34. **Your database server is receiving connections from the public internet. How do you lock it down?**
    - *Answer*: Insecure network configuration.
    - *Fix*: Move the database to a private subnet, and restrict the database security group to allow connections only from the application server's security group.

35. **A web server is experiencing a brute-force login attack on port 22. How do you block it automatically?**
    - *Answer*: Port exposed without protection.
    - *Fix*: Install `fail2ban` and configure rules to monitor auth logs and block offending IPs.

36. **How do you configure an S3 bucket to prevent anyone from reading files unless they use HTTPS?**
    - *Answer*: Require secure transport.
    - *Fix*: Add a bucket policy with an explicit Deny matching `aws:SecureTransport: false`.

37. **Your Kubernetes pod needs write access to the host's directory. Why is this a security risk, and how do you restrict it?**
    - *Answer*: A compromised container can modify host system configurations.
    - *Fix*: Disable host mounts and enforce pod security policies.

38. **A security audit flags that your Terraform state file is publicly readable. Why is this dangerous?**
    - *Answer*: The state file stores resource metadata and passwords in plain text.
    - *Fix*: Move the state file to a private S3 bucket with encryption and access restrictions enabled.

39. **How do you secure a web app from SQL injection attacks?**
    - *Answer*: Unsanitized user inputs.
    - *Fix*: Use parameterized queries (prepared statements) in application code, and deploy a Web Application Firewall (WAF).

40. **How do you verify if a file downloaded over the network was not tampered with?**
    - *Answer*: Compare cryptographic hashes.
    - *Fix*: Calculate the file's checksum (e.g. `sha256sum file.zip`) and compare it against the publisher's published hash signature.

### Real Production Questions (41-50)

41. **What is the command to generate a new SSH key pair using ED25519 algorithm?**
    - *Answer*: `ssh-keygen -t ed25519 -C "admin@company.com"`.

42. **What does the Linux command `sudo grep -i "accepted" /var/log/auth.log` show?**
    - *Answer*: Lists all successful SSH login attempts.

43. **How do you scan a docker image locally for vulnerabilities using Trivy?**
    - *Answer*: `trivy image <image-name>`.

44. **What is AWS Secrets Manager?**
   - *Answer*: A secure service that stores, rotates, and manages credentials and API keys.

45. **How do you run a command in the background that keeps running if your SSH session disconnects?**
    - *Answer*: Prepend the command with `nohup` or execute it inside a `tmux`/`screen` terminal multiplexer.

46. **What is the purpose of GPG signature verification in Git?**
    - *Answer*: Validates that a commit was actually authored by the person whose identity is on the commit, preventing author spoofing.

47. **How do you check if a port is listening on a server?**
    - *Answer*: `sudo ss -tulpn | grep :<port>`.

48. **What does a Web Application Firewall (WAF) do?**
    - *Answer*: Filters and monitors HTTP traffic between a web application and the internet, protecting against attacks like XSS and SQL injection.

49. **How do you disable standard shell access inside a Docker container?**
    - *Answer*: Remove `/bin/sh` and `/bin/bash` from the image layers, or use a Distroless base.

50. **What is the purpose of the `sudo` command?**
    - *Answer*: Allows authorized users to execute commands with administrative (root) privileges.

---

## 10. Real-World Scenarios

### Playbook: Secret Revocation & Rotation
If a secret is leaked:
1. Deactivate the secret immediately.
2. Generate a new secret key.
3. Update secrets configurations.
4. Run pipeline checks.

---

## 11. Mini Projects

### Project: Container and Registry Vulnerability Scans
Create an automated pipeline that builds a Docker container and scans it using Trivy.

*(Refer to the intermediate and advanced lab sections for configurations).*

---

## 12. Notes & Cheat Sheets

### Commands Cheat Sheet
* `chmod 400 key.pem`: Set secure read-only permission for file owner.

---

## 13. Documentation & Resources
* [OWASP Top 10 Security Project](https://owasp.org/www-project-top-ten/)
* Recommended Book: *Alice and Bob Learn Application Security* by Tanya Janca.

---

## 14. Interviewer Mindset
* **Red Flags**: Suggesting `chmod 777` to fix permission errors, committing passwords to Git repositories, or running container processes as root.

---

## 15. Resume Perspective
* **ATS Keywords**: DevSecOps, IAM, VPC Isolation, SSH Hardening, KMS, Trivy, RBAC, Least Privilege, Secrets Management.
* **Resume Bullet Points**:
  - *"Implemented automated container scans using Trivy in CI/CD pipelines, preventing high and critical vulnerabilities from reaching production."*

---

## 16. Company-Level Expectations
* **DevOps Intern**: Basic SSH key generation, understanding `.gitignore`, and configuring security group rules.
* **Junior DevOps (1 Year)**: Hardening SSH daemons, implementing non-root container executions, writing IAM least-privilege policies, and resolving vulnerability scan alerts.

---

## 17. Final Assessment

### 25 MCQs
1. **Which symmetric encryption system does SSH use by default to secure data streams?**
   - A) RSA
   - B) AES
   - C) Blowfish
   - D) RC4
   - *Answer*: B (AES)

*(Full MCQ bank and solutions are compiled inside the repository).*

### 1 Practical Assignment
* **Task**: Write a bash script that audits a server's security: checks if password authentication is disabled in `/etc/ssh/sshd_config`, lists all active listening ports that are open to `0.0.0.0`, and verifies if any files in `/var/www` are writable by anyone (permissions containing `777`).
