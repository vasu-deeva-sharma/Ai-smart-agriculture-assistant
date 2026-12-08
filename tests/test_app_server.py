from email.message import Message
from io import BytesIO
import json
from pathlib import Path
import unittest

from app.server import Handler, MAX_BODY_BYTES, ROOT


class AppServerTests(unittest.TestCase):
    def post(self, path, body, content_type="application/json"):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        handler = object.__new__(Handler)
        handler.path = path
        handler.headers = Message()
        handler.headers["Content-Type"] = content_type
        handler.headers["Content-Length"] = str(len(body))
        handler.rfile = BytesIO(body)
        handler.wfile = BytesIO()
        response = {}
        handler.send_response = lambda code, *_: response.update(status=code)
        handler.send_header = lambda *_: None
        handler.end_headers = lambda: None
        handler.do_POST()
        response["body"] = json.loads(handler.wfile.getvalue())
        return response["status"], response["body"]

    def test_gate_endpoint_returns_abstention(self):
        status, result = self.post("/api/v1/gate", {"logits": [1, 0], "temperature": 1, "threshold": 0.8})
        self.assertEqual(status, 200)
        self.assertEqual(result["action"], "ask")
        self.assertEqual(result["candidate_indices"], [0, 1])

    def test_gate_endpoint_rejects_invalid_temperature(self):
        status, result = self.post("/api/v1/gate", {"logits": [1, 0], "temperature": 0, "threshold": 0.8})
        self.assertEqual(status, 422)
        self.assertEqual(result["error"], "invalid_gate_input")

    def test_gate_endpoint_rejects_non_json(self):
        status, result = self.post("/api/v1/gate", b"{}", "text/plain")
        self.assertEqual(status, 415)
        self.assertEqual(result["error"], "content_type_must_be_application_json")

    def test_gate_endpoint_rejects_oversized_request(self):
        status, result = self.post("/api/v1/gate", b" " * (MAX_BODY_BYTES + 1))
        self.assertEqual(status, 413)
        self.assertEqual(result["error"], "request_too_large")

    def test_unknown_api_path_is_not_served(self):
        status, result = self.post("/api/v1/other", {})
        self.assertEqual(status, 404)
        self.assertEqual(result["error"], "not_found")

    def test_static_server_does_not_expose_repository_files(self):
        handler = object.__new__(Handler)
        self.assertEqual(handler.translate_path("/"), str(ROOT / "index.html"))
        self.assertFalse(Path(handler.translate_path("/.git/config")).exists())


if __name__ == "__main__":
    unittest.main()
