"""Optional loopback-only demo. No credentials, external services or file changes."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from backend import lambda_function as app

root = Path(__file__).resolve().parent / 'frontend'
html = (root / 'index.html').read_text(encoding='utf-8')
fixture = json.JSONDecoder().raw_decode(html.split('const MOCK_RESPONSE =')[1].lstrip())[0]
page = html.replace('USE_MOCK = true', 'USE_MOCK = false').replace(
    html.split("const API_URL = '")[1].split("'")[0], "/api").replace(
    "'Live API'", "'Local Python demo'").replace('AI-generated demo posts','Sample posts · Python ranking')


class Demo(BaseHTTPRequestHandler):
    def send(self, code, data, mime):
        self.send_response(code)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == '/':
            self.send(200,page.encode(),'text/html; charset=utf-8')
        elif self.path in ['/images/'+name for name in app.FILES]:
            self.send(200,(root / self.path[1:]).read_bytes(),'image/jpeg')
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != '/api':
            return self.send_error(404)
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 65536:
                raise ValueError()
            body = self.rfile.read(length).decode()
        except ValueError:
            return self.send(400,b'{"error":"Invalid request"}','application/json')
        result = app.lambda_handler({'body':body},None)
        self.send(result['statusCode'],result['body'].encode(),'application/json')


if __name__ == '__main__':
    app.generate_pool = lambda: fixture['candidate_pool']
    print('Open http://127.0.0.1:8000/ in a browser. Ctrl+C stops the demo.')
    ThreadingHTTPServer(('127.0.0.1',8000),Demo).serve_forever()
