import tempfile
import unittest
import os
import sys
import json
import threading
from pathlib import Path
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app

class IncidentAnalyzerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path_patch = patch.object(app, "DB_PATH", Path(self.temp.name) / "test.sqlite3")
        self.path_patch.start()
        app.connect().close()

    def tearDown(self):
        self.path_patch.stop()
        self.temp.cleanup()

    def sample(self, message="HANA connection refused"):
        return {"source":"sap_log","system":"S4D","timestamp":"2026-12-12T09:12:00Z","message":message}

    def api(self, path, method="GET", payload=None):
        data = None if payload is None else json.dumps(payload).encode()
        request = Request(self.base_url + path, data=data, method=method,
                          headers={"Content-Type":"application/json"})
        with urlopen(request, timeout=3) as response:
            body = response.read()
            content_type = response.headers.get("Content-Type", "")
            decoded = json.loads(body) if body and "application/json" in content_type else body
            return response.status, decoded, response.headers

    def test_ingest_classifies_critical_database_event(self):
        result = app.ingest(self.sample())
        item = app.incidents()[0]
        self.assertEqual(result["severity"], "critical")
        self.assertEqual(item["category"], "database")
        self.assertIn("not a confirmed root cause", item["hypotheses"][0])
        self.assertEqual(item["event_count"], 1)

    def test_duplicate_is_correlated_and_audited(self):
        first = app.ingest(self.sample())
        second = app.ingest(self.sample("HANA   connection refused"))
        self.assertEqual(first["incident_id"], second["incident_id"])
        self.assertTrue(second["duplicate"])
        self.assertEqual(app.incidents()[0]["event_count"], 2)
        self.assertEqual(len(app.audit_rows()), 2)

    def test_related_hana_symptom_across_sources_is_correlated(self):
        first = self.sample("Dispatcher reports HANA connection refused; startup incomplete")
        second = self.sample("HANA connection refused; availability check failed")
        second["source"] = "monitoring_alert"
        a = app.ingest(first); b = app.ingest(second)
        self.assertEqual(a["incident_id"], b["incident_id"])
        self.assertEqual(app.incidents()[0]["event_count"], 2)
        self.assertEqual(len(app.incidents()[0]["evidence"]), 2)

    def test_input_validation_rejects_unknown_source(self):
        event = self.sample(); event["source"] = "unknown"
        with self.assertRaises(ValueError): app.ingest(event)

    def test_action_never_executes(self):
        incident_id = app.ingest(self.sample())["incident_id"]
        response = app.request_action(incident_id,"restart service",True)
        self.assertFalse(response["executed"])
        self.assertEqual(response["status"],"approved_simulation_only")

    def test_demo_data_has_expected_sources(self):
        sources = {e["source"] for e in app.load_samples()}
        self.assertEqual(sources, {"sap_log","monitoring_alert","failed_job"})

    def test_optional_llm_unavailable_uses_rule_fallback(self):
        with patch.dict(os.environ, {"VEGAH_LLM_PROVIDER":"ollama"}), patch.object(app, "urlopen", side_effect=app.URLError("offline")):
            hypothesis = app.generate_hypothesis(self.sample(), "database")
        self.assertIn("Rule-based hypothesis", hypothesis)
        self.assertIn("not a confirmed root cause", hypothesis)

    def test_dashboard_and_static_assets_are_served_safely(self):
        status, body, headers = self.api("/")
        self.assertEqual(status, 200)
        self.assertIn(b"Incident review", body)
        self.assertIn("default-src 'none'", headers["Content-Security-Policy"])
        _, js, js_headers = self.api("/app.js")
        self.assertIn(b"textContent", js)
        self.assertNotIn(b"innerHTML", js)
        self.assertIn("text/javascript", js_headers["Content-Type"])
        _, css, css_headers = self.api("/styles.css")
        self.assertIn(b".incident", css)
        self.assertIn("text/css", css_headers["Content-Type"])

    def test_demo_api_analysis_persistence_audit_and_itsm_export(self):
        _, ingested, _ = self.api("/api/demo", "POST")
        self.assertEqual(len(ingested), 5)
        _, records, _ = self.api("/api/incidents")
        self.assertEqual(len(records), 4)
        self.assertEqual(sum(row["event_count"] for row in records), 5)
        self.assertEqual(sum(row["event_count"] > 1 for row in records), 1)
        self.assertTrue(any(row["evidence"] for row in records))
        self.assertEqual({row["system"] for row in records}, {"S4D", "S4Q", "S4P"})
        _, audit, _ = self.api("/api/audit")
        self.assertEqual(len(audit), 5)
        _, export, _ = self.api("/api/export/itsm.json")
        self.assertEqual(len(export), 4)
        self.assertIn("description", export[0])
        # A fresh request opens a fresh SQLite connection and sees prior records.
        _, persisted, _ = self.api("/api/incidents")
        self.assertEqual(len(persisted), 4)

    def test_event_api_validation_and_action_approval_gate(self):
        _, result, _ = self.api("/api/events", "POST", self.sample("Application error"))
        incident_id = result[0]["incident_id"]
        _, denied, _ = self.api(f"/api/incidents/{incident_id}/actions", "POST", {"action":"restart","approved":False})
        self.assertEqual(denied["status"], "approval_required")
        self.assertFalse(denied["executed"])
        _, approved, _ = self.api(f"/api/incidents/{incident_id}/actions", "POST", {"action":"restart","approved":True})
        self.assertEqual(approved["status"], "approved_simulation_only")
        self.assertFalse(approved["executed"])
        _, audit, _ = self.api("/api/audit")
        self.assertEqual(sum(row["action"] == "simulated_action_request" for row in audit), 2)

    def test_invalid_batch_is_rejected_without_partial_ingestion(self):
        malformed = self.sample("bad later event")
        malformed["source"] = ["wrong-type"]
        request = Request(self.base_url + "/api/events", data=json.dumps([self.sample("first"), malformed]).encode(), method="POST", headers={"Content-Type":"application/json"})
        with self.assertRaises(HTTPError) as error:
            urlopen(request, timeout=3)
        self.assertEqual(error.exception.code, 400)
        self.assertEqual(app.incidents(), [])

    def test_malformed_json_is_http_400(self):
        request = Request(self.base_url + "/api/events", data=b"{broken", method="POST", headers={"Content-Type":"application/json"})
        with self.assertRaises(HTTPError) as error:
            urlopen(request, timeout=3)
        self.assertEqual(error.exception.code, 400)

if __name__ == "__main__":
    unittest.main(verbosity=2)
