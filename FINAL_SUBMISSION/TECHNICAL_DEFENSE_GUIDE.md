# Live Technical Defense Guide

## Start honestly

“The package has local Python tests and a working synthetic incident analyzer. AWS and Azure Terraform formatting, provider initialization and validation passed locally; I did not plan or apply infrastructure. Compose config and Helm lint/render passed, but Docker Engine pipe access was denied in the restricted command context, so I have not built or deployed the container/cluster here. My AWS PetClinic deployment was a personal project I did; repository files are separate evidence and do not prove authorship. My SAP knowledge is foundational, and the SAP content here is conceptual.”

## Demo commands

```powershell
py -3.12 --version
./run-tests.ps1
cd task-06-ai-ops-prototype
py -3.12 app.py
```

In another PowerShell window:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/demo
Invoke-RestMethod http://127.0.0.1:8000/api/incidents
Invoke-RestMethod http://127.0.0.1:8000/api/export/itsm.json
Invoke-RestMethod http://127.0.0.1:8000/api/audit
```

Stop the app with Ctrl+C.

## Likely questions and defensible answers

### What did you personally do on PetClinic?

Confirmed: created an Ubuntu EC2 instance, SSHed from Windows CMD, installed Docker/Compose, deployed PetClinic and checked the public IP in a browser. I encountered container startup, port mismatch, Security Group and application startup issues. I recall a port mapping/listener change as a fix category and confirmed the public-IP browser check came after it. I do not recall exact values, commands, Security Group rule or detailed diagnostic chain, so I will not invent them.

### Why can an app work locally but fail remotely?

Check the listening address/port with `ss -lntp`, local `curl`, host firewall, cloud SG/NSG, subnet route, address assignment, return path, DNS, proxy and TLS. Change one layer at a time and retest from the failing source. A loopback listener is not remotely reachable, but a timeout alone does not prove which layer is at fault.

### How does the AI-ops prototype classify incidents?

It validates an event, runs transparent keyword rules, writes an observation/evidence list, category/severity/impact and recommendations, and groups repeated normalized symptoms. It stores an unconfirmed hypothesis separately from evidence. Optional Ollama is local and best-effort; network/model errors fall back to rules. No action is executed.

### What is the limitation of the incident correlation?

Only a small set of explicit recurring phrases are normalized across sources; the rest need exact normalized message, system and job match. This favors precision but misses paraphrases and may still merge repeated identical symptoms that have different causes. Production correlation would need time windows, entity/context-aware similarity, operator feedback and evaluation data.

### Why use SQLite and a standard-library server?

To keep the assessment runnable offline with no paid API and no package install. SQLite is suitable for this single-user demonstration, not concurrent production scale. The server binds loopback only because it has no authentication and must not be exposed.

### What would EKS node patching do safely?

The submitted simulator is plan-only by default. The optional adapter reads managed node group state via `describe_nodegroup`; tests inject a mock. A real controller would verify capacity/PDBs, cordon and evict respecting disruption budgets, replace via managed node group update/approved AMI, verify new nodes and application SLOs, then retire old capacity. This code does not perform those cluster mutations.

### How does a failed Kubernetes rollout get rolled back?

Inspect events and the previous/current pod logs, identify config/image/probe/dependency/resource cause, and use deployment revision history. If a known-good revision is safe, `kubectl rollout undo`; verify readiness and service behavior. Do not use rollback as a substitute for understanding persistent schema/data changes.

### How do HA, backup and DR differ?

Replicas and rescheduling can maintain stateless workload availability when capacity/control plane/network allow. Durable storage, database replication, backups and tested restore/failover are separate. Define and measure RTO/RPO; a diagram or snapshot alone is not a tested recovery.

### Explain SWPM, HDBLCM and SUM/DMO.

At a high level, SWPM handles supported SAP provisioning scenarios; HDBLCM manages SAP HANA lifecycle operations; SUM orchestrates supported SAP maintenance, with DMO combining an update/upgrade and supported database migration in one procedure. Exact applicability depends on current product/release guidance. I have not run these tools.

### Explain BTP to on-prem connectivity.

A BTP application uses a configured destination and supported authentication. Cloud Connector inside the controlled network establishes an outbound TLS tunnel associated with a BTP subaccount and exposes only explicitly mapped virtual resources. Verify connector association/health, mapping, destination proxy/auth/certificate, DNS/routes/firewall and backend health. Do not expose the backend broadly.

## Study before the interview

- Reproduce the PetClinic deployment story from memory; fill exact commands/ports only from your recollection or actual records.
- Be able to explain each Python module, SQLite schema, validation, correlation key and test assertion.
- Understand that “rule-based” is not an ML classifier and that the Ollama provider was not tested here.
- Review the Terraform resource graph and its deliberate omissions; never run `apply` during the interview without approval and a reviewed cost plan.
- Learn Kubernetes Secret limitations, PDB/drain behavior, persistent volume rescheduling and image rollback.
- Review official SAP links in `task-05-sap-basis-btp-connectivity/README.md`; keep every SAP answer conceptual unless you have real lab evidence.
- Confirm actual ownership for every resume bullet and GitHub example.

## Short answer starters for the 16 skill areas

Use these as truthful openings, then add only details you personally remember and can support. All suggested ratings in the self-assessment remain provisional.

| Area | Defensible answer starter |
| --- | --- |
| AWS | “I personally launched Ubuntu EC2, connected over SSH, installed Docker/Compose, deployed PetClinic and checked it through the public IP. VPC/IAM/S3 are Terraform project configurations without confirmed independent validation; EKS cluster and node operations are unverified.” |
| Azure | “I have Azure fundamentals only and no hands-on Azure service work to claim.” |
| Linux | “I selected 4/10 provisionally. My confirmed Linux context is Ubuntu EC2 access over SSH and installing Docker/Compose for PetClinic. I do not have another concrete Linux administration/script example ready, and I should not invent commands.” |
| Networking | “I encountered port mismatch and Security Group issues on PetClinic, recall a port mapping/listener change, and verified the app via public IP after the fix. I do not recall exact values or commands, so I describe only that confirmed level of detail.” |
| Docker / Compose | “I installed Docker and Compose on the EC2 host and used them for PetClinic. The exact service definitions and startup fix need my detailed recollection.” |
| Kubernetes / Helm | “My resume describes manifests and Helm in an EKS project, but I have not confirmed cluster creation or a specific successful rollout/rollback.” |
| Terraform | “I worked on an AWS Terraform project covering EC2, VPC, S3, IAM roles and Security Groups. I cannot confidently identify my exact file changes or confirm whether I independently ran init, plan and apply.” |
| Python / REST | “Python/Boto3 patching and REST API knowledge appear in my resume; I need to identify code I personally wrote and the test/output before claiming an implementation.” |
| Bash | “I have basic Linux terminal and Bash/Shell scripting-concept exposure, but I cannot recall a specific script I personally wrote and verified.” |
| CI/CD | “I worked with GitHub Actions build/deployment pipelines during my Lugality internship. I cannot recall the exact YAML, job, or a run I personally verified, so I do not claim specific workflow ownership.” |
| Monitoring | “I had Prometheus/Grafana exposure during my internship and PetClinic project and understand metrics collection and dashboard visualization. I cannot recall a dashboard or alert I personally configured or an incident action I independently verified.” |
| HA / DR | “I can discuss availability and recovery concepts, but I have no verified backup-restore or failover exercise to claim.” |
| SAP Basis / HANA | “My SAP Basis, HANA, SWPM and SUM/DMO knowledge is foundational. I have not operated a production SAP system.” |
| SAP BTP | “I can explain the BTP destination and Cloud Connector flow conceptually; no personal configuration or Cloud ALM setup is confirmed.” |
| AI / LLM / agents | “My confirmed FDE contribution is architecture exploration, integration/data workflow discussion, secure handling considerations and documentation. I have not confirmed model or RAG implementation.” |
| Ownership / troubleshooting | “I personally encountered container startup, port mismatch, Security Group and app startup issues on PetClinic. I still need to provide one complete symptom-to-verified-fix story from memory.” |

The assessment prototype itself was authored for this preparation with coding assistance; it must not be described as prior internship or production work.
