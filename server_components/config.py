from dataclasses import dataclass, field
from pathlib import Path


def _default_doc_root() -> Path:
    return (Path(__file__).resolve().parent.parent / "www").resolve()


@dataclass(frozen=True)
class Config:
    host: str = "127.0.0.1"
    port: int = 8080

    # Document root
    doc_root: Path = field(default_factory=_default_doc_root)

    # CGI policy
    cgi_prefix: str = "/cgi-bin/"
    cgi_timeout_s: float = 3.0
    cgi_max_stdout_bytes: int = 2 * 1024 * 1024

    # Safety limits
    max_header_bytes: int = 64 * 1024
    max_body_bytes: int = 2 * 1024 * 1024

    thread_per_connection: bool = False
