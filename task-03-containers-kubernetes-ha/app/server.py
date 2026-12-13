from http.server import BaseHTTPRequestHandler, HTTPServer
import os

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/", "/health", "/ready"):
            self.send_error(404); return
        body = (b'{"status":"ok","service":"vegah-demo"}' if self.path != "/" else (os.environ.get("APP_MESSAGE", "VEGAH local container demo") + "\n").encode())
        self.send_response(200); self.send_header("Content-Type", "application/json" if self.path != "/" else "text/plain")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args))

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
