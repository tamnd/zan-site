#!/usr/bin/env python3
"""Preview site/ with the URL rules of Cloudflare static assets.

Usage: python3 tools/serve.py [PORT]

/docs/installation serves site/docs/installation.html, and an unknown path
serves site/404.html with status 404. The default port is 8000.
"""

import http.server
import pathlib
import sys

SITE = pathlib.Path(__file__).resolve().parent.parent / "site"


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SITE), **kwargs)

    def send_head(self):
        path = self.path.split("?", 1)[0].split("#", 1)[0]
        target = SITE / path.lstrip("/")
        if not path.endswith("/") and not target.exists() and target.with_suffix(".html").is_file():
            self.path = path + ".html"
        elif not target.exists():
            self.send_response(404)
            body = (SITE / "404.html").read_bytes()
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return None
        return super().send_head()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"Serving {SITE} on http://localhost:{port}/")
    http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
