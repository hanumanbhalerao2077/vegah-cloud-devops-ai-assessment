# Containers, Kubernetes and HA lab

Run the demo locally with `docker compose up --build` then open `http://127.0.0.1:8080/health`; stop with Ctrl+C and `docker compose down`. Requires a running Docker daemon. Compose configuration passed `docker compose config`; the Docker Engine named pipe denied access in the assessment execution context, so image/engine commands were not reported as run. See [WINDOWS_LOCAL_VERIFICATION.md](WINDOWS_LOCAL_VERIFICATION.md) for Windows/WSL diagnosis and exact follow-up commands.

Build image for local Kubernetes: `docker build -t vegah-ops-demo:local .`. For Kind, load it with `kind load docker-image vegah-ops-demo:local --name <cluster>`, then `kubectl apply -f kubernetes/app.yaml`; check `kubectl -n vegah-demo rollout status deploy/ops-demo`, `kubectl -n vegah-demo get pods,svc`, `kubectl -n vegah-demo logs deploy/ops-demo`, and `kubectl -n vegah-demo describe pod <pod>`. Helm: `helm lint helm/ops-demo`, `helm template demo helm/ops-demo`, then install only in a disposable local cluster using `helm upgrade --install demo helm/ops-demo`.

Rollback: after a bad image, inspect `kubectl rollout history deployment/ops-demo -n vegah-demo`; if the prior ReplicaSet is known good, run `kubectl rollout undo deployment/ops-demo -n vegah-demo` and verify rollout/readiness. Avoid relying on `:latest`; use immutable tags/digests in real workflows.

Failure practice:

1. **CrashLoopBackOff:** `kubectl describe pod`, `kubectl logs --previous`, inspect events, env/config/secret, dependency DNS/port, probe settings and resource/OOM status. Fix the cause then verify readiness.
2. **Node loss:** controller reschedules replicas only if capacity/scheduling constraints, healthy control plane/network, probes and disruption design permit. Service endpoints shift to ready pods. Local ephemeral data is lost; persistent volume durability/reattachment and database replication/backups are separate concerns.
3. **Bad image:** pin version, observe rollout, halt with `kubectl rollout undo`; validate readiness and application behavior.
4. **Configuration error:** compare mounted/env values with ConfigMap/Secret references; do not print secrets into logs.
5. **Dependency/network issue:** test service DNS and endpoints from a pod, inspect NetworkPolicy, Service selectors/ports and dependency health.

The manifest Secret is a placeholder, not encrypted merely by being a Kubernetes Secret. Use a real secret manager and encryption/RBAC in a real cluster. Two web replicas demonstrate workload continuity only; they do not create database HA, backups or DR.
