# Windows local verification runbook

This runbook is for a normal Windows PowerShell session running as the same user who launched Docker Desktop. Do not run cloud commands. The commands below build a local image and create a disposable Kind cluster only after the Docker engine is accessible.

## 1. Diagnose Docker Desktop / WSL

In a fresh PowerShell opened from the Windows desktop (outside the restricted Codex command context), run:

```powershell
whoami
docker desktop status
docker context ls
docker info
wsl --version
wsl --list --verbose
```

The current assessment command environment could start Docker CLI but received `permission denied` for `npipe:////./pipe/docker_engine`. Setting `DOCKER_CONFIG` to an accessible temp directory removed the separate `.docker/config.json` read warning, but did not remove the named-pipe denial. Docker Desktop processes are present and `wsl --version` reports WSL 3.0.5. The shell's `wsl --status` attempt returned access denied. This does not establish whether the normal desktop PowerShell has the same restriction; run the checks above there first.

If Docker Desktop is stopped, launch it normally from Start and wait for **Engine running**, then retry `docker info`. If the engine is running but pipe access is denied, confirm `whoami` is the same Windows account that launched Docker Desktop and restart Desktop under that account. Check `docker context ls`; use the Desktop Linux context only if it is listed:

```powershell
docker context use desktop-linux
docker info
```

Do not change ACLs on named pipes or Docker folders. For an all-users install that needs privileged helper features, ask the Windows administrator to check whether the account needs `docker-users` membership. The administrator can inspect membership with:

```powershell
Get-LocalGroupMember -Group docker-users
```

Do not change group membership during this assessment without the candidate’s explicit approval. If an administrator believes membership is required, record the reason and request approval before changing it. Ordinary Docker Desktop startup does not always require that group; do not add the account speculatively. Docker's Windows permission requirements describe which users can access its named pipes and when the helper/group is needed: [Docker Desktop Windows permission requirements](https://docs.docker.com/desktop/setup/install/windows-permission-requirements/).

WSL version is installed. If `wsl --list --verbose` fails in your normal terminal, capture its exact error. If the distro or kernel needs updating, use the Microsoft documented commands only after saving work:

```powershell
wsl --update
wsl --shutdown
```

Restart Docker Desktop after WSL updates. `wsl --shutdown` stops running WSL distributions, so do not run it while unrelated WSL work is active. See [Microsoft WSL troubleshooting](https://learn.microsoft.com/windows/wsl/troubleshooting).

## 2. Build and check Compose

From the workspace root:

```powershell
Set-Location .\task-03-containers-kubernetes-ha
docker compose config
docker compose up --build -d
docker compose ps
Invoke-RestMethod http://127.0.0.1:8080/health
Invoke-RestMethod http://127.0.0.1:8080/ready
docker compose logs --no-color app
docker compose down
```

Expected health/readiness response is JSON with `status: ok`. If a step fails, save its actual output and inspect `docker compose logs app`; do not report a successful build unless the build completed. Compose binds only to loopback `127.0.0.1`.

## 3. Install/use Kind and Helm

The free Helm 4.3.3 CLI and Kind 0.33.0 CLI were installed from WinGet for local verification. Open a new PowerShell so the updated PATH is loaded, then:

```powershell
helm version
kind version
kubectl version --client
helm lint .\task-03-containers-kubernetes-ha\helm\ops-demo
helm template demo .\task-03-containers-kubernetes-ha\helm\ops-demo --set ingress.enabled=false
```

These chart checks are local and do not need Docker or a cluster. For a local cluster, Docker must work first:

```powershell
kind create cluster --name vegah-local
Set-Location .\task-03-containers-kubernetes-ha
docker build -t vegah-ops-demo:local .
kind load docker-image vegah-ops-demo:local --name vegah-local
kubectl apply -f .\kubernetes\app.yaml
kubectl -n vegah-demo rollout status deployment/ops-demo --timeout=120s
kubectl -n vegah-demo get pods,svc
kubectl -n vegah-demo port-forward service/ops-demo 8080:80
```

In a second PowerShell verify `Invoke-RestMethod http://127.0.0.1:8080/health`. The manifest's Ingress needs an ingress controller; port-forwarding tests the Service without one.

For a controlled rollback exercise, after the healthy rollout, use a deliberately unavailable local tag, observe the failed rollout, then immediately roll back and confirm health:

```powershell
kubectl -n vegah-demo set image deployment/ops-demo app=vegah-ops-demo:missing-test-tag
kubectl -n vegah-demo rollout status deployment/ops-demo --timeout=45s
kubectl -n vegah-demo rollout undo deployment/ops-demo
kubectl -n vegah-demo rollout status deployment/ops-demo --timeout=120s
```

The deliberately bad image step should fail and can leave pods waiting until rollback. Run this only on the disposable local Kind cluster. Afterwards remove it with `kind delete cluster --name vegah-local`.

For a Helm installation instead of manifest deployment:

```powershell
helm lint .\helm\ops-demo
helm template demo .\helm\ops-demo --set ingress.enabled=false
helm upgrade --install demo .\helm\ops-demo --namespace vegah-demo --create-namespace --set ingress.enabled=false
kubectl -n vegah-demo rollout status deployment/demo --timeout=120s
helm history demo -n vegah-demo
helm rollback demo 1 -n vegah-demo
```

Do not install both Kind and Minikube for this exercise; Kind is installed. Minikube is an alternative only if Kind is unavailable. No cluster has been created yet.
