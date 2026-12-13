# Genuine screenshot checklist

No screenshot is included in this package. On 2026-12-14, the Windows UI capture helper failed twice while recapturing Chrome. A headless Chrome capture also failed because its graphics process was unusable; a software-rendering retry hung and was stopped. No screenshot file was saved. Capture these yourself on the Windows laptop only after running the current local build. Keep the original files unedited; do not create screenshots of tests or cloud resources that were not run.

Suggested folder: `FINAL_SUBMISSION/evidence/` (create it locally).

1. **Dashboard loaded:** browser shows `http://127.0.0.1:8000`, health/status and the initial dashboard before analysis.
2. **Incident analysis:** after clicking **Analyze sample events**, show the incident count and system labels (S4D/S4Q/S4P), evidence, hypotheses and recommendations. These are synthetic sample records.
3. **Audit trail:** show the audit rows created by the sample event ingestion and simulated action request, if you choose to exercise that endpoint. Make clear no remediation was executed.
4. **ITSM export:** capture the browser download or PowerShell output from `/api/export/itsm.json`, labeled as a local JSON export demonstration.
5. **Test output:** capture a fresh `./run-tests.ps1` PowerShell run after the laptop-side environment is available.

Before sharing, inspect the screenshot for account identifiers, personal paths, email, credentials, tokens and unrelated browser tabs. Redact sensitive information on a copy if needed and retain the original privately. Do not label synthetic data as production incidents or the local prototype as an SAP-connected system.
