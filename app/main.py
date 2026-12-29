"""Small dependency-free Python web app (stdlib http.server).

Kept framework-free so the image stays tiny and the focus of this repo is
the container + CI/CD pipeline, not the app itself.
"""
from __future__ import annotations
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

APP_NAME = os.environ.get("APP_NAME", "cloud-demo-app")
VERSION = os.environ.get("APP_VERSION", "dev")

def health() -> dict:
    return {"status": "ok", "app": APP_NAME, "version": VERSION}

def greeting(name: str = "world") -> dict:
    return {"message": f"Hello, {name}!", "app": APP_NAME, "version": VERSION}

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802 (stdlib naming)
        if self.path == "/health":
            payload, status = health(), 200
        elif self.path.startswith("/hello"):
            name = self.path.split("name=")[-1] if "name=" in self.path else "world"
            payload, status = greeting(name), 200
        else:
            payload, status = {"error": "not found"}, 404
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # keep container logs clean
        pass

def main():  # pragma: no cover
    port = int(os.environ.get("PORT", "8080"))
    print(f"{APP_NAME} {VERSION} listening on :{port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()

if __name__ == "__main__":
    main()
