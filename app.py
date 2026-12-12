"""Local HTTP adapter for the student task manager (Python standard library)."""
import argparse
import json
import re
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from repository import TaskRepository
from service import TaskService, ValidationError

STATIC = Path(__file__).resolve().parent / 'static'
ASSETS = {'/': ('index.html', 'text/html'), '/app.js': ('app.js', 'text/javascript'),
          '/style.css': ('style.css', 'text/css')}

def make_server(host='127.0.0.1', port=8000, db_path='tasks.db'):
    service = TaskService(TaskRepository(db_path))

    class Handler(BaseHTTPRequestHandler):
        def send_bytes(self, status, body, content_type):
            self.send_response(status)
            self.send_header('Content-Type', content_type + '; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            self.wfile.write(body)

        def send_json(self, status, data):
            self.send_bytes(status, json.dumps(data).encode(), 'application/json')

        def read_json(self):
            try:
                length = int(self.headers.get('Content-Length', '0'))
                if not 0 < length <= 16384:
                    raise ValueError()
                if self.headers.get_content_type() != 'application/json':
                    raise ValueError()
                return json.loads(self.rfile.read(length))
            except (ValueError, UnicodeError):
                raise ValidationError('Provide valid JSON (maximum 16 KB).') from None

        def route(self, method):
            try:
                if method == 'GET' and self.path in ASSETS:
                    filename, kind = ASSETS[self.path]
                    self.send_bytes(200, (STATIC / filename).read_bytes(), kind)
                    return
                if self.path == '/api/tasks':
                    if method == 'GET':
                        self.send_json(200, service.list()); return
                    if method == 'POST':
                        self.send_json(201, service.create(self.read_json())); return
                    self.send_json(405, {'error': 'Method not allowed.'}); return
                match = re.fullmatch(r'/api/tasks/([1-9][0-9]{0,17})', self.path)
                if match:
                    task_id = int(match.group(1))
                    if method == 'PATCH':
                        task = service.set_completed(task_id, self.read_json())
                        self.send_json(200, task) if task else self.send_json(404, {'error': 'Task not found.'})
                        return
                    if method == 'DELETE':
                        if service.delete(task_id):
                            self.send_json(200, {'deleted': True})
                        else:
                            self.send_json(404, {'error': 'Task not found.'})
                        return
                    self.send_json(405, {'error': 'Method not allowed.'}); return
                self.send_json(404, {'error': 'Not found.'})
            except ValidationError as exc:
                self.send_json(400, {'error': str(exc)})
            except sqlite3.Error:
                self.send_json(503, {'error': 'Database unavailable. Please retry.'})

        def do_GET(self): self.route('GET')
        def do_POST(self): self.route('POST')
        def do_PATCH(self): self.route('PATCH')
        def do_DELETE(self): self.route('DELETE')

    return ThreadingHTTPServer((host, port), Handler)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--db', default='tasks.db')
    args = parser.parse_args()
    with make_server(port=args.port, db_path=args.db) as server:
        print(f'Open http://127.0.0.1:{server.server_port}', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
