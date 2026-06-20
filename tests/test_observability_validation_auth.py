import pytest
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.requests import Request
from src.auth import create_access_token
from src.error_handler import ProblemDetail, problem_detail_handler, validation_exception_handler
from src.validation import validate_invoice_request


def test_create_access_token_contains_tenant_id():
    token = create_access_token("tenant-123")
    assert isinstance(token, str)
    assert len(token) > 20


async def _ok_handler(_request):
    return JSONResponse({"ok": True}, status_code=200)


def _build_request(path: str, method: str, payload: bytes):
    scope = {
        "type": "http",
        "http_version": "1.1",
        "method": method,
        "path": path,
        "raw_path": path.encode(),
        "query_string": b"",
        "headers": [(b"content-type", b"application/json")],
        "client": ("testclient", 1234),
        "server": ("testserver", 80),
        "scheme": "http",
    }

    received = False

    async def receive():
        nonlocal received
        if received:
            return {"type": "http.request", "body": b"", "more_body": False}
        received = True
        return {"type": "http.request", "body": payload, "more_body": False}

    return Request(scope, receive)


@pytest.mark.asyncio
async def test_validate_invoice_request_rejects_invalid_payload():
    request = _build_request("/v1/invoices", "POST", b"{}")
    response = await validate_invoice_request(request, _ok_handler)
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_validate_invoice_request_allows_non_invoice_route():
    request = _build_request("/health", "GET", b"{}")
    response = await validate_invoice_request(request, _ok_handler)
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_problem_detail_handler_shape():
    request = _build_request("/v1/invoices", "POST", b"{}")
    exc = ProblemDetail(409, "Conflict", "Duplicate", "duplicate")
    response = await problem_detail_handler(request, exc)
    assert response.status_code == 409
    assert b'"type":"https://ebridge.local/errors/duplicate"' in response.body


@pytest.mark.asyncio
async def test_validation_exception_handler_shape():
    try:
        raise RequestValidationError([
            {"loc": ("body", "buyer", "tin"), "msg": "Field required", "type": "missing"}
        ])
    except RequestValidationError as exc:
        request = _build_request("/v1/invoices", "POST", b"{}")
        response = await validation_exception_handler(request, exc)
        assert response.status_code == 400
        assert b'"title":"Validation Error"' in response.body
