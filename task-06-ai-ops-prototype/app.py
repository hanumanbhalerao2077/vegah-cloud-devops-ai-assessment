"""Local, read-only SAP-style operations incident analyzer (synthetic data only)."""
from __future__ import annotations

import json
import logging
import os
import sqlite3
import threading
import uuid
from contextlib import contextmanager
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from collections import Counter
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
DB_PATH = Path(os.environ.get("VEGAH_DB", ROOT / "data" / "incidents.sqlite3"))
logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(message)s")
LOG = logging.getLogger("vegah-ops")
LOCK = threading.Lock()
VALID_SOURCES = {"sap_log", "monitoring_alert", "failed_job"}
INDEX_PATH = ROOT / "ui" / "index.html"


def generate_hypothesis(event: dict, category: str) -> str:
    """Optional local Ollama adapter; deterministic rules are always available."""
    fallback = f"Rule-based hypothesis: {category} condition may be involved; this is not a confirmed root cause."
    if os.environ.get("VEGAH_LLM_PROVIDER", "rules").lower() != "ollama":
        return fallback
    url = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434/api/generate")
    model = os.environ.get("OLLAMA_MODEL", "llama3.2")
    prompt = ("Analyze this synthetic operations event. Return one concise possible cause only. "
              "Do not claim certainty. Do not recommend commands that change systems. "
              f"Category={category}; system={event['system']}; message={event['message']}")
    request = Request(url, data=json.dumps({"model":model,"prompt":prompt,"stream":False}).encode(),
                      headers={"Content-Type":"application/json"}, method="POST")
    try:
        with urlopen(request, timeout=3) as response:
            body = json.loads(response.read(100_000))
        text = body.get("response")
        if isinstance(text, str) and text.strip():
            return "LLM-generated hypothesis (unverified): " + text.strip()[:1000]
        LOG.warning("Ollama returned no usable response; using deterministic fallback")
    except (URLError, HTTPError, TimeoutError, ValueError, OSError) as error:
        LOG.warning("Optional local Ollama unavailable (%s); using deterministic fallback", error)
    return fallback


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS events (
            id TEXT PRIMARY KEY, source TEXT NOT NULL, system TEXT NOT NULL,
            timestamp TEXT NOT NULL, message TEXT NOT NULL, job TEXT,
            fingerprint TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS incidents (
            id TEXT PRIMARY KEY, fingerprint TEXT UNIQUE NOT NULL, category TEXT NOT NULL,
            severity TEXT NOT NULL, impact TEXT NOT NULL, status TEXT NOT NULL,
            evidence TEXT NOT NULL, hypotheses TEXT NOT NULL, recommendations TEXT NOT NULL,
            event_count INTEGER NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS audit (
            id TEXT PRIMARY KEY, time TEXT NOT NULL, action TEXT NOT NULL,
            incident_id TEXT, detail TEXT NOT NULL
        );
    """)
    return db


@contextmanager
def db_session():
    db = connect()
    try:
        with db:
            yield db
    finally:
        db.close()


def classify(event: dict) -> tuple[str, str, str, list[str], list[str], list[str]]:
    text = (event["message"] + " " + (event.get("job") or "")).lower()
    rules = [
        ("database", ("hana", "database", "sql", "connection refused")),
        ("capacity", ("memory", "oom", "disk full", "filesystem", "space")),
        ("connectivity", ("timeout", "network", "unreachable", "tls", "certificate", "dns")),
        ("batch_job", ("job", "batch", "failed job", "background")),
        ("application", ("http 5", "abap", "dispatcher", "startup", "crash", "error")),
    ]
    category = next((name for name, words in rules if any(word in text for word in words)), "other")
    critical_markers = ("down", "unavailable", "outage", "oom", "disk full", "connection refused")
    severity = "critical" if any(word in text for word in critical_markers) else ("high" if "error" in text or "failed" in text else "medium")
    impact = {
        "database": "Potential loss of application database connectivity; verify service and database health.",
        "capacity": "Potential workload degradation or interruption due to resource exhaustion.",
        "connectivity": "Potential interruption between dependent components or clients.",
        "batch_job": "Potential delay to the named background workload; business impact is not inferred.",
        "application": "Potential application function interruption; scope requires operator validation.",
        "other": "Impact is undetermined; operator assessment is required.",
    }[category]
    evidence = [f"{event['source']} event on {event['system']}: {event['message']}"]
    if event.get("job"):
        evidence.append(f"Reported job identifier: {event['job']}")
    hypotheses = [generate_hypothesis(event, category)]
    recommendations = {
        "database": ["Check database process and service health.", "Review application-to-database connectivity and recent changes."],
        "capacity": ["Inspect memory, filesystem and process utilization.", "Confirm capacity thresholds and recent workload changes."],
        "connectivity": ["Check name resolution, route, firewall and TLS validity hop by hop.", "Compare source and destination endpoint/port configuration."],
        "batch_job": ["Inspect the job log and dependency status.", "Confirm whether retry is safe before rerunning the job."],
        "application": ["Review application startup logs and recent configuration/image changes.", "Check dependent services and health probes."],
        "other": ["Collect timestamped component logs and establish the affected scope.", "Escalate for operator triage if impact is unclear."],
    }[category]
    return category, severity, impact, evidence, hypotheses, recommendations


def ingest(event: dict) -> dict:
    event = validate_event(event)
    category, severity, impact, evidence, hypotheses, recommendations = classify(event)
    canonical = " ".join(event["message"].lower().split())
    # Small transparent signatures merge only a few explicit recurring symptom phrases.
    # Other messages use exact normalized text to avoid unsafe broad correlation.
    signature = canonical
    for phrase in ("hana connection refused", "filesystem space threshold exceeded", "tls certificate validation error"):
        if phrase in canonical:
            signature = phrase
            break
    fingerprint = "|".join((event["system"].lower(), event.get("job", "").lower(), signature))
    with LOCK, db_session() as db:
        prior = db.execute("SELECT id FROM incidents WHERE fingerprint=?", (fingerprint,)).fetchone()
        event_id = str(uuid.uuid4())
        db.execute("INSERT INTO events VALUES (?,?,?,?,?,?,?,?)", (event_id,event["source"],event["system"],event["timestamp"],event["message"],event.get("job"),fingerprint,now()))
        if prior:
            current = db.execute("SELECT evidence FROM incidents WHERE id=?", (prior["id"],)).fetchone()
            all_evidence = json.loads(current["evidence"])
            all_evidence.extend(item for item in evidence if item not in all_evidence)
            db.execute("UPDATE incidents SET event_count=event_count+1, evidence=?, updated_at=? WHERE id=?", (json.dumps(all_evidence),now(), prior["id"]))
            incident_id = prior["id"]
            duplicate = True
        else:
            incident_id = str(uuid.uuid4())
            db.execute("INSERT INTO incidents VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", (incident_id,fingerprint,category,severity,impact,"open",json.dumps(evidence),json.dumps(hypotheses),json.dumps(recommendations),1,now(),now()))
            duplicate = False
        db.execute("INSERT INTO audit VALUES (?,?,?,?,?)", (str(uuid.uuid4()),now(),"event_ingested",incident_id,json.dumps({"duplicate":duplicate,"event_id":event_id})))
    LOG.info("event ingested incident=%s duplicate=%s", incident_id, duplicate)
    return {"incident_id": incident_id, "event_id": event_id, "duplicate": duplicate, "category": category, "severity": severity}


def validate_event(event: object) -> dict:
    required = {"source", "system", "timestamp", "message"}
    if not isinstance(event, dict):
        raise ValueError("Each event must be a JSON object")
    missing = required - event.keys()
    if missing:
        raise ValueError(f"Each event needs: {', '.join(sorted(missing))}")
    if not isinstance(event["source"], str) or event["source"] not in VALID_SOURCES:
        raise ValueError(f"source must be one of {sorted(VALID_SOURCES)}")
    for key in ("system", "timestamp", "message"):
        if not isinstance(event[key], str) or not event[key].strip() or len(event[key]) > 2000:
            raise ValueError(f"{key} must be a non-empty string of at most 2000 characters")
    try:
        datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("timestamp must use an ISO-8601 date/time") from exc
    if "job" in event and event["job"] is not None:
        if not isinstance(event["job"], str) or len(event["job"]) > 200:
            raise ValueError("job must be a string of at most 200 characters")
    return event


def incidents() -> list[dict]:
    with db_session() as db:
        rows = db.execute("SELECT * FROM incidents ORDER BY updated_at DESC").fetchall()
        result = []
        for row in rows:
            item = dict(row)
            systems = db.execute(
                "SELECT DISTINCT system FROM events WHERE fingerprint=? ORDER BY system",
                (row["fingerprint"],),
            ).fetchall()
            item["system"] = ", ".join(record["system"] for record in systems) or "unknown"
            for key in ("evidence", "hypotheses", "recommendations"):
                item[key] = json.loads(item[key])
            result.append(item)
    return result


def audit_rows() -> list[dict]:
    with db_session() as db:
        return [dict(r) for r in db.execute("SELECT * FROM audit ORDER BY time DESC")]


def request_action(incident_id: str, action: str, approved: bool) -> dict:
    """Only records an approval-gated simulated request; never executes a remediation."""
    if not action or len(action) > 300:
        raise ValueError("action must be 1..300 characters")
    status = "approved_simulation_only" if approved else "approval_required"
    with db_session() as db:
        exists = db.execute("SELECT id FROM incidents WHERE id=?", (incident_id,)).fetchone()
        if not exists:
            raise KeyError("incident not found")
        db.execute("INSERT INTO audit VALUES (?,?,?,?,?)", (str(uuid.uuid4()),now(),"simulated_action_request",incident_id,json.dumps({"action":action,"approved":approved,"status":status})))
    return {"status":status,"executed":False,"message":"No corrective action is ever executed by this prototype."}


def load_samples() -> list[dict]:
    with (ROOT / "data" / "synthetic_events.json").open(encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, list):
        raise ValueError("synthetic data must be a JSON array")
    return value


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status: int, value: object) -> None:
        body = json.dumps(value, indent=2).encode()
        self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/":
            try:
                body = INDEX_PATH.read_bytes()
            except OSError:
                self.send_json(500, {"error":"dashboard file is unavailable"})
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'self'; script-src 'self'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif path in {"/app.js", "/styles.css"}:
            asset = ROOT / "ui" / path.lstrip("/")
            try:
                body = asset.read_bytes()
            except OSError:
                self.send_json(404, {"error":"asset not found"})
                return
            content_type = "text/javascript; charset=utf-8" if path.endswith(".js") else "text/css; charset=utf-8"
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif path == "/api/incidents": self.send_json(200, incidents())
        elif path == "/api/export/itsm.json":
            payload = [{"number": "VEGAH-" + item["id"][:8].upper(), "state":item["status"], "priority":item["severity"], "category":item["category"], "description":item["evidence"], "work_notes":{"hypotheses":item["hypotheses"],"recommendations":item["recommendations"]}, "source":"synthetic-lab"} for item in incidents()]
            self.send_json(200, payload)
        elif path == "/api/audit": self.send_json(200, audit_rows())
        elif path == "/health": self.send_json(200, {"status":"ok","mode":"local-read-only"})
        else: self.send_json(404,{"error":"not found"})

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        try:
            if path == "/api/demo":
                samples = [validate_event(event) for event in load_samples()]
                self.send_json(201,[ingest(e) for e in samples])
                return
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 1_000_000: raise ValueError("body must be between 1 and 1000000 bytes")
            payload = json.loads(self.rfile.read(length))
            if path == "/api/events":
                batch = payload if isinstance(payload,list) else [payload]
                if not batch or len(batch)>100: raise ValueError("provide 1..100 events")
                batch = [validate_event(event) for event in batch]
                self.send_json(201,[ingest(event) for event in batch])
            elif path.startswith("/api/incidents/") and path.endswith("/actions"):
                if not isinstance(payload, dict): raise ValueError("action request must be a JSON object")
                incident_id = path.split("/")[3]
                self.send_json(200,request_action(incident_id,str(payload.get("action","")),payload.get("approved") is True))
            else: self.send_json(404,{"error":"not found"})
        except (ValueError, json.JSONDecodeError) as exc: self.send_json(400,{"error":str(exc)})
        except KeyError as exc: self.send_json(404,{"error":str(exc)})
        except Exception:
            LOG.exception("request failed"); self.send_json(500,{"error":"internal error; see local application log"})

    def log_message(self, fmt: str, *args: object) -> None:
        LOG.info("http %s - %s", self.address_string(), fmt % args)


def main() -> None:
    host = os.environ.get("VEGAH_HOST", "127.0.0.1")
    port = int(os.environ.get("VEGAH_PORT", "8000"))
    if host not in {"127.0.0.1", "localhost", "::1"}:
        raise SystemExit("Refusing non-loopback bind: this unauthenticated teaching app is local-only")
    connect().close()
    server = ThreadingHTTPServer((host,port),Handler)
    LOG.info("listening at http://%s:%s (loopback only)",host,port)
    try: server.serve_forever()
    except KeyboardInterrupt: LOG.info("stopped")
    finally: server.server_close()


if __name__ == "__main__": main()
