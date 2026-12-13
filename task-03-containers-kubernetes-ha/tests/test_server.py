import sys
import threading
import unittest
from pathlib import Path
from urllib.request import urlopen
from http.server import HTTPServer
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from server import Handler

class DemoServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.thread.join(timeout=2)

    def test_health_and_readiness(self):
        for path in ("/health", "/ready"):
            with urlopen(self.base + path, timeout=2) as response:
                self.assertEqual(response.status, 200)
                self.assertIn(b'"status":"ok"', response.read())

    def test_unknown_path_is_not_found(self):
        from urllib.error import HTTPError
        with self.assertRaises(HTTPError) as error:
            urlopen(self.base + "/missing", timeout=2)
        self.assertEqual(error.exception.code, 404)

if __name__ == "__main__": unittest.main(verbosity=2)
