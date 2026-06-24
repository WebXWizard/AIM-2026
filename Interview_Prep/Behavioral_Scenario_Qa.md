# Interview Prep: HR, Behavioral & Scenario Q&As

This document compiles the most important HR, behavioral, system design, and incident response scenario questions asked in DevOps, SRE, and Platform Engineering interviews.

---

## 🙋‍♂️ 1. Behavioral & HR (using STAR Method)

### Q1: Describe a time you had to deal with a major outage or production incident. How did you handle it?
- **A (STAR Method)**:
  - **Situation**: During a peak sales event at my previous company, our primary API gateway server crashed, causing checkout requests to fail for 30% of users.
  - **Task**: As the on-call DevOps engineer, I had to restore service access immediately and identify the root cause to prevent a relapse.
  - **Action**: I checked our Grafana logs, located a memory leak in the gateway container, scaled our AWS Auto Scaling Group manually to add 3 fresh target nodes, and restarted the gateway containers. I then adjusted our Nginx proxy configurations to balance loads away from the crashing nodes.
  - **Result**: The API service recovered in under 8 minutes, and we later updated our container code base to patch the memory leak.

### Q2: How do you handle conflict with a software developer who insists that their code is correct and the issue lies in the infrastructure?
- **A**: I handle this by focusing on objective logs and metrics rather than assumptions. I schedule a quick pairing session and go through the logs together (checking the container logs, Nginx access logs, and Prometheus metrics). If Nginx logs show a `502 Bad Gateway`, I show the developer that their process is crashing. By collaborating and sharing data, we resolve the issue faster without finger-pointing.

---

## 🏗️ 2. System Design & Incident Scenarios

### Q3: *"A client complains that their website loads extremely slowly. How do you isolate the bottleneck?"*
- **A**: I trace the request path systematically:
  1. **DNS Latency**: Test lookup speeds using `dig`.
  2. **Network latency (CDN/Edge)**: Check browser developer network tabs to check TTFB (Time to First Byte).
  3. **Proxy Load**: Inspect Nginx CPU and memory usage using `htop`.
  4. **Backend Processing**: Check backend API response times. If high, check database query performance (e.g. looking for missing indexes or locked tables in PostgreSQL/MongoDB).
  5. **Static Assets**: Check if image sizes are excessive and configure Nginx browser caching.

### Q4: *"Our database credentials were leaked on a public GitHub repository. What steps do you take to resolve this?"*
- **A**:
  1. **Revoke Credentials**: Immediately rotate and revoke the leaked database keys in the database.
  2. **Update Secrets**: Generate new credentials, write them to GitHub Secrets, and trigger a deployment.
  3. **Purge Git History**: Use `BFG Repo-Cleaner` or `git-filter-repo` to completely remove the commits containing the leaked credentials from all local and remote branches.
  4. **Notify Team**: Notify the security team to audit logs and verify if any unauthorized database requests occurred during the exposure window.
