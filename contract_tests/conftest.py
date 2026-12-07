"""Обязательный контрактный тест преподавателя. Не редактировать — файл
защищён. CI перед прогоном тестов заменяет всю папку contract_tests/
копией из шаблона по тегу reference-v1 — правки здесь на результат не
влияют.
"""

import os
import time
import uuid

import httpx
import pytest

STUDENTS_API_URL = os.environ.get("STUDENTS_API_URL", "http://localhost:8001")
AUTH_SERVICE_URL = os.environ.get("AUTH_SERVICE_URL", "http://localhost:8002")


def _wait_until_healthy(c: httpx.Client, attempts: int = 30, delay: float = 2.0) -> None:
    last_error: Exception | None = None
    for _ in range(attempts):
        try:
            resp = c.get("/health")
            if resp.status_code == 200:
                return
        except httpx.HTTPError as exc:
            last_error = exc
        time.sleep(delay)
    raise RuntimeError(
        f"Сервис по адресу {c.base_url} не ответил 200 на /health за отведённое время"
    ) from last_error


@pytest.fixture(scope="session")
def students_client() -> httpx.Client:
    with httpx.Client(base_url=STUDENTS_API_URL, timeout=10.0) as c:
        _wait_until_healthy(c)
        yield c


@pytest.fixture(scope="session")
def auth_client() -> httpx.Client:
    with httpx.Client(base_url=AUTH_SERVICE_URL, timeout=10.0) as c:
        _wait_until_healthy(c)
        yield c


@pytest.fixture()
def access_token(auth_client: httpx.Client) -> str:
    email = f"bonus-{uuid.uuid4().hex}@example.com"
    password = "correct-horse"
    resp = auth_client.post("/register", json={"email": email, "password": password})
    assert resp.status_code == 201, resp.text
    resp = auth_client.post("/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]
