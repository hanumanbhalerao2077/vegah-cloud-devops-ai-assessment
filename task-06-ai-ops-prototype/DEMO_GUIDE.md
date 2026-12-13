# Local demo guide — VEGAH Operations Incident Review

This is a local teaching prototype using fictional SAP-style events. It is not connected to an SAP system, does not call a hosted model, and never executes remediation. Its default analyzer is deterministic keyword/rule logic; optional Ollama is not required for the demo.

## Requirements and start

Requires Python 3.10+; verification used Python 3.12.10. No pip package installation is required.

In **PowerShell window 1**, from the workspace root:

```powershell
Set-Location .\task-06-ai-ops-prototype
$env:VEGAH_DB = Join-Path $env:TEMP ("vegah-demo-{0}.sqlite3" -f (Get-Date -Format 'yyyyMMdd-HHmmss'))
py -3.12 app.py
```

Keep this window open. The app reports a loopback URL and listens only on `127.0.0.1:8000`. The chosen database path is in the shell's environment; it is under `%TEMP%`, not the project. To reuse it after stopping/restarting, leave that same `VEGAH_DB` value in the same PowerShell session.

## Dashboard walkthrough

Open `http://127.0.0.1:8000` in a browser on the same laptop.

1. Start on the incident review page and describe the status as a local, read-only demo.
2. Click **Analyze sample events**. Five fictional events create four symptom groups (the two HANA connection-refused observations correlate). It is safe to click again, but the existing database will gain additional observations/audit rows; use a new unique DB path for a clean presentation.
3. Explain the four summary metrics. The classifier and severity are transparent keyword rules, not ML-based impact determinations.
4. Open an incident and distinguish **Observed evidence** from the **Unconfirmed hypothesis** and **Operator checks**. A hypothesis is not an RCA.
5. Search by a system/category/message fragment, then clear the filter.
6. Select **Show audit log** and explain that each ingestion is recorded. Action requests are also audited.
7. Select **Export ITSM JSON**. The exported shape is a mock handoff format (`source: synthetic-lab`), not an integration with any ITSM product.

## Optional REST API walkthrough

In **PowerShell window 2**, from any directory:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
$created = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/demo
$created.Count
$incidents = Invoke-RestMethod http://127.0.0.1:8000/api/incidents
$incidents | Select-Object category, severity, system, event_count
$audit = Invoke-RestMethod http://127.0.0.1:8000/api/audit
$audit.Count
$itsm = Invoke-RestMethod http://127.0.0.1:8000/api/export/itsm.json
$itsm.Count
```

Expected for a fresh database: health is `ok`, demo returns five results, incidents have four records, audit has five rows and ITSM has four records. Counts differ if the same database has already been used.

To show the approval boundary using an existing incident ID:

```powershell
$incidentId = $incidents[0].id
$body = @{ action = 'restart service'; approved = $false } | ConvertTo-Json
Invoke-RestMethod -Method Post `
  -Uri "http://127.0.0.1:8000/api/incidents/$incidentId/actions" `
  -ContentType 'application/json' -Body $body
```

The result is `approval_required`, `executed: false`. If you test `approved: true`, it still only records `approved_simulation_only`; no service action runs.

## Persistence check

1. In window 1, press Ctrl+C to stop the server.
2. Run `py -3.12 app.py` again in that same window without changing `$env:VEGAH_DB`.
3. Refresh `/api/incidents` and `/api/audit`; previously stored demo rows remain.

Automated tests also check persistence through new SQLite connections. Do not delete the temp database unless you have decided it is disposable; a new unique filename gives you a fresh demo without removing prior files.

## Tests

From the workspace root:

```powershell
./run-tests.ps1
```

Task 6 alone:

```powershell
py -3.12 -m unittest discover -s task-06-ai-ops-prototype\tests -v
```

## Security and limitations to explain

- Unauthenticated app bound to loopback only; do not change `VEGAH_HOST` to a LAN/public address.
- Browser uses text-node rendering, restrictive CSP and same-origin static assets; JSON input has length/type checks and batches validate before ingestion.
- SQLite is suitable for this single-user demonstration, not multiuser/HA deployment.
- Recommendations are read-only prompts. There is no remediation execution, user authentication, SAP connectivity or ITSM integration.
- The Ollama path is optional; this assessment only tests its offline fallback with a mock. Do not claim a live model run.
- All demo events are synthetic and contain no customer/employer logs.

## Screenshot evidence

Use the root `FINAL_SUBMISSION/SCREENSHOT_CHECKLIST.md`. Capture actual screens from your own laptop run; no screenshot is included or implied by the automated tests.
