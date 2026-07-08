# ❓ Chapter 13 Interview Questions: Helm

This document compiles interview preparation assets, including mock interview QA, multiple-choice questions, theoretical questions, hands-on terminal tasks, and scenario-based troubleshooting questions.

---

## 1. Professional Interview Questions & Answers

### A. Basic Level

#### Q1. What is the difference between a Chart and a Release in Helm?
**Answer**:
* **Helm Chart**: A versioned package containing Kubernetes template blueprints, default variables (`values.yaml`), and metadata (`Chart.yaml`). It is a static, reusable package template.
* **Helm Release**: A running instance of a Helm Chart deployed inside a specific Kubernetes cluster namespace. You can run multiple releases (e.g. `web-dev`, `web-staging`) using the same underlying chart.

#### Q2. Explain the difference between `version` and `appVersion` in `Chart.yaml`.
**Answer**:
* **`version`**: The semver version of the **Chart package itself**. Incremented whenever you modify templates, settings, or parameters.
* **`appVersion`**: The version of the **application running inside the container** (e.g. Nginx `1.25.3` or Node app `2.0.4`). It has no impact on chart execution configurations.

---

### B. Intermediate Level

#### Q3. What happened to the Tiller component in Helm v3?
**Answer**:
* **Tiller** was the server-side daemon running inside Kubernetes clusters in Helm v2. It ran with root admin cluster privileges, presenting a security vulnerability.
* **Helm v3** removed Tiller completely, moving to a **client-only architecture**. The Helm CLI communicates directly with the Kubernetes API Server, using the user's local `kubeconfig` security context. This improves security and aligns with RBAC policies.

#### Q4. Explain the purpose of `templates/_helpers.tpl` in a Helm Chart.
**Answer**: `_helpers.tpl` is a helper file used to define **reusable named template blocks** (using the `define` keyword) and variables. These blocks are imported into manifest templates using the `include` function (e.g. `{{ include "chart.labels" . }}`). Any filename starting with an underscore (`_`) is ignored during manifest compilation.

---

### C. Advanced Level

#### Q5. How does Helm track release history, and how does it execute rollbacks?
**Answer**: Helm tracks release state by creating secure Kubernetes **Secrets** inside the deployment namespace:
1. Every time you run `helm install` or `upgrade`, Helm generates a new secret prefixed with `sh.helm.release.v1.<release-name>.v<revision>`.
2. The secret stores base64-encoded, gzipped JSON metadata containing the full chart layout, values, and deployed manifest states for that specific revision.
3. When you run `helm rollback <release> <revision>`, Helm retrieves the matching secret, extracts the manifests state, and calls the Kubernetes API Server to apply the rollback.

#### Q6. What is the difference between the `tpl` function and standard value interpolation?
**Answer**:
* **Standard Value Interpolation** (e.g. `{{ .Values.myvar }}`): Evaluates the variable literally, inserting the string value into the template.
* **`tpl` function** (e.g. `{{ tpl .Values.myvar . }}`): Directs the Helm engine to evaluate the string value *as a template itself*, resolving nested Go template variables defined inside the string value.

---

### D. HR & Scenario Level

#### Q7. A pipeline deploy fails, leaving the release in a `FAILED` state. Running upgrades returns errors: "another operation is in progress". How do you recover?
**Answer**:
1. **Identify Revision**: List releases to check the active state:
   ```bash
   helm list -a --namespace production
   ```
2. **Force Rollback**: Roll back to the last stable revision (e.g. revision 3) to clear the blocked lock state:
   ```bash
   helm rollback prod-web 3 --namespace production
   ```
3. **If blocked**, locate and delete the failed release secret manually using `kubectl delete secret` before retrying the upgrade.

---

## 2. Self-Assessment Questions

### A. 10 Multiple-Choice Questions (MCQs)
1. Which directory stores the template manifests inside a Helm Chart?
   * A) `vars/`
   * B) `templates/` (Correct)
   * C) `charts/`
   * D) `manifests/`
2. What happened to the Tiller server-side agent in Helm v3?
   * A) It was upgraded to JNLP
   * B) It was removed completely (Correct)
   * C) It was renamed to Helm Operator
   * D) It was moved to the kube-system namespace
3. Which file defines default variables parsed by templates?
   * A) `Chart.yaml`
   * B) `values.yaml` (Correct)
   * C) `config.xml`
   * D) `main.tf`
4. Which command compiles and prints manifests locally without modifying the cluster?
   * A) `helm lint`
   * B) `helm template` (Correct)
   * C) `helm install`
   * D) `helm validate`
5. How does Helm store release history metadata inside the cluster?
   * A) In etcd directly
   * B) In local files on the master node
   * C) In Kubernetes Secrets (Correct)
   * D) In config maps
6. What is the API version used in `Chart.yaml` for Helm v3 charts?
   * A) v1
   * B) v2 (Correct)
   * C) v3
   * D) apps/v1
7. What flag tells Helm to roll back changes automatically if an upgrade fails?
   * A) `--atomic` (Correct)
   * B) `--rollback`
   * C) `--force`
   * D) `--safe`
8. What keyword defines a reusable template block inside helper files?
   * A) `include`
   * B) `template`
   * C) `define` (Correct)
   * D) `block`
9. What command updates local indexes from remote repositories?
   * A) `helm repo add`
   * B) `helm repo update` (Correct)
   * C) `helm search`
   * D) `helm pull`
10. Which function allows parsing strings as templates at runtime?
    * A) `include`
    * B) `tpl` (Correct)
    * C) `quote`
    * D) `indent`

### B. 10 Theory Questions
1. Describe the client-only architecture of Helm v3.
2. Explain the difference between `version` and `appVersion` in `Chart.yaml`.
3. What is the role of `_helpers.tpl` files in code reuse?
4. How does Helm handle chart dependencies and sub-charts?
5. Describe the lifecycle revisions database model of Helm releases.
6. What is the purpose of the `NOTES.txt` file inside charts?
7. Explain what the `--wait` flag does during installations.
8. Describe how the `indent` function formats YAML structures.
9. Explain the difference between `helm upgrade --install` and `helm install`.
10. What is a dry-run flag and how does it differ from template commands?

### C. 10 Practical Terminal Tasks
1. Install Helm on a Linux workstation.
2. Add the official "bitnami" repository.
3. Update local repository cache indexes.
4. Search the registry for available PostgreSQL charts.
5. Create a new chart directory template named `web-app`.
6. Compile and debug templates locally using custom values.
7. Install a chart release named `dev-db` in namespace `development`.
8. List all active releases across all namespaces.
9. Roll back a release to revision 1.
10. Uninstall a release and delete its history secrets.

### D. 5 Scenario Questions
1. **Scenario**: You want to dynamically set a container image tag to matching your GitHub run ID when deploying in a pipeline. How do you pass this value to the command?
2. **Scenario**: You want to indent a multi-line ConfigMap string properly under a YAML block. What template functions do you combine?
3. **Scenario**: An upgrade fails due to a database migration timeout, and the release hangs in `FAILED` status. How do you clear this lock?
4. **Scenario**: You want to include a sub-chart dependency (like Redis) inside your web application chart. How do you configure this in `Chart.yaml`?
5. **Scenario**: You want to verify that a chart has no syntax errors before packaging it for distribution. What command do you use?
