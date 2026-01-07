import http.server
from settings import TEMPLATES_DIR

class CustomHandler(http.server.BaseHTTPRequestHandler):

    def do_GET(self):

        path = self.path
        if path == "/":
            filename = "index.html"
        elif path == "/about":
            filename = "about.html"
        elif path == "/thanks":
            filename = "thanks.html"
        else:
            self.send_error(404, "Page not found")
            return

        filepath = TEMPLATES_DIR / filename
        if not filepath.exists():
            self.send_error(404)
            return

        with open(filepath, "r", encoding="utf-8") as f: html = f.read()
        html_bytes = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html_bytes)