# SAP Operations Incident Analysis Lab

A local-only, read-only Python demonstration that ingests fictional SAP-style logs, monitoring alerts and job failures, groups identical repeated events, assigns rule-based categories/severity, records evidence separately from hypotheses, and provides recommendations plus a browser dashboard and JSON API.

The default is a deterministic rules-based local analyzer; it works without an LLM key or model. An optional Ollama provider can generate an additional clearly labeled hypothesis if a local Ollama server/model is already available. No hosted LLM is used. This is not an SAP integration. All events are synthetic and corrective operations are never executed.

## Run

Requires Python 3.10+ and its standard library only.

```powershell
cd task-06-ai-ops-prototype
py -3.12 app.py
```

Open `http://127.0.0.1:8000` and select **Analyze sample events**. SQLite state is saved in `data/incidents.sqlite3`; set `VEGAH_DB` to choose another path. The unauthenticated server refuses non-loopback binding.

To opt in to a local Ollama model, set `VEGAH_LLM_PROVIDER=ollama`, and optionally `OLLAMA_URL` (default `http://127.0.0.1:11434/api/generate`) and `OLLAMA_MODEL` (default `llama3.2`) before launch. If Ollama is unreachable or returns an unusable response, the app logs the condition and uses deterministic rules. No event is sent to a hosted service.

API examples:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/demo
Invoke-RestMethod http://127.0.0.1:8000/api/incidents
Invoke-RestMethod http://127.0.0.1:8000/api/audit
Invoke-RestMethod http://127.0.0.1:8000/api/export/itsm.json
```

Post a JSON event to `/api/events`, for example `{"source":"sap_log","system":"S4D","timestamp":"2026-12-12T09:12:00Z","message":"HANA connection refused"}`.

The dashboard includes sample-event analysis, incident search, evidence/hypothesis/recommendation review, audit history and JSON ITSM export. Event batches are validated before any insert; the JSON API rejects malformed batches. Incident cards display the source systems represented by their grouped events. Browser rendering uses text nodes, a restrictive Content Security Policy and same-origin assets.

See [DEMO_GUIDE.md](DEMO_GUIDE.md) for the HR walkthrough, PowerShell API examples, persistence check, action-simulation boundary and limitations.

## Tests

```powershell
py -3.12 -m unittest discover -s tests -v
```

Results are recorded only after actual execution in root `FINAL_SUBMISSION/TEST_RESULTS.md`.

## Safety and limitations

- Use no customer/employer logs; examples are fictional.
- Evidence is the supplied observation. Root-cause text is an unconfirmed hypothesis.
- Correlation uses a few explicit recurring symptom signatures, otherwise normalized exact message + system + job; no semantic correlation.
- Severity/category are transparent keyword rules, not impact determinations.
- Unauthenticated loopback-only teaching app; not for production deployment.
- Action endpoint records an approval-gated simulation audit event but never invokes remediation.
- SQLite is for a single-user demo, not HA or production scale.
- No SAP system, cloud account, external LLM or network access is required.
