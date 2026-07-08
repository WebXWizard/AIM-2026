# 🐞 Kubernetes Troubleshooting Runbook

This document describes common Kubernetes errors, explains why they occur, and details step-by-step diagnostic and resolution actions.

---

## 1. Pod Stuck in `CrashLoopBackOff`

### Why the error occurs
The container starts, but crashes immediately due to application config errors, missing dependencies, or runtime exceptions. Kubernetes repeatedly attempts to restart it, increasing the wait time between retries.

### How to identify it
Checking pod status returns the error:
```text
NAME                     READY   STATUS              RESTARTS   AGE
webserver-7a8b-c         0/1     CrashLoopBackOff    4          5m
```

### How to resolve it
1. Check the container's stdout logs to locate application errors:
   ```bash
   kubectl logs webserver-7a8b-c
   ```
2. If the container crashes before printing logs, run a query on previous container instances:
   ```bash
   kubectl logs webserver-7a8b-c --previous
   ```
3. Inspect detailed lifecycle events:
   ```bash
   kubectl describe pod webserver-7a8b-c
   ```
4. Fix configuration parameters or environment variables in your deployment manifest.

---

## 2. Pod Stuck in `ImagePullBackOff` or `ErrImagePull`

### Why the error occurs
The worker node cannot download the container image because the image name is misspelled, the tag does not exist, or the registry requires authentication credentials that are missing in the cluster.

### How to identify it
Checking status returns:
```text
webserver-7a8b-c         0/1     ImagePullBackOff    0          2m
```
Running describe logs events:
```text
Warning  Failed  Failed to pull image "nginx:invalid-tag": rpc error: code = NotFound
```

### How to resolve it
1. Verify the image name and tag spelling in the manifest.
2. If pulling from a private registry (like ECR or Docker Hub private), configure an `imagePullSecrets` block in the pod spec referencing your registry credentials.

---

## 3. Container Terminated with `OOMKilled` (Exit Code 137)

### Why the error occurs
The container process consumed more memory than allowed by the `limits.memory` configuration in the deployment manifest. The kernel terminated the process (SIGKILL).

### How to identify it
Inspect the pod state:
```bash
kubectl get pod webserver-7a8b-c -o jsonpath='{.status.containerStatuses[0].lastState.terminated.reason}'
# Output: OOMKilled
```

### How to resolve it
1. Increase the memory limit configuration inside the deployment spec (e.g. increase limit from `128Mi` to `256Mi`).
2. Run profiler tests to check the application code for memory leaks.
```
