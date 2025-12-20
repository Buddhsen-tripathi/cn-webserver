#!/usr/bin/env python3
from server_components.config import Config
from server_components.net import serve_forever

def main() -> None:
    cfg = Config()
    serve_forever(cfg)

if __name__ == "__main__":
    main()