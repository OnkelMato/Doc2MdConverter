"""Minimal REST service entry point."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json


HOST = "0.0.0.0"
PORT = 3243


class RequestHandler(BaseHTTPRequestHandler):
    """Handle HTTP requests for the service."""

    server_version = "Doc2MdConverter"
    sys_version = ""

    def do_GET(self) -> None:
        """Return service health for the heartbeat endpoint."""
        if self.path != "/heartbeat":
            self._send_json(404, {"error": "not_found"})
            return

        self._send_json(200, {"status": "alive"})

    def _send_json(self, status: int, payload: dict[str, str]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    """Start the HTTP server on the service port."""
    server = ThreadingHTTPServer((HOST, PORT), RequestHandler)
    print(f"Doc2MdConverter listening on {HOST}:{PORT}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Shutting down Doc2MdConverter", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
