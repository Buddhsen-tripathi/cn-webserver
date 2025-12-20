from pathlib import Path
from urllib.parse import unquote


def safe_url_path(path: str) -> str:
    decoded = unquote(path)
    if "\x00" in decoded:
        raise ValueError("Invalid path")
    if not decoded.startswith("/"):
        decoded = "/" + decoded
    return decoded


def resolve_in_doc_root(doc_root: Path, url_path: str) -> Path:
    root = doc_root.resolve()
    candidate = (root / url_path.lstrip("/")).resolve()

    try:
        candidate.relative_to(root)
    except ValueError:
        raise PermissionError("Directory traversal attempt")

    return candidate
