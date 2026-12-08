"""Optional private HTTP endpoint; local demonstration only."""
import os
import hmac
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from experiment import run

class API(BaseHTTPRequestHandler):
    def do_POST(self):
        token = os.environ.get("DEMO_TOKEN")
        supplied = self.headers.get("Authorization", "")
        if not token or not hmac.compare_digest(supplied, "Bearer " + token):
            self.send_error(401)
            return
        scenarios = {
            "/experiments/baseline": "experiments/baseline.json",
            "/experiments/alternative": "experiments/alternative.json",
        }
        if self.path not in scenarios:
            self.send_error(404)
            return
        result = run(scenarios[self.path])
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(result).encode())

if __name__ == "__main__":
    if not os.environ.get("DEMO_TOKEN"):
        raise SystemExit("Set DEMO_TOKEN before starting the local API")
    HTTPServer(("127.0.0.1", 8080), API).serve_forever()
