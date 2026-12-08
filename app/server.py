"""Serve the dashboard and the model-independent confidence-gate API."""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import urlsplit

from research.calibrated_gate import gate_prediction


ROOT = Path(__file__).resolve().parents[1]
MAX_BODY_BYTES = 64 * 1024


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def translate_path(self, path: str) -> str:
        requested = urlsplit(path).path
        public_files = {"/": "index.html", "/index.html": "index.html", "/styles.css": "styles.css", "/app.js": "app.js"}
        return str(ROOT / public_files.get(requested, "__not_found__"))

    def _json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = urlsplit(self.path).path
        if path == "/api/v1/health":
            self._json(200, {"status": "ok", "inference": "model_not_configured"})
        elif path.startswith("/api/"):
            self._json(404, {"error": "not_found"})
        else:
            super().do_GET()

    def do_POST(self) -> None:
        if urlsplit(self.path).path != "/api/v1/gate":
            self._json(404, {"error": "not_found"})
            return
        if self.headers.get_content_type() != "application/json":
            self._json(415, {"error": "content_type_must_be_application_json"})
            return
        try:
            length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            self._json(400, {"error": "invalid_content_length"})
            return
        if length < 0:
            self._json(400, {"error": "invalid_content_length"})
            return
        if length > MAX_BODY_BYTES:
            self._json(413, {"error": "request_too_large"})
            return
        try:
            payload = json.loads(self.rfile.read(length))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._json(400, {"error": "invalid_json"})
            return
        if not isinstance(payload, dict):
            self._json(400, {"error": "expected_json_object"})
            return

        logits = payload.get("logits")
        temperature = payload.get("temperature")
        threshold = payload.get("threshold")
        numeric = (int, float)
        if (
            not isinstance(logits, list)
            or any(isinstance(value, bool) or not isinstance(value, numeric) for value in logits)
            or isinstance(temperature, bool)
            or not isinstance(temperature, numeric)
            or isinstance(threshold, bool)
            or not isinstance(threshold, numeric)
        ):
            self._json(422, {"error": "logits_temperature_and_threshold_are_required"})
            return
        try:
            result = gate_prediction(logits, temperature, threshold)
        except (TypeError, ValueError, OverflowError):
            self._json(422, {"error": "invalid_gate_input"})
            return
        self._json(200, result)


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("Fieldwise running at http://127.0.0.1:8000 (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
