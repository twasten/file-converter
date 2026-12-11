"""Local test server for the converter.

    python tools/serve.py          -> http://localhost:8765

Opening index.html by double-click does not work: browsers block modules, workers and
fetch() on file:// pages. This serves the web/ folder with the right file types.
localhost counts as a secure origin, so the service worker and "Install app" work here too.
"""
import functools
import http.server
import sys
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent / "web"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".js": "text/javascript",
        ".mjs": "text/javascript",
        ".wasm": "application/wasm",
        ".webmanifest": "application/manifest+json",
        ".json": "application/json",
        ".svg": "image/svg+xml",
    }

    def end_headers(self):
        # Without this the browser keeps old copies of ui.js/core.js while you edit them.
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()


if __name__ == "__main__":
    handler = functools.partial(Handler, directory=str(WEB))
    with http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler) as srv:
        print(f"Serving {WEB} at http://localhost:{PORT}  (Ctrl+C to stop)")
        srv.serve_forever()
