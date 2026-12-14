from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError

UPSTREAM = "https://www.w3schools.com/html/mov_bbb.mp4"

class Handler(BaseHTTPRequestHandler):

    def do_GET(self):

        if self.path == "/":
            self.path = "/index.html"

        if self.path == "/index.html":
            with open("index.html", "rb") as f:
                content = f.read()

            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return

        if self.path == "/embed/123":
            content = b"""
            <!DOCTYPE html>
            <html>
            <body>
                <h2>My Embedded Video</h2>
                <video width="100%" controls playsinline>
                    <source src="/proxy/video" type="video/mp4">
                </video>
            </body>
            </html>
            """

            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return

        if self.path == "/proxy/video":
            headers = {"User-Agent": "Mozilla/5.0"}

            browser_range = self.headers.get("Range")
            if browser_range:
                headers["Range"] = browser_range

            request = Request(UPSTREAM, headers=headers)

            try:
                response = urlopen(request, timeout=30)
            except HTTPError as error:
                response = error

            self.send_response(response.status)

            for header in [
                "Content-Type",
                "Content-Length",
                "Content-Range",
                "Accept-Ranges"
            ]:
                value = response.headers.get(header)
                if value:
                    self.send_header(header, value)

            self.end_headers()

            try:
                while True:
                    chunk = response.read(65536)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass
            finally:
                response.close()
            return

        self.send_error(404)

HTTPServer(("0.0.0.0", 10000), Handler).serve_forever()
