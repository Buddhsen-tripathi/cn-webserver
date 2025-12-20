from dataclasses import dataclass
from typing import Dict, Tuple


@dataclass
class HttpRequest:
    method: str
    target: str
    path: str
    query: str
    version: str
    headers: Dict[str, str]
    body: bytes


def _split_path_query(target: str) -> Tuple[str, str]:
    if "?" in target:
        return target.split("?", 1)
    return target, ""


def parse_request(header_bytes: bytes, body: bytes) -> HttpRequest:
    text = header_bytes.decode("iso-8859-1", errors="replace")
    lines = text.split("\r\n")
    if not lines:
        raise ValueError("Empty request")

    parts = lines[0].split()
    if len(parts) != 3:
        raise ValueError("Malformed request line")

    method, target, version = parts
    headers: Dict[str, str] = {}

    for line in lines[1:]:
        if ":" in line:
            k, v = line.split(":", 1)
            headers[k.strip().lower()] = v.strip()

    path, query = _split_path_query(target)
    if not path.startswith("/"):
        path = "/" + path

    return HttpRequest(
        method=method.upper(),
        target=target,
        path=path,
        query=query,
        version=version,
        headers=headers,
        body=body,
    )


def get_content_length(headers: Dict[str, str]) -> int:
    try:
        return int(headers.get("content-length", "0"))
    except ValueError:
        return 0
