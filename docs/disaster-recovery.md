# GridShield - Disaster Recovery Guide

## Overview

This document demonstrates how Kubernetes handles common failure scenarios in the GridShield application. These are college-level demonstrations, not enterprise DR solutions.

---

## Scenario 1: Backend Pod Failure

### What Happens
A backend pod crashes or is manually deleted.

### How to Simulate
```bash
# Delete a backend pod
kubectl delete pod -l app=backend --wait=false

# Watch recovery
kubectl get pods -w
```

### How Kubernetes Recovers
1. The Deployment controller detects the pod count is below the desired replicas (2).
2. It automatically schedules a new pod on an available node.
3. The Service routes traffic to the remaining healthy pod during recovery.

### Expected Recovery Time
- **Detection**: ~5 seconds (kubelet heartbeat)
- **New pod scheduling**: ~5-10 seconds
- **Container startup**: ~10-15 seconds
- **Total**: ~20-30 seconds

### Why This Works
- `replicas: 2` ensures at least one pod handles traffic during recovery
- `readinessProbe` prevents routing to a pod that isn't ready
- `livenessProbe` auto-restarts pods that hang

---

## Scenario 2: Node Failure

### What Happens
An entire Kubernetes worker node becomes unreachable.

### How to Simulate
```bash
# In AWS, stop an EC2 instance running a worker node
# Or in Minikube:
# kubectl cordon <node-name>
# kubectl drain <node-name> --ignore-daemonsets --delete-emptydir-data
```

### How Kubernetes Recovers
1. The node controller marks the node as `NotReady` after ~40 seconds.
2. After ~5 minutes (default `pod-eviction-timeout`), pods are evicted.
3. The scheduler places evicted pods on healthy nodes.
4. EKS Auto Scaling Group launches a replacement node.

### Expected Recovery Time
- **Node detection**: ~40 seconds
- **Pod eviction**: ~5 minutes
- **Pod rescheduling**: ~30 seconds
- **New node provisioning** (ASG): ~3-5 minutes
- **Total pod recovery**: ~6 minutes (on existing nodes)

### Why This Works
- EKS Node Group has `min_size: 1`, `max_size: 3`
- Pods have resource requests, so the scheduler knows where they fit
- Multiple replicas spread across nodes

---

## Scenario 3: Database Recovery

### What Happens
The PostgreSQL pod crashes and restarts.

### How to Simulate
```bash
# Delete the postgres pod
kubectl delete pod -l app=postgres

# Watch recovery
kubectl get pods -l app=postgres -w
```

### How Kubernetes Recovers
1. The Deployment creates a new PostgreSQL pod.
2. The PersistentVolumeClaim (PVC) preserves the database data.
3. PostgreSQL mounts the same volume and recovers.
4. Backend pods reconnect automatically (connection retry logic in app.py).

### Expected Recovery Time
- **New pod**: ~10 seconds
- **PostgreSQL startup**: ~5-10 seconds
- **Data recovery**: Instant (PVC preserved)
- **Backend reconnection**: ~15 seconds (retry interval)
- **Total**: ~30-40 seconds

### Data Loss
- **None** — PersistentVolumeClaim ensures data survives pod restarts.
- Data is only lost if the underlying storage (EBS volume) fails.

### Backup Strategy (Recommended)
```bash
# Manual backup
kubectl exec -it <postgres-pod> -- pg_dump -U gridshield gridshield > backup.sql

# Restore from backup
kubectl exec -i <postgres-pod> -- psql -U gridshield gridshield < backup.sql
```

---

## Scenario 4: Traffic Spike Handling

### What Happens
Sudden increase in API requests overwhelms the backend.

### How to Simulate
```bash
# Generate load using a simple loop
for i in $(seq 1 1000); do
  curl -s http://<backend-url>/api/substations > /dev/null &
done

# Or use Apache Bench
ab -n 1000 -c 50 http://<backend-url>/api/substations
```

### How Kubernetes Handles It
1. HPA monitors CPU usage of backend pods.
2. When average CPU exceeds 70%, HPA scales up.
3. New pods are created (up to `maxReplicas: 5`).
4. Traffic is distributed across all pods.
5. When load decreases, HPA scales back down.

### Check HPA Status
```bash
kubectl get hpa backend-hpa
# NAME          REFERENCE        TARGETS   MINPODS   MAXPODS   REPLICAS
# backend-hpa   Deployment/backend   45%/70%   2         5         2

# Watch scaling in real-time
kubectl get hpa -w
```

### Expected Scaling Time
- **Metric collection**: ~15 seconds (Prometheus scrape interval)
- **HPA evaluation**: ~15-30 seconds
- **Pod creation**: ~10-15 seconds
- **Total scale-up**: ~40-60 seconds

---

## Summary Table

| Scenario | What Fails | Recovery Mechanism | Recovery Time |
|----------|-----------|-------------------|---------------|
| Pod Failure | Single backend pod | Deployment controller recreates pod | ~20-30 seconds |
| Node Failure | Entire worker node | Scheduler + ASG replacement | ~6 minutes |
| Database Crash | PostgreSQL pod | PVC data preservation + auto-restart | ~30-40 seconds |
| Traffic Spike | Performance degradation | HPA auto-scaling (2 → 5 pods) | ~40-60 seconds |

---

## Key Kubernetes Features for DR

| Feature | Purpose |
|---------|---------|
| Deployments | Maintains desired pod count |
| ReplicaSets | Ensures N copies of a pod |
| PersistentVolumeClaims | Data survives pod restarts |
| Health Probes | Detects unhealthy pods |
| HPA | Auto-scales based on load |
| Services | Routes traffic to healthy pods |
| Node Groups (EKS) | Replaces failed nodes |

> **Note**: This is a demonstration-level DR strategy. Production environments would include multi-region deployment, automated backups, database replication, and chaos engineering tools like LitmusChaos.
