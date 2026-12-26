"""Game room: run `python server.py`, then open http://localhost:8000"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import arcade
from game import play

PAGE = Path(__file__).with_name("index.html")

class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, kind):
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.send(200, PAGE.read_bytes(), "text/html")
        else:
            self.send(404, b"Not found", "text/plain")

    def do_POST(self):
        if self.path not in ("/api/state", "/api/arcade"):
            return self.send(404, b"Not found", "text/plain")
        try:
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            result, code = arcade.handle(data) if self.path == "/api/arcade" else play(data["game"], data["moves"], bool(data.get("ai"))), 200
        except (ValueError, KeyError, TypeError) as error:
            result, code = {"error": str(error)}, 400
        self.send(code, json.dumps(result).encode(), "application/json")

def make_server():
    # Windows may block or reserve a port, so try several. 0 means any free port.
    for port in (8000, 8080, 5500, 8765, 0):
        try:
            return ThreadingHTTPServer(("127.0.0.1", port), Handler)
        except OSError:
            print(f"Port {port} is not available, trying another...")
    raise SystemExit("Could not start the server on any port.")

if __name__ == "__main__":
    server = make_server()
    print(f"Open http://localhost:{server.server_port}", flush=True)
    server.serve_forever()
