# CN Webserver Project

This project implements the Kurose & Ross HTTP webserver lab and extends it with a security layer that
restricts filesystem access and supports controlled execution of server-side programs.

Report (PDF): [report.pdf](report.pdf)

## Features
- Serves static files over HTTP (`GET`, `HEAD`)
- Prevents directory traversal outside the server root
- Executes server-side programs on `POST` requests
- For executed programs, forwards the HTTP `POST` body to the program’s standard input
- Returns the program’s standard output as the HTTP response body

## Quickstart

### Run the server

```bash
python3 server.py
```

Then open:

- http://127.0.0.1:8080/

### Basic checks (curl)

Static file:

```bash
curl -i http://127.0.0.1:8080/hello.html
```

Traversal blocked:

```bash
curl -i http://127.0.0.1:8080/%2e%2e%2fetc%2fpasswd
```

CGI POST (make sure it is executable first):

```bash
chmod +x www/cgi-bin/echo.py
curl -i -X POST --data 'message=hi' http://127.0.0.1:8080/cgi-bin/echo.py
```
