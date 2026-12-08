import os
import threading
import unittest
from unittest.mock import patch
from http.client import HTTPConnection
from http.server import HTTPServer
from access import API

class TestAccess(unittest.TestCase):
    def test_local_endpoint(self):
        with patch.dict(os.environ, {"DEMO_TOKEN": "test-only"}):
            server = HTTPServer(("127.0.0.1", 0), API)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                for token, status in [("wrong", 401), ("test-only", 200)]:
                    conn = HTTPConnection("127.0.0.1", server.server_port)
                    conn.request("POST", "/experiments/baseline",
                                 headers={"Authorization": "Bearer " + token})
                    response = conn.getresponse()
                    self.assertEqual(response.status, status)
                    response.read()
                    conn.close()
            finally:
                server.shutdown()
                server.server_close()
                thread.join()
