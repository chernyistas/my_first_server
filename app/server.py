from http.server import HTTPServer

from app.handlers import CustomHandler
from app.settings import HOST, PORT


def run() -> None:
    """Запуск HTTP сервера."""
    server_address = (HOST, PORT)
    handler_class = CustomHandler
    httpd = HTTPServer(server_address, handler_class)
    print(f"Сервер запущен на http://{HOST}:{PORT}")
    httpd.serve_forever()


if __name__ == "__main__":
    run()
