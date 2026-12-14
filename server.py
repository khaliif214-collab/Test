
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
import os

UPSTREAM = "https://streamable.com/e/0p114r"

class Handler(BaseHTTPRequestHandler):

    def send_html(self, content, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):

        path = urlsplit(self.path).path

        if path == "/":
            path = "/index.html"

        if path == "/index.html":
            try:
                with open("index.html", "rb") as f:
                    content = f.read()

                self.send_html(content)
            except FileNotFoundError:
                self.send_error(404, "index.html not found")
            return

        if path == "/embed/123":

            request = Request(
                UPSTREAM,
                headers={
                    "User-Agent": "Mozilla/5.0",
                    "Accept": "text/html"
                }
            )

            try:
                response = urlopen(request, timeout=30)
                content = response.read()
                content_type = response.headers.get(
                    "Content-Type",
                    "text/html; charset=utf-8"
                )
                status = response.status
                cookies = response.headers.get_all("Set-Cookie", [])

                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(content)))

                for cookie in cookies:
                    self.send_header("Set-Cookie", cookie)

                self.end_headers()
                self.wfile.write(content)

                response.close()

            except HTTPError as error:
                self.send_error(
                    error.code,
                    "Streamable rejected the request"
                )

            except (URLError, TimeoutError) as error:
                self.send_error(
                    502,
                    "Could not reach Streamable: " + str(error)
                )

            return

        self.send_error(404)


port = int(os.environ.get("PORT", 10000))

server = HTTPServer(("0.0.0.0", port), Handler)

print("Server running on port", port)

server.serve_forever()
