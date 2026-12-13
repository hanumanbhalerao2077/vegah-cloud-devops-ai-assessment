# VEGAH Round 2 — Submission Package

Published repository: [github.com/hanumanbhalerao2077/vegah-cloud-devops-ai-assessment](https://github.com/hanumanbhalerao2077/vegah-cloud-devops-ai-assessment) (`main`). Initial uploaded commit `26e1e1ab6fc08675df2db8ae55ec253951c37332` is preserved in history; publication details and follow-up changes are in [the publication record](GITHUB_PUBLISHING_INSTRUCTIONS.md).

This local package contains assessment artifacts, a working local incident-analysis application, a mocked EKS maintenance workflow, infrastructure/container examples and SAP technical notes. It contains no cloud credentials and does not deploy to AWS/Azure/EKS or SAP.

**For HR, submit the complete workspace root folder** (`vegah-cloud-devops-ai-assessment`), because the task source folders sit alongside `FINAL_SUBMISSION/`. This folder contains the index and summary documents; it is not a standalone archive.

## Run the prototype

Requires Python 3.10+ (verified here with Python 3.12.10; standard library only).

```powershell
cd task-06-ai-ops-prototype
py -3.12 app.py
```

Open <http://127.0.0.1:8000>, click **Analyze sample events**, or run the sample API call `Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/demo`. Stop with Ctrl+C. See [prototype README](../task-06-ai-ops-prototype/README.md).

Run all local tests from the project root:

```powershell
./run-tests.ps1
```

Run the script from PowerShell at the repository root. Test results and unavailable validators are listed in [TEST_RESULTS.md](TEST_RESULTS.md).

## Contents

- [Task completion matrix](COMPLETION_MATRIX.md)
- [HR summary](HR_SUMMARY.md)
- [Detailed HR submission summary](HR_SUBMISSION_SUMMARY.md)
- [Final submission checklist](FINAL_SUBMISSION_CHECKLIST.md)
- [Technical defense guide](TECHNICAL_DEFENSE_GUIDE.md)
- [Test results](TEST_RESULTS.md)
- [Genuine screenshot checklist](SCREENSHOT_CHECKLIST.md)
- [GitHub publishing instructions](GITHUB_PUBLISHING_INSTRUCTIONS.md)
- [Evidence index](EVIDENCE_INDEX.md)
- [Final completion report](FINAL_COMPLETION_REPORT.md)
- [ZIP archive](vegah-cloud-devops-ai-assessment.zip) (portable copy of the workspace; excludes local caches and runtime databases)
- [Task 7 folder entry point](../task-07-submission-live-defense/README.md)
- `01-self-assessment/technical-self-assessment.md` — all 16 areas, provisional ratings and evidence distinctions.
- `01-self-assessment/github-project-evidence.md` — static public repository inventory/evidence map.
- `task-02-aws-azure-infrastructure/` — Terraform examples, topology and troubleshooting lab; AWS/Azure init and validation passed, no plan/apply.
- `task-03-containers-kubernetes-ha/` — Docker, Compose, Kubernetes, Helm and failure scenarios; Compose config and Helm lint/render passed, engine/cluster tests pending.
- `task-04-eks-node-patching/` — safe simulation, tests and read-only injected Boto3 adapter (no AWS call made).
- `task-05-sap-basis-btp-connectivity/` — conceptual SAP design and official references (no SAP system used).
- `task-06-ai-ops-prototype/` — executable local app, synthetic data, SQLite, API/dashboard and tests.

## Authenticity labels

- **User-confirmed:** Hanuman’s EC2/Ubuntu/SSH/Docker Compose PetClinic deployment and broad troubleshooting categories; Compose authorship; project-based Kubernetes/Helm and Terraform exposure; basic Bash; internship CI/CD exposure; Prometheus/Grafana exposure; and FDE architecture/documentation contribution. Specific file ownership, command history, dashboards/alerts, and independent AWS execution remain unverified where noted in Task 1.
- **Repository-verified:** visible public GitHub metadata/configuration only. Does not prove authorship, execution, successful pipeline or deployment.
- **Assessment-implemented/tested:** files written and tests actually executed in this local workspace.
- **Simulated:** EKS node maintenance workflow; AWS/Azure configs and SAP architecture are not applied/executed.
- **Unverified:** remaining personal contribution claims in the resume. Self-assessment ratings are provisional and not finalized.

The project is published on GitHub. Do not represent this locally authored assessment prototype as prior internship work.

