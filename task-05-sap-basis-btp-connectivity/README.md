# SAP Basis, HANA and BTP — learning/design package

**Experience boundary:** The candidate's resume describes foundational SAP knowledge. This package is architecture and learning material, not SAP system execution. No SAP installation, HANA administration, migration, BTP configuration, Cloud Connector setup or Cloud ALM onboarding is claimed.

## Reference architecture

```mermaid
flowchart LR
  User[Business user] --> Web[Web / SAP Fiori application]
  Web --> AS[S/4HANA application tier]
  AS -->|SQL over private network, TLS as configured| HANA[(SAP HANA database)]
  AS --> Mon[Operations monitoring / alerts]
  BTP[SAP BTP application / Integration Suite] --> Dest[Destination + authentication]
  Dest --> CC[Cloud Connector outbound-initiated TLS tunnel]
  CC -->|Allow-listed virtual host and resource| AS
  ALM[SAP Cloud ALM] -. authorized integrations .-> AS
  ALM -.-> BTP
```

Conceptual flow: the customer deploys Cloud Connector inside a controlled network and maps only explicitly approved backend resources to a BTP subaccount. A BTP application uses a destination and a supported authentication mechanism. The tunnel is initiated from the on-premises side; do not expose the SAP backend directly to the public Internet. Validate certificate/trust configuration, user propagation requirements, authorization, DNS/virtual host mapping and endpoint reachability. Exact connector support and destination properties are scenario/runtime-specific and must follow current SAP documentation.

## SAP system responsibilities (conceptual)

- **SWPM (Software Provisioning Manager):** provisioning tasks such as installation/system copy for supported scenarios; use the guide for the exact product/release.
- **HDBLCM:** SAP HANA database lifecycle tasks such as installation, update or configuration. SAP's current HANA Administration Guide is authoritative for version-specific operations.
- **SUM (Software Update Manager):** orchestrates supported SAP software maintenance procedures. **DMO** is a SUM option that can combine an update/upgrade with migration to a supported target database, subject to current prerequisites and product/version scope.
- These tools have distinct scopes; do not treat them as interchangeable. A real maintenance run needs SAP Notes/release-specific guides, maintenance planner outputs, validated backups, sandbox rehearsal and an approved outage/rollback plan.

## Infrastructure preflight and diagnosis

Sizing must follow the exact SAP product/release and SAP sizing/certification guidance. Check certified OS/kernel and cloud instance type; CPU/memory; persistent database/data/log volumes, throughput/latency and filesystem layout; time sync; DNS/hostnames; NTP; Linux limits/packages; ports/firewalls; encryption; backup paths and monitoring. Do not guess universal RAM or disk values.

For failed app-to-HANA connection: capture timestamp and exact error; verify instance/process state using supported SAP administration tooling; verify OS process/log and filesystem health; resolve database host name; test route/firewall and listening endpoint from the app host; validate TLS/trust and database/user authorization without exposing passwords; compare recent config changes; then check application work-process/startup logs. SAP-specific commands such as `sapcontrol` or HANA administration tools should only be run by an authorized operator for the target release; command syntax and privileges vary.

HA/DR: distinguish redundant application instances from database replication and backup recovery. Define service-specific RTO/RPO, failure domains, quorum/fencing, replication lag, backup retention/encryption/offsite copy, restore validation, DNS/client rerouting and runbooks. Only a timed restore/failover exercise validates recovery objectives. Cloud snapshots alone are not proof of application-consistent SAP recovery.

Automation candidates: Terraform for infrastructure prerequisites; Ansible for idempotent OS checks/configuration; Python/Bash for read-only port, disk, service and certificate-expiry checks. Avoid automating SAP maintenance steps until vendor procedures, authorization, change controls and tested rollback are established.

## Interview scenarios

1. **SAP instance will not start:** establish scope and last change, inspect supported process status and logs, check HANA availability/connectivity, host resource/disk pressure, DNS/routes/firewalls/TLS, then validate config/authorization. State what is observed vs hypothesized.
2. **BTP app cannot reach on-prem backend:** verify subaccount/connector association and connector health, mapping/access-control resources, destination proxy type/virtual host/port/auth, certificate trust, backend DNS/route/firewall and backend service. Test each hop without broadening access.
3. **DR design:** name RTO/RPO, data-consistency guarantees, failover authority, backups and restore test; avoid calling a multi-replica app “DR.”

## Practical troubleshooting examples (conceptual exercises)

These are interview walk-throughs, not incidents the candidate has operated.

| Symptom | Evidence to collect | Checks in order | Avoid assuming |
| --- | --- | --- | --- |
| S/4HANA app startup waits on HANA | Timestamped app startup log, database status from authorized operator, host resource and filesystem signals | Confirm scope/last change; check HANA and application process health; resolve the configured host; verify route/port/firewall and TLS; review credentials/authorization safely; compare recent configuration | A connection timeout alone proves HANA is down |
| BTP destination returns 401/403 | Destination status/proxy/auth type, Cloud Connector mapping and access-control status, backend auth logs (redacted) | Confirm subaccount association and connector health; check destination name/proxy and required auth properties; verify principal propagation/trust setup; confirm mapped virtual host/resource and backend authorization | Opening a broader backend mapping will fix authorization |
| Cloud Connector backend is unreachable | Connector status, mapping target, connector logs, DNS/route/firewall tests from connector host | Verify connector process and subaccount; inspect virtual-to-internal mapping; resolve internal name; test permitted route/port; verify backend health and certificate trust | The BTP public endpoint must directly expose the SAP host |

For each scenario, state what is observed, what remains a hypothesis, which authorized owner runs a check, and how the result would narrow the next step. No SAP commands were run for these examples.

## Interview question bank with answer structure

These are study prompts. Answer from documented concepts and label the answer conceptual; do not present a simulated incident as personal SAP operations.

1. **What is the difference between SWPM, HDBLCM and SUM/DMO?** Define each tool's scope, then say applicability depends on supported product/release and current SAP guides; avoid procedural details you have not rehearsed.
2. **An S/4HANA application instance will not start. What do you check first?** Establish affected scope and recent changes, capture timestamped startup evidence, verify dependent HANA/process and host health, then network/TLS/config/auth. State the next observation you need before naming a root cause.
3. **What evidence would distinguish HANA unavailable from a network-path problem?** Compare authorized database process/service state with DNS resolution, route, firewall/listener and client-side connection observations. A timeout alone is ambiguous.
4. **A BTP destination returns 401 vs 403. How do you approach it?** Confirm destination/auth mode and identity flow, correlate redacted backend authorization logs, and verify role/scopes and principal propagation/trust. Avoid sharing tokens or changing broad permissions as a diagnostic shortcut.
5. **Cloud Connector is green but the backend request fails. What next?** Check the correct subaccount association, mapping/resource allow-list, virtual host/port, connector-host DNS and route, certificate trust and backend authorization/service health hop by hop.
6. **Why should a backend not be exposed directly to the Internet for BTP connectivity?** Explain the outbound-established connector tunnel and narrowly mapped resources; direct exposure enlarges the attack surface and bypasses the intended controlled path.
7. **How do you plan an SAP upgrade or migration?** Identify exact source/target product versions and supported path, review maintenance planner/SAP Notes/prerequisites, validate backup and capacity, rehearse in a representative sandbox, agree outage/rollback and recovery ownership. No claim of having performed SUM/DMO.
8. **How do you define HA and DR?** Name service-specific RTO/RPO, failure domains, consistency/replication, backups and a timed restore/failover test. Distinguish availability from recoverability.
9. **What would make an SAP automation safe?** Read-only preflight first, supported vendor workflow, narrow identity/permissions, change approval, logs/audit, idempotence, stop conditions and rehearsed recovery. Do not automate a lifecycle operation based only on a generic command snippet.
10. **What is your experience boundary?** Suggested response: “My SAP knowledge is foundational and I have not operated a production SAP system. I can describe the architecture and checks conceptually; I would follow release-specific SAP guidance and authorized runbooks for real changes.”

For each answer, practice this sequence: **scope → observed evidence → safe checks → likely branches → approval/owner → verification/recovery**. If you do not know a release-specific step, say what documentation/owner you would consult instead of guessing.

## Official references

- [SAP HANA Administration Guide — HDBLCM](https://help.sap.com/docs/SAP_HANA_PLATFORM/6b94445c94ae495c83a19646e7c3fd56/5c63f1a2e724480194e48937595c7446.html)
- [SAP SUM 2.0 DMO overview](https://help.sap.com/docs/HELP/c4ebc2b5d928446180d9ad2667f11faa/404d4617367948f0be1c41ec2254ae37.html)
- [SAP Software Provisioning Manager documentation](https://help.sap.com/docs/r/product/SOFTWARE_PROVISIONING_MANAGER/CURRENT_VERSION/en-US)
- [SAP Integration Suite documentation](https://help.sap.com/docs/integration-suite?locale=en-US)
- [SAP BTP Connectivity overview and destinations](https://help.sap.com/docs/connectivity/sap-btp-connectivity-cf/destinations)
- [SAP Cloud Connector documentation](https://help.sap.com/docs/connectivity/sap-btp-connectivity-cf/cloud-connector)
- [SAP Cloud ALM guide](https://help.sap.com/docs/CloudALM/877c96cf971648b09ee0d0a64f7f4fef/about?locale=en-US)
- Obtain current SWPM product/version-specific guides through SAP Help/Software Logistics Toolset before planning a procedure; this assessment did not run SWPM.
