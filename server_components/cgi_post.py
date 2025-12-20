import subprocess
import os
import selectors
import time
from pathlib import Path
from .http_parse import HttpRequest
from .responses import make_response, text_response


def execute_post(
    exe_path: Path,
    body: bytes,
    timeout: float,
    max_out: int,
    req: HttpRequest,
    url_path: str,
):
    if not exe_path.exists() or not exe_path.is_file():
        return text_response(404, "404 Not Found")

    if not exe_path.stat().st_mode & 0o111:
        return text_response(403, "403 Forbidden")

    try:
        env = os.environ.copy()
        env.update(
            {
                "REQUEST_METHOD": req.method,
                "QUERY_STRING": req.query,
                "CONTENT_LENGTH": str(len(body)),
                "CONTENT_TYPE": req.headers.get("content-type", ""),
                "SERVER_PROTOCOL": req.version,
                "SCRIPT_NAME": url_path,
            }
        )

        for k, v in req.headers.items():
            name = "HTTP_" + k.upper().replace("-", "_")
            if name in ("HTTP_CONTENT_TYPE", "HTTP_CONTENT_LENGTH"):
                continue
            env[name] = v

        proc = subprocess.Popen(
            [str(exe_path)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            cwd=exe_path.parent,
            env=env,
        )

        out = bytearray()
        proc.stdin.write(body)
        proc.stdin.close()

        sel = selectors.DefaultSelector()
        sel.register(proc.stdout, selectors.EVENT_READ)
        deadline = time.monotonic() + timeout

        while True:
            remaining_time = deadline - time.monotonic()
            if remaining_time <= 0:
                proc.kill()
                return text_response(504, "504 Gateway Timeout")

            events = sel.select(timeout=remaining_time)
            if not events:
                if proc.poll() is not None:
                    break
                continue

            chunk = os.read(proc.stdout.fileno(), 8192)
            if not chunk:
                break

            remaining = max_out - len(out)
            if remaining > 0:
                out.extend(chunk[:remaining])

        if proc.poll() is None:
            remaining_time = deadline - time.monotonic()
            if remaining_time <= 0:
                proc.kill()
                return text_response(504, "504 Gateway Timeout")
            try:
                proc.wait(timeout=remaining_time)
            except subprocess.TimeoutExpired:
                proc.kill()
                return text_response(504, "504 Gateway Timeout")
    except Exception:
        return text_response(500, "500 Internal Server Error")

    return make_response(200, bytes(out), {"Content-Type": "text/plain; charset=utf-8"})
