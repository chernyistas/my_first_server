from http.server import HTTPServer
from settings import HOST, PORT
from handlers import CustomHandler

def run() -> None:
    """Запуск HTTP сервера."""
    server_address = (HOST, PORT)
    handler_class = CustomHandler
    httpd = HTTPServer(server_address, handler_class)
    print(f"Сервер запущен на http://{HOST}:{PORT}")
    httpd.serve_forever()


if __name__ == "__main__":
    run()
