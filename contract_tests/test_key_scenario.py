import uuid

import httpx


def test_students_api_rejects_requests_without_token(students_client: httpx.Client) -> None:
    payload = {"full_name": "No Token", "email": f"{uuid.uuid4().hex}@example.com"}
    resp = students_client.post("/students", json=payload)
    assert resp.status_code == 401


def test_list_students_rejected_without_token(students_client: httpx.Client) -> None:
    resp = students_client.get("/students")
    assert resp.status_code == 401


def test_add_student_and_list_with_valid_token(
    students_client: httpx.Client, access_token: str
) -> None:
    headers = {"Authorization": f"Bearer {access_token}"}
    payload = {"full_name": "Ivan Ivanov", "email": f"{uuid.uuid4().hex}@example.com"}

    create_resp = students_client.post("/students", json=payload, headers=headers)
    assert create_resp.status_code == 201, create_resp.text
    student = create_resp.json()

    list_resp = students_client.get("/students", headers=headers)
    assert list_resp.status_code == 200, list_resp.text
    ids = [s["id"] for s in list_resp.json()]
    assert student["id"] in ids


def test_invalid_token_rejected(students_client: httpx.Client) -> None:
    resp = students_client.get("/students", headers={"Authorization": "Bearer not-a-real-token"})
    assert resp.status_code == 401
