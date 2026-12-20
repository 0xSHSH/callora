"""Serve a single offline page on a predictable local origin for browser storage."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import webbrowser


def serve(port=8731, open_browser=True):
    page = Path(__file__).with_name('studio.html').read_bytes()

    class Studio(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != '/' or self.headers.get('Host') != f'127.0.0.1:{port}':
                return self.send_error(404)
            self.send_response(200)
            self.send_header('X-Frame-Options', 'DENY')
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Length', str(len(page)))
            self.end_headers()
            self.wfile.write(page)

    with ThreadingHTTPServer(('127.0.0.1', port), Studio) as server:
        url = f'http://127.0.0.1:{port}/'
        print(f'Callora Studio at {url}  ·  Ctrl+C to stop', flush=True)
        if open_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0
