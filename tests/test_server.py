import requests

from tests.conftest import TestClient


def test_root_page(server_url: str) -> None:
    """Тест главной страницы кодом 200."""
    response = requests.get(f"{server_url}")
    assert response.status_code == 200


def test_main_page(server_url: str) -> None:
    """Тест главной страницы на заголовок."""
    response = requests.get(f"{server_url}/")
    assert "Главная страница" in response.text


def test_about_page(server_url: str) -> None:
    """Тест на то, что главная страница доступна и содержит текст 'О нас'."""
    responses = requests.get(f"{server_url}/about")
    assert responses.status_code == 200
    assert "О нас" in responses.text


def test_thanks_page(client: TestClient) -> None:
    """Тест на доступность страницы и содержание благодарности для пользователя."""
    response = client.get("/thanks")
    assert response.status_code == 200

    assert "Спасибо" in response.text


def test_submit_form_redirects_to_thanks(client: TestClient) -> None:
    """Проверяет, что успешная отправка формы /submit приводит к редиректу на страницу /thanks."""
    form_data = {
        "username": "Стас",
        "message": "Привет",
    }

    response = client.post("/submit", data=form_data, allow_redirects=False)

    assert response.status_code in (302, 303)
    assert "/thanks" in response.headers["Location"]
