# CN Webserver Project

This project implements the Kurose & Ross HTTP webserver lab and extends it with a security layer that
restricts filesystem access and supports controlled execution of server-side programs.

### Features
- Serves static files over HTTP (`GET`, `HEAD`)
- Prevents directory traversal outside the server root
- Executes server-side programs on `POST` requests
- For executed programs, forwards the HTTP `POST` body to the program’s standard input
- Returns the program’s standard output as the HTTP response body
