"""Loopback-only REST API for the clearly synthetic score dataset."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DATA = Path(__file__).with_name("synthetic_scores.json")


class ScoresHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/api/scores":
            self.send_error(404, "Use /api/scores")
            return
        body = DATA.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def make_server(port=8000):
    return ThreadingHTTPServer(("127.0.0.1", port), ScoresHandler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    with make_server(args.port) as server:
        print(f"Synthetic REST API: http://127.0.0.1:{server.server_port}/api/scores", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
