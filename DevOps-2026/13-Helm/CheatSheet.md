# 📋 Helm Revision Notes & Cheat Sheet

A concise quick-reference resource containing template functions, release scopes, and registry CLI parameters.

---

## 1. Quick Revision Notes

* **Helm = K8s Package Manager**: Simplifies Kubernetes application lifecycle steps (install, upgrade, rollback).
* **Values File hierarchy**: `values.yaml` holds defaults; custom values files override defaults at runtime.
* **Go Templates**: Uses double curly braces `{{ }}` for variable injection and logical blocks.
* **Namespace Scope**: Helm tracks release revisions via Kubernetes Secrets scoped inside the target namespace.
* **Tiller Removal**: Helm v3 is completely client-only, removing Tiller for security and native RBAC compatibility.

---

## 2. Template Functions Quick Reference

### Formatting & Strings
* `quote` - Wraps value in double quotes: `{{ .Values.name | quote }}`.
* `default` - Sets default fallback if variable is empty: `{{ .Values.tag | default "latest" }}`.
* `indent` - Indents block by N spaces: `{{ .Values.config | indent 4 }}`.
* `nindent` - Indents block and prepends a new line: `{{ .Values.config | nindent 4 }}` (preferred).

### Control Structures (If/Else)
```yaml
{{- if .Values.ingress.enabled }}
# Ingress manifest block
{{- else }}
# Fallback block
{{- end }}
```
*Note: Using a hyphen `{{-` trims whitespace from that side.*

---

## 3. CLI Commands Reference

* **Create Chart skeleton**:
  ```bash
  helm create <chart-name>
  ```
* **Install Release**:
  ```bash
  helm install <release-name> <chart-path> -f <values-file>
  ```
* **Upgrade Release**:
  ```bash
  helm upgrade <release-name> <chart-path> --install
  ```
* **Rollback Release**:
  ```bash
  helm rollback <release-name> <revision-number>
  ```
* **Check Status History**:
  ```bash
  helm history <release-name>
  ```
* **Uninstall Release**:
  ```bash
  helm uninstall <release-name>
  ```
* **Test syntax linting**:
  ```bash
  helm lint <chart-path>
  ```

---

## 4. Summary

Helm is the standard package manager for Kubernetes. By separating template layouts from runtime values and tracking release histories natively, it allows DevOps teams to standardize application deployments, manage complex multi-resource stacks, and automate rollbacks.
```
