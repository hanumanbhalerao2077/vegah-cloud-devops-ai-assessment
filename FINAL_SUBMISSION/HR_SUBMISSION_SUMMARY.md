# HR Submission Summary

## Included

- Provisional evidence-based technical self-assessment across 16 requested skill areas. Candidate confirmed Azure fundamentals only/no hands-on and selected Linux 4/10 provisionally; other experience claims remain pending verification unless explicitly labeled.
- Static analysis of the candidate's accessible public GitHub repositories, with fork status, links, evidence limits, security observations and contribution questions.
- AWS/Azure Terraform examples and reachability troubleshooting material; local provider validation passed, but no cloud plan or apply was performed.
- Docker, Compose, Kubernetes and Helm sample deployment plus failure/rollback guidance; Compose config and Helm checks passed, but the restricted assessment command context could not access the Docker Engine pipe, so no image/cluster was run. Verify in normal desktop PowerShell.
- Python EKS maintenance simulator with approval-gated recovery and mocked read-only adapter tests; no real cluster was accessed and no patch/drain/update was performed.
- SAP Basis/HANA/BTP architecture and operations notes with official SAP Help references; no SAP system or SAP tool was used.
- Executable synthetic operations incident-analysis app with REST endpoints, browser dashboard, SQLite persistence/audit, duplicate correlation, ITSM JSON export, deterministic analysis, and optional local Ollama hypothesis provider with fallback. Live dashboard/API/export and 12 tests passed.
- Actual unit tests and run status in `TEST_RESULTS.md`.

## How to launch

Install/use Python 3.10+ and from the repository root run:

```powershell
cd task-06-ai-ops-prototype
py -3.12 app.py
```

Visit `http://127.0.0.1:8000` and click **Analyze sample events**. Full test command from root: `./run-tests.ps1`.

## Experience and evidence boundaries

Hanuman confirmed personally provisioning an Ubuntu EC2 instance, connecting over SSH from Windows CMD, installing Docker/Compose, deploying Spring PetClinic and checking it by public IP in a browser. He confirmed encountering container startup, port mismatch, Security Group and application startup troubleshooting categories; he identifies a port mapping/listener change as the fix category and confirms public-IP browser verification after it. Exact commands, port values, Security Group rule and diagnostic chain remain unavailable and are not invented.

The candidate also confirms project-based Kubernetes manifest and Helm use in an AWS EKS learning/deployment workflow, but cannot recall exact files personally authored/changed, workload or verification commands. Terraform project exposure for EC2/VPC/S3/IAM/Security Groups is candidate-confirmed, but exact `.tf` ownership and prior `init`/`plan`/`apply` use remain unverified. The candidate also confirms working with GitHub Actions build/deployment pipelines during the Lugality internship; the resume-reported count, exact file/job ownership and personally verified run remain unconfirmed. Prometheus/Grafana exposure during the internship and PetClinic project is confirmed, while specific metrics, dashboards, alerts and verified incident actions remain unconfirmed. Other resume items (containers/Caddy/monitoring and EKS/Boto3 implementation details) remain claims pending contribution verification. Public repository artifacts do not prove personal authorship or successful execution. The FDE contribution confirmed is architecture discussions/exploration, integrations/data-collection workflows, secure handling considerations and documentation; no AI product implementation is claimed from that work.

The assessment prototype code was created for this preparation with AI coding assistance (OpenAI Codex). The candidate should review and understand it before live defense. No production system, real SAP environment, AWS/Azure resource or GitHub repository was modified.

## Known limitations

Self-assessment scores are conservative suggestions, not candidate-confirmed final ratings. Terraform formatting and AWS/Azure provider validation, Compose static config, and Helm chart lint/render passed. Docker image/runtime and Kubernetes cluster tests remain blocked by Docker Engine named-pipe access. No cloud/SAP execution occurred. The local AI-ops app is a teaching prototype with a rules-first classifier, optional local model and no external integrations; it is not production-ready.
