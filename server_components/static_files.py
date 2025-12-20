from pathlib import Path
from .responses import make_response, text_response


_MIME = {
    ".html": "text/html; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
}


def serve_static(method: str, path: Path, url_path: str | None = None):
    if not path.exists():
        return text_response(404, "404 Not Found")

    if path.is_dir():
        if url_path is not None and not url_path.endswith("/"):
            return make_response(301, b"", {"Location": url_path + "/"})
        path = path / "index.html"
        if not path.exists():
            return text_response(403, "403 Forbidden")

    if method not in ("GET", "HEAD"):
        return text_response(405, "405 Method Not Allowed")

    data = path.read_bytes()
    headers = {"Content-Type": _MIME.get(path.suffix, "application/octet-stream")}

    if method == "HEAD":
        return make_response(200, b"", {**headers, "Content-Length": str(len(data))})

    return make_response(200, data, headers)
