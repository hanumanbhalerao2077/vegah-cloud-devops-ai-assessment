# VEGAH Round 2 Practical Assessment

This workspace contains the seven-task assessment package. Work prioritizes local/free and reproducible evidence. The complete project is published at [github.com/hanumanbhalerao2077/vegah-cloud-devops-ai-assessment](https://github.com/hanumanbhalerao2077/vegah-cloud-devops-ai-assessment). Review `FINAL_SUBMISSION/FINAL_COMPLETION_REPORT.md` for current status, `FINAL_SUBMISSION/README.md` for submission entry points and `FINAL_SUBMISSION/COMPLETION_MATRIX.md` for task status.

## Quick start: working incident analyzer

Requirements: Python 3.10+; the app itself uses only Python standard-library modules.

```powershell
cd task-06-ai-ops-prototype
py -3.12 app.py
```

Browse to <http://127.0.0.1:8000>, select **Analyze sample events**, and inspect the incidents, evidence, hypotheses, recommendations, audit data and ITSM JSON export. The app binds only to loopback. Stop with Ctrl+C.

Run all unit tests from the workspace root:

```powershell
./run-tests.ps1
```

## Task folders

| Folder | Assessment area | Current artifacts |
|---|---|---|
| `01-self-assessment/` | Candidate technical profile and public repo evidence | Provisional 16-area report and GitHub evidence report |
| `task-02-aws-azure-infrastructure/` | AWS/Azure | Terraform examples; formatting and provider-aware AWS/Azure validation passed; no plan/apply |
| `task-03-containers-kubernetes-ha/` | Docker/Kubernetes/Helm/HA | Sample app, Docker/Compose, manifests, chart and failure guide; HTTP tests, Compose config and Helm lint/render passed; Docker engine/cluster pending |
| `task-04-eks-node-patching/` | EKS maintenance | Dry-run simulation, approval-gated recovery, read-only injected Boto3 adapter and 11 passing tests; no AWS call |
| `task-05-sap-basis-btp-connectivity/` | SAP Basis/HANA/BTP | Conceptual notes, diagram and official SAP links; no SAP environment used |
| `task-06-ai-ops-prototype/` | AI-assisted operations | Runnable local synthetic incident analyzer with deterministic fallback and optional local Ollama provider; 12 passing tests and live UI/API/SQLite/audit/ITSM smoke verification |
| `task-07-submission-live-defense/` | Submission/live defense | Entry point to final report, evidence index, defense guide and genuine screenshot/publishing instructions |
| `FINAL_SUBMISSION/` | Submission package | HR summary, test results, completion matrix and defense guide |

Current final status and exact manual actions: [FINAL_COMPLETION_REPORT.md](FINAL_SUBMISSION/FINAL_COMPLETION_REPORT.md). Task 1 ratings remain provisional.

## Evidence rules

- **User-confirmed:** EC2/Ubuntu/SSH/Docker Compose PetClinic deployment and issue categories; Compose authorship; project-based Kubernetes/Helm and Terraform exposure; basic Bash, internship CI/CD and Prometheus/Grafana exposure; FDE architecture/discovery/documentation work. Specific implementation ownership/verification remains bounded in Task 1.
- **Repository-verified:** public repository artifacts and metadata only; do not infer authorship or execution.
- **Simulated:** EKS maintenance and all un-applied cloud/SAP designs.
- **Tested here:** only commands/results recorded in `FINAL_SUBMISSION/TEST_RESULTS.md`.
- Self-assessment ratings are suggestions and remain **unfinalized** pending candidate verification.
- No credentials or paid cloud resources are included. GitHub publication details are documented in `FINAL_SUBMISSION/GITHUB_PUBLISHING_INSTRUCTIONS.md`.
