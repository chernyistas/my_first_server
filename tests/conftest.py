import threading
import time

import pytest
import requests

from app.server import run
from app.settings import HOST, PORT


@pytest.fixture(scope="session")
def server_url() -> str:
    """Запускаем HTTP-сервер в отдельном потоке на время тест-сессии."""
    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    time.sleep(0.2)

    base_url = f"http://{HOST}:{PORT}"
    return base_url


class TestClient:
    """HTTP-клиент для интегрированных тестов."""

    def __init__(self, base_url: str) -> None:
        """Сохраняет базовый URL сервера"""
        self.base_url = base_url

    def _make_url(self, path: str) -> str:
        """Преобразование относительного пути в полный."""
        if path.startswith("http://") or path.startswith("https://"):
            return path

        if not path.startswith("/"):
            path = "/" + path

        return f"{self.base_url}{path}"

    def get(self, path: str) -> requests.Response:
        """Отправляет GET-запрос на указанный путь."""
        url = self._make_url(path)
        return requests.get(url)

    def post(self, path: str, data: dict[str, str], allow_redirects: bool = True) -> requests.Response:
        """Отправляет POST-запрос с форм данными."""
        url = self._make_url(path)
        return requests.post(url, data=data, allow_redirects=allow_redirects)


@pytest.fixture(scope="session")
def client(server_url: str) -> TestClient:
    """Создаёт тестовый HTTP-клиент для работы с запущенным сервером."""
    return TestClient(server_url)
