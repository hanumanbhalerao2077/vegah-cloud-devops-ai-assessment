# Evidence Index

Use this index to distinguish candidate statements from files observed or checks run in the assessment workspace. It contains no screenshots or cloud deployment records.

| Evidence item | Location | What it supports | Limits |
|---|---|---|---|
| Candidate technical self-assessment | [`01-self-assessment/technical-self-assessment.md`](../01-self-assessment/technical-self-assessment.md) | Provisional 16-area rating suggestions; candidate-confirmed EC2 PetClinic scope, AWS service classifications, Azure no-hands-on status, Linux 4/10 self-rating, networking port mapping/listener fix category with post-fix browser check, and Prometheus/Grafana exposure with dashboard/alert ownership limits. | Ratings remain unfinalized. Exact Linux commands, network port values and diagnostic chain are not verified. Resume statements are not treated as proof. |
| Public GitHub artifact review | [`01-self-assessment/github-project-evidence.md`](../01-self-assessment/github-project-evidence.md) | Repository metadata, source links, fork/original labels, files and static security observations. | Static presence cannot prove authorship, execution or deployment; contribution questions remain. |
| Local command outcomes | [`TEST_RESULTS.md`](TEST_RESULTS.md) | Actual Python tests, Terraform init/validate/fmt, Compose config, Helm lint/render, tool versions and blockers. | Does not prove candidate authored work or any cloud/SAP operation. |
| Task 2 Terraform | [`task-02-aws-azure-infrastructure/terraform/`](../task-02-aws-azure-infrastructure/terraform/) | AWS/Azure configurations, provider lock files and successful provider-schema validation. | No plan/apply; private networking is incomplete as documented; AMI must be supplied for AWS planning. |
| Task 3 container/cluster examples | [`task-03-containers-kubernetes-ha/`](../task-03-containers-kubernetes-ha/) | Dockerfile, Compose, Kubernetes objects, Helm chart, tests and Windows runbook. | No Docker image/runtime or Kubernetes cluster deployment occurred. |
| Task 4 simulator | [`task-04-eks-node-patching/`](../task-04-eks-node-patching/) | In-memory maintenance state machine and mocked read-only adapter; 11 tests. | No AWS API or actual EKS node change. |
| Task 5 SAP concepts | [`task-05-sap-basis-btp-connectivity/README.md`](../task-05-sap-basis-btp-connectivity/README.md) | Architecture, scenario checks, interview question bank and official references. | Conceptual only; no SAP system/tool operation. |
| Task 6 runnable prototype | [`task-06-ai-ops-prototype/`](../task-06-ai-ops-prototype/) | Source, synthetic inputs, tests and [demo guide](../task-06-ai-ops-prototype/DEMO_GUIDE.md); dashboard/API/SQLite/audit/ITSM checks. | No SAP/ITSM integration, production controls or verified live LLM call. |
| Presentation evidence checklist | [`SCREENSHOT_CHECKLIST.md`](SCREENSHOT_CHECKLIST.md) | Instructions for genuine laptop screenshots. | No screenshot is present yet. |

The candidate also confirms Terraform project exposure, basic Bash/command-line concepts, internship GitHub Actions pipeline exposure, and Prometheus/Grafana exposure. Exact file ownership, independently verified workflow runs, authored scripts, dashboards/alerts and incident actions remain unconfirmed. Python/Boto3 code ownership and real AWS execution remain unverified.

Evidence labels used throughout: **candidate-confirmed**, **repository-observed**, **locally tested**, **simulated**, **conceptual**, and **unverified**. Do not upgrade an item to a stronger label without new evidence or direct candidate confirmation.
