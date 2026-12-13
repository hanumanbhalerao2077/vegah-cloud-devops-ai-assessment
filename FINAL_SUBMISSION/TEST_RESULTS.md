# Test and Validation Results

**Latest recorded run:** 2026-12-14, local workstation. No cloud resources or SAP system were used.

## Passed

- `./run-tests.ps1` — **25 tests passed**: Task 3 HTTP app (2), Task 4 EKS simulation (11), Task 6 local prototype (12).
- `terraform fmt -check -recursive task-02-aws-azure-infrastructure\terraform` — exit code 0.
- AWS `terraform init -backend=false -input=false` — provider initialized locally; AWS provider v5.100.0 installed and lock file generated.
- AWS `terraform validate` — **Success! The configuration is valid.**
- Azure `terraform init -backend=false -input=false` — provider initialized locally; AzureRM v3.117.1 installed and lock file generated.
- Azure `terraform validate` — **Success! The configuration is valid.**
- `docker compose config` from Task 3 — exit code 0; Compose configuration rendered successfully.
- Helm v4.3.3 `helm lint task-03-containers-kubernetes-ha\helm\ops-demo` — **1 chart linted, 0 failed**. Helm notes an optional chart icon is recommended.
- Helm v4.3.3 template rendering with `--set ingress.enabled=false` — completed successfully.
- Kind v0.33.0 CLI version check and kubectl v1.36.1 client version check — passed.
- Minikube was not found; Kind was selected as the single local-cluster option.
- Python `compileall` for Tasks 3, 4 and 6 — completed successfully in an earlier pass.

## Live Task 6 smoke

Started with Python 3.12.10, loopback-only at `127.0.0.1:8000`, using a SQLite database in `%TEMP%`.

- `GET /health` returned `ok`; dashboard returned HTTP 200.
- Five synthetic events produced four incident groups, displaying systems S4D, S4D, S4Q and S4P.
- A fresh SQLite connection observed stored incidents; audit endpoint returned five rows; ITSM JSON export returned four records.
- Browser interaction processed the synthetic sample events and displayed evidence separately from unconfirmed hypotheses. After fixing the incident-system label, automated API/UI asset tests and live API checks passed.
- Simulated action requests are audit-only and never execute remediation.

Task 6 detailed presentation steps are in `../task-06-ai-ops-prototype/DEMO_GUIDE.md`. The application is a synthetic, rule-based local teaching prototype, not connected to SAP or a real ITSM system.

## Blocked or not run

- Docker CLI can render Compose, but Docker API access to `npipe:////./pipe/docker_engine` returned **permission denied** from this restricted execution context, even after an accessible temporary `DOCKER_CONFIG` removed the separate config-file warning. Docker Desktop processes are present. WSL `--version` works (v3.0.5); `wsl --status` returned access denied in this context. The normal desktop user's permissions must be checked by running `docker info` outside the restricted context. Image build, Compose runtime/health checks, Kubernetes deployment/rollout/rollback and Kind cluster creation were not run.
- Helm lint/render and Kind CLI checks passed. No cluster exists. `kubectl create --dry-run=client` could not complete because it attempted API discovery from the absent default `localhost:8080` cluster. The Kubernetes manifest was not applied or schema-validated against an API server.
- Terraform `validate` is syntax/provider-schema validation only. No `terraform plan`, `apply` or `destroy` was run. The AWS scaffold has no default AMI; supply a verified regional AMI before any future plan.
- Ollama is not installed; only its mocked offline fallback test passed.
- No AWS/Azure subscription, credentials, EKS cluster or SAP environment was used.

The passing checks above do not prove candidate authorship, prior internship execution, cloud deployment, SAP operation or production readiness. No screenshots are included.


## Latest Terraform rerun attempt

On 2026-12-13, a later attempt to rerun `terraform fmt -check -recursive ...` from the restricted command context failed before Terraform started: Windows returned `Access is denied` while launching `terraform.exe`. This is an execution-context blocker, not a Terraform validation error. The earlier successful `fmt -check`, provider initialization and `validate` results above remain the latest completed Terraform validations; no Terraform files changed afterward. In the same current shell, `helm` was not resolvable on PATH and an isolated temporary `DOCKER_CONFIG` caused Docker CLI to fail to resolve the Compose `-f` invocation. The ordinary user-level Docker config was unreadable in this context. These are rerun/environment limitations; earlier Helm lint/template and Compose config successes remain the latest completed checks.


## Current Windows restricted-session checks (2026-12-13)

- `docker compose -f task-03-containers-kubernetes-ha\compose.yaml config` — **exit code 0**; Compose rendered successfully. Docker emitted warnings that the user-level `$env:USERPROFILE\.docker\config.json` could not be read.
- `docker version` / `docker info` — Docker CLI v29.9.2 is available, but Docker Engine API access to `npipe:////./pipe/docker_engine` returned **permission denied**.
- `docker compose version` — v5.6.1. `docker compose up --build` was not attempted because the engine is inaccessible.
- `kubectl version --client=true` — v1.36.1. `kubectl create --dry-run=client --validate=false -f ...\kubernetes\app.yaml` — **failed** because client discovery attempted the absent `http://localhost:8080` API server; no manifest apply or cluster exists.
- `wsl --version` — v3.0.5. `wsl --list --verbose` — **Access denied** (`Wsl/E_ACCESSDENIED`).
- `helm` and `kind` are not resolvable on the current PATH. Their WinGet package directories were found, but direct execution of `kind.exe` and access to the Helm package subdirectory were denied by Windows in this command context. Earlier Helm 4.3.3 lint/template and Kind 0.33.0 version checks had succeeded.
- `py -3.12 -m compileall -q task-03-containers-kubernetes-ha task-04-eks-node-patching task-06-ai-ops-prototype` — passed.

These are restrictions of the current execution context and do not establish that the candidate's normal desktop session has the same ACL/PATH state. No Docker ACL, WSL distribution, Windows group membership or cluster state was changed.


## Final run — 2026-12-14

- `./run-tests.ps1` — **25 passed** (Task 3: 2; Task 4: 11; Task 6: 12).
- Python `compileall` — passed for Tasks 3, 4 and 6.
- Task 6 loopback smoke: `/health`, dashboard `/`, `/api/incidents`, `/api/audit`, and `/api/export/itsm.json` returned HTTP 200; responses contained 4 incident records, 10 audit records and 4 export records. Synthetic local app only.
- Separate port 8001 application: `/health`, `/api/metrics`, `/api/incidents` and `/api/audit?limit=5` returned HTTP 200; its health response labels `data_mode=synthetic`, with 7 incidents and 3 audit rows. This app’s source folder was not found and this result is not attributed to Task 6.
- Compose static config — exit code 0 in the current session. Docker CLI config/context and Docker Desktop log paths returned Access denied; Docker Engine named pipe remains permission denied. `docker desktop status` could not write to its user log directory.
- WSL v3.0.5 is installed; `wsl --list --verbose` remains Access denied. kubectl v1.36.1 is available, but client dry-run failed discovery against absent `localhost:8080`.
- Helm/Kind binaries are not usable from this session (not on PATH and direct package access denied). Earlier Helm lint/template and Kind version checks remain the last successful checks. No cluster was created.
- `terraform.exe` is present in WinGet but Windows denied process launch; earlier `fmt -check`, provider init and validate passed before the access restriction. No Terraform plan/apply/destroy or cloud API call occurred.
