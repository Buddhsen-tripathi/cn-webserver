from dataclasses import dataclass
from typing import Dict
import time
import email.utils


@dataclass
class HttpResponse:
    status: int
    reason: str
    headers: Dict[str, str]
    body: bytes


_STATUS = {
    301: "Moved Permanently",
    200: "OK",
    400: "Bad Request",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    413: "Payload Too Large",
    500: "Internal Server Error",
    504: "Gateway Timeout",
}


def _date() -> str:
    return email.utils.formatdate(time.time(), usegmt=True)


def make_response(status: int, body: bytes = b"", headers: Dict[str, str] | None = None) -> HttpResponse:
    h = headers or {}
    h.setdefault("Date", _date())
    h.setdefault("Content-Length", str(len(body)))
    h.setdefault("Connection", "close")
    return HttpResponse(status, _STATUS[status], h, body)


def text_response(status: int, text: str) -> HttpResponse:
    return make_response(
        status,
        text.encode("utf-8"),
        {"Content-Type": "text/plain; charset=utf-8"},
    )


def serialize(resp: HttpResponse) -> bytes:
    lines = [f"HTTP/1.1 {resp.status} {resp.reason}"]
    for k, v in resp.headers.items():
        lines.append(f"{k}: {v}")
    lines.append("")
    lines.append("")
    return "\r\n".join(lines).encode() + resp.body
