import socket
from .http_parse import parse_request, get_content_length
from .routing import route_request
from .responses import serialize, text_response
from .config import Config


def _recv_until(sock, marker: bytes, max_bytes: int) -> bytes:
    data = bytearray()
    while marker not in data:
        chunk = sock.recv(4096)
        if not chunk:
            break
        data.extend(chunk)
        if len(data) > max_bytes:
            raise ValueError("Header too large")
    return bytes(data)


def handle_connection(cfg: Config, conn: socket.socket):
    try:
        raw = _recv_until(conn, b"\r\n\r\n", cfg.max_header_bytes)
        head, rest = raw.split(b"\r\n\r\n", 1)

        req_tmp = parse_request(head + b"\r\n\r\n", b"")
        length = get_content_length(req_tmp.headers)

        if length > cfg.max_body_bytes:
            resp = text_response(413, "413 Payload Too Large")
            conn.sendall(serialize(resp))
            return

        body = rest
        while len(body) < length:
            chunk = conn.recv(4096)
            if not chunk:
                raise ValueError("Client disconnected")
            body += chunk

        req = parse_request(head + b"\r\n\r\n", body)
        resp = route_request(cfg, req)
        conn.sendall(serialize(resp))
    except Exception:
        try:
            conn.sendall(serialize(text_response(400, "400 Bad Request")))
        except Exception:
            pass
    finally:
        conn.close()


def serve_forever(cfg: Config):
    cfg.doc_root.mkdir(exist_ok=True)

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((cfg.host, cfg.port))
    s.listen(5)

    print(f"Serving on http://{cfg.host}:{cfg.port}/")

    while True:
        conn, _ = s.accept()
        handle_connection(cfg, conn)
