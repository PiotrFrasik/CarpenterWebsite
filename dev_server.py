"""Local preview: the frontend and the Django API under one address.

On the server nginx does the same job: files from frontend/, and /api/,
/admin-stolarz/, /media/, /static/ and /calendar/ passed on to Django. This script is
only for local work (standard library, no install); never use it in production.

    python dev_server.py                                   # Django from docker compose
    python dev_server.py --backend http://127.0.0.1:8000   # manage.py runserver

Then open http://localhost:5500.
"""

import argparse
import http.client
import http.server
from functools import partial
from pathlib import Path
from urllib.parse import urlsplit

FRONTEND_DIR = Path(__file__).resolve().parent / "frontend"
BACKEND_PATHS = {"api", "admin-stolarz", "media", "static", "calendar"}

# Headers that describe one connection, not the request or response itself.
HOP_BY_HOP = {
    "connection",
    "keep-alive",
    "proxy-connection",
    "te",
    "trailer",
    "transfer-encoding",
    "upgrade",
}
# Set again by this server or recalculated below.
SKIP_RESPONSE_HEADERS = HOP_BY_HOP | {"content-length", "date", "server"}


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, backend, **kwargs):
        self.backend = backend
        super().__init__(*args, **kwargs)

    def do_GET(self):
        if self.is_backend_path():
            self.proxy()
        else:
            super().do_GET()

    def do_HEAD(self):
        if self.is_backend_path():
            self.proxy()
        else:
            super().do_HEAD()

    def do_POST(self):
        if self.is_backend_path():
            self.proxy()
        else:
            self.send_error(405)

    do_PUT = do_PATCH = do_DELETE = do_OPTIONS = do_POST

    def is_backend_path(self):
        first_part = urlsplit(self.path).path.split("/")[1]
        return first_part in BACKEND_PATHS

    def proxy(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else None
        # The Host header goes on unchanged (like nginx's "proxy_set_header
        # Host $host"), so ALLOWED_HOSTS and the admin's CSRF check see the
        # address the browser used.
        headers = {
            name: value
            for name, value in self.headers.items()
            if name.lower() not in HOP_BY_HOP
        }
        connection = http.client.HTTPConnection(
            self.backend.hostname, self.backend.port, timeout=60
        )
        try:
            connection.request(self.command, self.path, body=body, headers=headers)
            response = connection.getresponse()
            data = response.read()
        except OSError as error:
            self.send_error(
                502, f"Django is not reachable at {self.backend.geturl()}: {error}"
            )
            return
        finally:
            connection.close()

        self.send_response(response.status, response.reason)
        for name, value in response.getheaders():
            if name.lower() not in SKIP_RESPONSE_HEADERS:
                self.send_header(name, value)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def end_headers(self):
        if not self.is_backend_path():
            # Always ask before using a cached copy, so an edited file shows
            # up after a normal reload.
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--port", type=int, default=5500)
    parser.add_argument(
        "--backend",
        default="http://127.0.0.1:8001",
        help="Django address (default: the web service from docker compose)",
    )
    args = parser.parse_args()

    backend = urlsplit(args.backend)
    handler = partial(Handler, backend=backend, directory=FRONTEND_DIR)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    print(f"http://localhost:{args.port}  (API: {args.backend})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
