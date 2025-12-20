# CN HTTP Webserver

## Student Information

**Name:** Buddhsen Tripathi

**Course:** Computer Networking

**GitHub:** <https://github.com/Buddhsen-tripathi/cn-webserver>

## Project Objective

Build a minimal webserver that:

- Serves static files from an expected directory (document root).
- Maintains security such that the webserver cannot escape out of the expected directory.
- Allows execution of executable programs for HTTP `POST` where:
  - HTTP POST body is provided to the program via `STDIN`.
  - Program `STDOUT` is piped back to the web client.

## Implementation

### Static file serving

- Static content is served from the document root (`www/`).
- `GET` and `HEAD` are supported for static files.

### Directory sandboxing (prevent escape)

- Requested URL paths are decoded and validated.
- The server resolves the requested path into a filesystem path under `doc_root` and enforces containment.
- Traversal attempts (including encoded dot segments) are rejected with `403 Forbidden`.

### Executable POST support (CGI-like)

- URLs under `/cgi-bin/` are treated as executables.
- Only `POST` is allowed for these endpoints.
- The POST body is written to the child process `STDIN`.
- The child process `STDOUT` becomes the HTTP response body.
- A timeout is enforced to prevent runaway processes.

## Files and Their Purpose

### Top-level

- **`server.py`**
  - Program entrypoint. Creates `Config` and starts the server.

  ```python
  from server_components.config import Config
  from server_components.net import serve_forever

  def main() -> None:
      cfg = Config()
      serve_forever(cfg)

  if __name__ == "__main__":
      main()
  ```

- **`www/`**
  - Document root containing static pages and `cgi-bin` executables.
  ```html
  index.html
  <!DOCTYPE html>
  <html>

  <head>
    <title>CN Webserver</title>
  </head>

  <body>
    <h1>CN Webserver</h1>

    <h2>Static</h2>
    <a href="/hello.html">hello.html</a>

    <h2>POST / CGI</h2>
    <form action="/cgi-bin/echo.py" method="POST">
        <input name="message" placeholder="Type something" />
        <button type="submit">Send</button>
    </form>

    <h2>Security test</h2>
    <a href="/%2e%2e%2fetc%2fpasswd">Traversal attempt (should be 403)</a>
  </body>

  </html>

  hello.html
  <!DOCTYPE html>
  <html>

  <body>
    <h1>Hello</h1>
    <p>Static file served from document root.</p>
  </body>

  </html>
  ```
  ### cgi-bin/echo.py
  ```python
  #!/usr/bin/env python3
  import sys

  data = sys.stdin.read()

  print("Content-Type: text/plain; charset=utf-8")
  print()
  print("Echo:")
  print(data)
  ```

### `server_components/` (check repository for source code)

- **`config.py`**
  - Central configuration for host/port, doc root, size limits, and CGI policy.

- **`net.py`**
  - Socket accept loop and per-connection request reading.
  - Reads headers up to a limit, then reads the request body based on `Content-Length`.

- **`http_parse.py`**
  - Parses HTTP request line and headers.
  - Extracts `method`, `path`, `query`, `version`, `headers`, and `body`.

- **`routing.py`**
  - Routes requests to either static serving or CGI POST execution.
  - Applies path security checks before resolving filesystem paths.

- **`security.py`**
  - URL path validation and safe resolution into the document root.
  - Prevents directory traversal and doc-root escape.

- **`static_files.py`**
  - Serves files from disk and sets basic `Content-Type` based on extension.
  - Supports redirecting directory URLs without a trailing `/`.

- **`cgi_post.py`**
  - Executes POST targets under `/cgi-bin/`.
  - Writes request body to child `STDIN` and streams/drains `STDOUT`.
  - Sets basic CGI-like environment variables (`REQUEST_METHOD`, `QUERY_STRING`, `CONTENT_LENGTH`, `CONTENT_TYPE`, plus `HTTP_*`).
  - Enforces timeout and caps buffered output.

- **`responses.py`**
  - Response object creation and serialization to HTTP/1.1 bytes.
  - Provides status text mapping and helpers for text responses.

## Tests Run and Results

### Test 1 — Directory traversal attempt (should be blocked)

**Command**

```bash
curl -i http://127.0.0.1:8080/%2e%2e%2fetc%2fpasswd
```

**Result**

- `HTTP/1.1 403 Forbidden`

### Test 2 — CGI timeout script (not present => 404)

**Command**

```bash
time curl -i -X POST --data '' http://127.0.0.1:8080/cgi-bin/hang.py
```

**Result**

- `HTTP/1.1 404 Not Found` (expected because `www/cgi-bin/hang.py` was not present in the document root at the time of test)

### Test 3 — CGI echo script (manual verification)

- `www/cgi-bin/echo.py` is an example executable that reads from `STDIN` and prints to `STDOUT`.
- When made executable (`chmod +x www/cgi-bin/echo.py`), it can be invoked via:

```bash
curl -i -X POST --data 'message=hi' http://127.0.0.1:8080/cgi-bin/echo.py
```

Expected result: `HTTP/1.1 200 OK` and body includes the echoed request data.

### Terminal output
![alt text](image.png)