
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):

    def do_GET(self):

        if self.path == "/":
            self.send_response(302)
            self.send_header("Location", "/index.html")
            self.end_headers()
            return

        if self.path == "/embed/123":
            content = b"""
            <!DOCTYPE html>
            <html>
            <body>
                <h2>My Test Embedded Video</h2>
                <video width="100%" controls>
                    <source
                      src="/proxy/video"
                      type="video/mp4">
                </video>
            </body>
            </html>
            """

            self.send_response(200)
            self.send_header(
                "Content-Type", "text/html; charset=utf-8"
            )
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return

        if self.path == "/proxy/video":
            self.send_error(501, "Use the existing MP4 proxy implementation")
            return

        if self.path == "/index.html":
            with open("index.html", "rb") as file:
                content = file.read()

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return

        self.send_error(404)

HTTPServer(("0.0.0.0", 10000), Handler).serve_forever()
