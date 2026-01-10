import http.server
import logging
from pathlib import Path
from urllib.parse import parse_qs

from app.settings import TEMPLATES_DIR

LOGS_DIR = TEMPLATES_DIR.parent / "logs"
LOGS_DIR.mkdir(exist_ok=True)

LOG_FILE = LOGS_DIR / "messages.log"

logging.basicConfig(filename=str(LOG_FILE), level=logging.INFO, format="%(asctime)s - %(message)s", encoding="utf-8")
logger = logging.getLogger(__name__)


class CustomHandler(http.server.BaseHTTPRequestHandler):
    """Класс представляющий сборный хендлер, который обслуживает HTML шаблоны"""

    last_username: str | None = None
    last_message: str | None = None

    def _get_mime_type(self, filepath: Path) -> str:
        """Определяем MIME-тип по расширению файла"""
        suffix = filepath.suffix.lower()
        if suffix == ".css":
            return "text/css"
        if suffix == ".js":
            return "application/javascript"
        if suffix in {".png", ".jpg", ".jpeg", ".gif", ".ico"}:
            return "image/" + suffix.lstrip(".")
        return "application/octet-stream"

    def _serve_static(self, filepath: Path) -> None:
        """Метод для статических файлов (CSS, JS, картинки)."""
        with open(filepath, "rb") as f:
            content = f.read()

        mime_type = self._get_mime_type(filepath)
        self.send_response(200)
        self.send_header("Content-Type", mime_type)
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self) -> None:
        """Метод для GET запросов и HTML шаблонов"""

        path = self.path
        if path.startswith("/static/"):
            relative = path.removeprefix("/static/")
            static_path = TEMPLATES_DIR.parent / "static" / relative
            print(f"DEBUG: Ищем файл: {static_path}")
            print(f"DEBUG: Существует: {static_path.exists()}")

            if static_path.exists():
                self._serve_static(static_path)
                return

            self.send_error(404)
            return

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

        with open(filepath, "r", encoding="utf-8") as f:
            html = f.read()

        if path == "/thanks":
            username = CustomHandler.last_username or ""
            message = CustomHandler.last_message or ""
            html = html.replace("{{username}}", username)
            html = html.replace("{{message}}", message)

        html_bytes = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html_bytes)

    def do_POST(self) -> None:
        """Обработка POST-запросов"""

        if self.path != "/submit":
            self.send_error(404, "Page not found")
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        body_bytes = self.rfile.read(content_length)
        body_str = body_bytes.decode("utf-8")

        form_data = parse_qs(body_str)
        username = form_data.get("username", [""])[0]
        message = form_data.get("message", [""])[0]

        CustomHandler.last_username = username
        CustomHandler.last_message = message

        logger.info("New message from %s: %s", username, message)

        self.send_response(302)
        self.send_header("Location", "/thanks")
        self.end_headers()
