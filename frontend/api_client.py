"""Small HTTP client for the FastAPI backend."""

import os
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parent / ".env")
API_BASE_URL = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000").rstrip("/")
REQUEST_TIMEOUT = (5, 60)


class APIError(Exception):
    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


def _request(
    method: str,
    path: str,
    *,
    token: str | None = None,
    **kwargs: Any,
) -> Any:
    headers = dict(kwargs.pop("headers", {}))
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        response = requests.request(
            method,
            f"{API_BASE_URL}{path}",
            headers=headers,
            timeout=REQUEST_TIMEOUT,
            **kwargs,
        )
    except requests.RequestException as exc:
        raise APIError(
            f"Could not reach the API at {API_BASE_URL}. Check that the backend is running."
        ) from exc

    if not response.ok:
        try:
            body = response.json()
            detail = body.get("detail", response.text)
        except ValueError:
            detail = response.text or response.reason
        raise APIError(str(detail), status_code=response.status_code)

    if response.status_code == 204 or not response.content:
        return None
    return response.json()


def login(email: str, password: str) -> dict:
    # The backend uses OAuth2PasswordRequestForm: email goes in `username`.
    return _request(
        "POST",
        "/login",
        data={"username": email, "password": password},
    )


def register(first_name: str, last_name: str, email: str, password: str) -> dict:
    return _request(
        "POST",
        "/register",
        json={
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "password": password,
        },
    )


def get_current_user(token: str) -> dict:
    return _request("GET", "/me", token=token)


def list_documents(token: str) -> list[dict]:
    return _request("GET", "/documents", token=token)


def upload_document(token: str, uploaded_file) -> dict:
    uploaded_file.seek(0)
    return _request(
        "POST",
        "/upload",
        token=token,
        files={
            "file": (
                uploaded_file.name,
                uploaded_file,
                uploaded_file.type or "application/octet-stream",
            )
        },
    )


def delete_document(token: str, file_id: int) -> dict:
    return _request("DELETE", f"/delete-doc/{file_id}", token=token)


def generate_assessment(
    token: str,
    file_ids: list[int],
    question_type: str,
    num_questions: int,
) -> dict:
    return _request(
        "POST",
        "/tests/generate",
        token=token,
        json={
            "file_ids": file_ids,
            "question_type": question_type,
            "num_questions": num_questions,
        },
    )


def list_assessments(token: str, limit: int = 100, offset: int = 0) -> dict:
    return _request(
        "GET",
        "/tests/assessments",
        token=token,
        params={"limit": limit, "offset": offset},
    )


def get_assessment(token: str, assessment_id: int) -> dict:
    return _request(
        "GET",
        f"/tests/assessments/{assessment_id}",
        token=token,
    )
