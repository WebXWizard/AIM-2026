# 📋 Kubernetes Revision Notes & Cheat Sheet

A concise quick-reference resource containing resource types, lifecycle stages, and kubectl commands.

---

## 1. Quick Revision Notes

* **etcd Database**: The single source of truth for the cluster. Never edit it manually.
* **Control Plane Services**: `kube-apiserver`, `etcd`, `kube-scheduler`, and `kube-controller-manager`.
* **Node Agents**: `kubelet` (coordinates container runtimes) and `kube-proxy` (coordinates iptables network routing).
* **Self-Healing**: If a pod crashes or is deleted, the replica controller manager automatically schedules a replacement to maintain the declared count.
* **CNI Network**: Assigns unique IPs to pods directly, removing the need for complex host port mappings.

---

## 2. Resources Quick Reference

* **Pod**: The smallest execution unit, hosting one or more containers.
* **Deployment**: Manages ReplicaSets and rollouts of stateless pods.
* **StatefulSet**: Manages stateful pods requiring stable names and persistent storage.
* **DaemonSet**: Runs exactly one pod replica on every node in the cluster.
* **Service**: Exposes pods via stable IPs/DNS (ClusterIP, NodePort, LoadBalancer).
* **ConfigMap / Secret**: Injects configuration variables and sensitive keys.

---

## 3. CLI Commands Reference

### Retrieving Information
* `kubectl get pods -n <ns>` - List all pods in a namespace.
* `kubectl get svc,deploy,nodes` - Get services, deployments, and nodes.
* `kubectl describe pod <name>` - Detailed metadata and lifecycle events.
* `kubectl top node` - Monitor CPU/RAM usage of worker hosts.

### Modifications & Logs
* `kubectl apply -f manifest.yaml` - Create/update resources.
* `kubectl delete -f manifest.yaml` - Delete resources.
* `kubectl logs -f <pod>` - Stream container logs.
* `kubectl exec -it <pod> -- sh` - Open an interactive shell inside a container.
* `kubectl scale deploy/<name> --replicas=5` - Scale pod replicas.
* `kubectl port-forward svc/<name> 8080:80` - Forward local port to service.

---

## 4. Summary

Kubernetes is the standard orchestration engine for containerized applications. By virtualizing VM pools, enforcing declarative states, and providing self-healing controls, it enables organizations to run scalable microservices reliably in production environments.
```
