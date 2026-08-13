"""Простые тесты для CRM."""

import os
import pytest
import server

TEST_DB = "test_leads.db"


@pytest.fixture(autouse=True)
def setup_test_db():
    server.DB_FILE = TEST_DB
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)
    server.init_db()
    yield
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)
    server.DB_FILE = "leads.db"


def test_create_lead():
    """Создание лида."""
    with server.app.test_client() as c:
        resp = c.post(
            "/api/leads",
            json={
                "name": "Иван Иванов",
                "phone": "+7 999 123-45-67",
                "source": "Холодный",
                "owner": "Лидоруб",
                "stage": "Новый лид",
                "tzRequested": False,
            },
        )
        assert resp.status_code == 200


def test_get_leads():
    """Получение списка."""
    with server.app.test_client() as c:
        # Создаём лида
        c.post(
            "/api/leads",
            json={
                "name": "Иван",
                "phone": "1234567",
                "source": "Холодный",
                "owner": "Лидоруб",
                "stage": "Новый лид",
            },
        )
        # Получаем
        resp = c.get("/api/leads")
        assert resp.status_code == 200
        assert len(resp.json) == 1


def test_validation():
    """Валидация обязательных полей."""
    with server.app.test_client() as c:
        # Без имени
        resp = c.post(
            "/api/leads",
            json={
                "phone": "1234567",
                "source": "Холодный",
                "owner": "Лидоруб",
                "stage": "Новый лид",
            },
        )
        assert resp.status_code == 400


def test_duplicate():
    """Защита от дублей."""
    with server.app.test_client() as c:
        # Первый лид
        c.post(
            "/api/leads",
            json={
                "name": "Иван",
                "phone": "9991112233",
                "source": "Холодный",
                "owner": "Лидоруб",
                "stage": "Новый лид",
            },
        )
        # Второй с тем же телефоном
        resp = c.post(
            "/api/leads",
            json={
                "name": "Другой",
                "phone": "9991112233",
                "source": "Тёплый",
                "owner": "МОП",
                "stage": "Квалифицирован",
            },
        )
        assert resp.status_code == 409
