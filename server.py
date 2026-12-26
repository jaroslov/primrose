# /// script
# dependencies = ["pypdf==6.21.4"]
# ///
"""Serve Primer and read the final, text-based page of a graded folio."""
import io
import re
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from pypdf import PdfReader


def read_call(data):
    page = PdfReader(io.BytesIO(data)).pages[-1]
    # PDF layout can add indentation or padding to a standalone grade line.
    calls = []
    for line in page.extract_text().splitlines():
        match = re.fullmatch(r"PRIMER1 ([a-f0-9]{16} [CIU]{6} [a-z]+(?: C\* [a-z]+)?)",
                             line.strip())
        if match:
            calls.append(match[1])
    if len(calls) != 1:
        raise ValueError("Expected one Primer call")
    return calls[0].encode()


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args):
        super().__init__(*args, directory=str(Path(__file__).parent / "web"))

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_POST(self):
        if self.path != "/grade" or self.headers.get("Content-Type") != "application/pdf":
            return self.send_error(400)
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 20_000_000:
                return self.send_error(413)
            call = read_call(self.rfile.read(size))
        except Exception:
            return self.send_error(422, "Cannot read Primer response")
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(call)


if __name__ == "__main__":
    host = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
    print(f"Primer at http://{host}:8123")
    ThreadingHTTPServer((host, 8123), Handler).serve_forever()
