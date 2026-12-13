# Final submission checklist

This checklist reflects the evidence currently available in the workspace. Checked boxes indicate artifacts or local checks completed; unchecked items need candidate or laptop-side action. This package is prepared but not fully verified.

## Candidate verification — Task 1

- [x] Document all 16 skill areas with evidence class, provisional score suggestion, tools, interview explanation and gaps.
- [x] Record candidate-confirmed EC2 PetClinic deployment and public-IP browser verification.
- [x] Record VPC/IAM/S3 as project/configuration exposure with independent validation pending; EKS as project-based with cluster/worker validation pending.
- [x] Record Azure as fundamentals only/no hands-on; Linux as candidate-selected 4/10 with no additional specific admin/script example.
- [x] Record the network troubleshooting memory only at the confirmed level: port mapping/listener change, then public-IP browser verification; exact commands/ports/diagnosis are unknown.
- [x] Candidate confirmed personally authoring/editing the PetClinic Docker Compose configuration.
- [x] Candidate confirmed project-based Kubernetes/Helm use with manifests/charts in an AWS EKS learning/deployment workflow.
- [x] Candidate confirmed Terraform project exposure for EC2, VPC, S3, IAM and Security Groups; exact authorship and prior command history remain unverified.
- [x] Candidate confirmed basic Bash/Linux command-line and scripting-concept exposure; no specific script is verified.
- [x] Candidate confirmed internship-based GitHub Actions pipeline work; exact ownership and independently verified run remain unconfirmed.
- [x] Candidate confirms Prometheus/Grafana monitoring exposure in internship/project contexts and conceptual understanding; personally owned dashboards, alerts and incident verification remain unconfirmed.
- [ ] Continue one question at a time for remaining skills; Python/Boto3 authorship, script execution and real AWS calls remain unverified; confirm Compose services/settings and Kubernetes file ownership/workload/verification details and Terraform files/command history; do not infer other contributions from resume or repositories.
- [ ] Candidate reviews and confirms or revises every suggested rating. Ratings remain provisional until then.

## Local technical package

- [x] Task 2 Terraform formatting, provider initialization and validation passed locally for AWS and Azure.
- [x] No Terraform plan/apply/destroy or cloud resource creation was performed.
- [x] Task 3 Compose static configuration and Helm lint/render passed; HTTP tests passed.
- [ ] In ordinary desktop PowerShell, verify Docker Engine and WSL access using the commands below.
- [ ] If Docker works, run Compose build/health checks and optionally the disposable Kind rollout/rollback exercise. Save actual outputs.
- [x] Task 4 simulator tests passed; its AWS adapter is mock-tested/read-only. No real EKS mutation was performed.
- [x] Task 5 SAP material is explicitly conceptual; no SAP operation is claimed.
- [x] Task 6 local synthetic app tests and smoke checks passed for dashboard/API/incidents/SQLite/audit/export.
- [ ] Candidate launches the app on their Windows laptop and captures genuine, non-sensitive screenshots if requested.
- [ ] Candidate reviews the technical defense guide and can explain the code; the prototype was prepared with AI assistance.

## Evidence and packaging

- [x] Public repository evidence is labeled repository-observed and does not establish personal authorship or execution.
- [x] Complete assessment published to the public GitHub repository; initial upload commit `26e1e1ab6fc08675df2db8ae55ec253951c37332` was preserved, and the remote tree was verified at 64 files. The publication record tracks subsequent documentation updates.
- [x] No cloud/SAP deployment screenshots or fabricated evidence are included.
- [x] Evidence index and screenshot checklist are present.
- [x] Local ZIP archive is provided alongside this checklist.
- [x] ZIP entries were CRC-checked and compared against current workspace files; required reports are present; SQLite, Terraform state and caches are excluded. A basic credential/contact scan found no actual credentials or candidate contact data in project files.
- [ ] Candidate should still inspect the archive before submission and decide whether candidate name/profile references are appropriate for the intended audience.
- [ ] Submit the full project folder or the ZIP only if the assessment portal accepts it; disclose pending verification accurately.

## Exact Windows commands for remaining local runtime verification

Open a normal desktop PowerShell under the same Windows account that launches Docker Desktop. First collect status; no permissions or groups should be changed as a diagnostic shortcut.

```powershell
Set-Location (Join-Path $env:USERPROFILE 'Documents\ChatGPT\vegah-cloud-devops-ai-assessment')
whoami
docker desktop status
docker context ls
docker info
wsl --version
wsl --list --verbose
```

If Docker is running and `docker info` succeeds, run the Compose check:

```powershell
Set-Location '.\task-03-containers-kubernetes-ha'
docker compose config
docker compose up --build -d
docker compose ps
Invoke-RestMethod http://127.0.0.1:8080/health
Invoke-RestMethod http://127.0.0.1:8080/ready
docker compose logs --no-color app
docker compose down
```

For the optional disposable Kind test, follow the full step-by-step [Windows runbook](../task-03-containers-kubernetes-ha/WINDOWS_LOCAL_VERIFICATION.md). Do not run it until Docker works. The deliberate bad-image rollout can leave pods unavailable until rollback; use only the disposable local Kind cluster. Do not run cloud apply/destroy commands.

To repeat static checks/tests from the workspace root:

```powershell
./run-tests.ps1
terraform fmt -check -recursive task-02-aws-azure-infrastructure\terraform
terraform -chdir=task-02-aws-azure-infrastructure\terraform\aws init -backend=false -input=false
terraform -chdir=task-02-aws-azure-infrastructure\terraform\aws validate
terraform -chdir=task-02-aws-azure-infrastructure\terraform\azure init -backend=false -input=false
terraform -chdir=task-02-aws-azure-infrastructure\terraform\azure validate
```

See [TEST_RESULTS.md](TEST_RESULTS.md) for the verified results and boundaries, and [FINAL_COMPLETION_REPORT.md](FINAL_COMPLETION_REPORT.md) for task status.
