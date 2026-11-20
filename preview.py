#!/usr/bin/env python3
"""Serve this folder and open preview.html in the default browser.

    python preview.py          pick a free port, serve here, open the page
    python preview.py 8080     use a fixed port

Double clicking this file works too (Windows opens it with Python), which is
the quickest way to get the preview with its automatic skin loading - a
browser will not read neighbouring files from a file:// page.
"""

import functools
import http.server
import socket
import socketserver
import sys
import threading
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else free_port()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    with socketserver.TCPServer(("127.0.0.1", port), handler) as httpd:
        url = f"http://127.0.0.1:{port}/preview.html"
        print(f"serving {ROOT}")
        print(f"open     {url}")
        print("ctrl+c to stop")
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nstopped")


if __name__ == "__main__":
    main()
