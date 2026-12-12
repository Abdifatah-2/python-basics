"""Loopback-only static server for webcam permission and local model files."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import webbrowser

ROOT = Path(__file__).resolve().parent


class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=str(ROOT),**kwargs)

    def list_directory(self,path):
        self.send_error(403)

    def end_headers(self):
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; script-src 'self' 'unsafe-eval'; "
                         "media-src 'self' blob:; frame-ancestors 'none'")
        self.send_header("Permissions-Policy","camera=(self), microphone=()")
        super().end_headers()


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1",0),Handler) as server:
        url=f"http://127.0.0.1:{server.server_port}/"
        print(url,flush=True)
        webbrowser.open(url)
        server.serve_forever()
