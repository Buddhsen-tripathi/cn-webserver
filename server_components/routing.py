from .security import safe_url_path, resolve_in_doc_root
from .static_files import serve_static
from .cgi_post import execute_post
from .responses import text_response
from .config import Config
from .http_parse import HttpRequest


def route_request(cfg: Config, req: HttpRequest):
    try:
        url_path = safe_url_path(req.path)
        fs_path = resolve_in_doc_root(cfg.doc_root, url_path)
    except Exception:
        return text_response(403, "403 Forbidden")

    if url_path.startswith(cfg.cgi_prefix):
        if req.method != "POST":
            return text_response(405, "405 Method Not Allowed")
        return execute_post(
            fs_path,
            req.body,
            cfg.cgi_timeout_s,
            cfg.cgi_max_stdout_bytes,
            req,
            url_path,
        )

    return serve_static(req.method, fs_path, url_path)
