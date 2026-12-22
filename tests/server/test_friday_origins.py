"""Origin and Host guard of the Ved routes (CSRF and DNS-rebinding protection)."""

import importlib

import pytest
from fastapi import HTTPException
from starlette.requests import Request

MODULE = "ultron.server.ultron_brain"


def _request(host: str, origin: str | None = None) -> Request:
    headers = [(b"host", host.encode())]
    if origin is not None:
        headers.append((b"origin", origin.encode()))
    return Request({"type": "http", "method": "GET", "headers": headers})


def _load(monkeypatch, **env):
    for name in ("ULTRON_ALLOWED_ORIGINS", "ULTRON_ALLOWED_HOSTS", "ULTRON_API_PORT"):
        monkeypatch.delenv(name, raising=False)
    for name, value in env.items():
        monkeypatch.setenv(name, value)
    return importlib.reload(importlib.import_module(MODULE))


@pytest.fixture(autouse=True)
def _restore_module():
    yield
    importlib.reload(importlib.import_module(MODULE))


def test_ui_served_by_the_backend_is_allowed(monkeypatch):
    brain = _load(monkeypatch)
    brain._check(_request("localhost:8000", "http://localhost:8000"))


def test_custom_api_port_origin_is_allowed(monkeypatch):
    brain = _load(monkeypatch, ULTRON_API_PORT="9100")
    brain._check(_request("127.0.0.1:9100", "http://127.0.0.1:9100"))


def test_foreign_origin_is_refused(monkeypatch):
    brain = _load(monkeypatch)
    with pytest.raises(HTTPException) as exc:
        brain._check(_request("localhost:8000", "https://evil.example"))
    assert exc.value.status_code == 403


def test_foreign_host_is_refused_by_default(monkeypatch):
    brain = _load(monkeypatch)
    with pytest.raises(HTTPException) as exc:
        brain._check(_request("ved.example.com"))
    assert exc.value.status_code == 403


def test_trusted_proxy_host_can_be_added(monkeypatch):
    brain = _load(
        monkeypatch,
        ULTRON_ALLOWED_HOSTS="Ved.Example.com",
        ULTRON_ALLOWED_ORIGINS="https://ved.example.com",
    )
    brain._check(_request("ved.example.com", "https://ved.example.com"))
    with pytest.raises(HTTPException):
        brain._check(_request("other.example.com"))
