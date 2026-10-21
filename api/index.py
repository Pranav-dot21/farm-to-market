"""Single same-origin WSGI entrypoint for Vercel."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from server import app

class ApiPrefix:
    def __init__(self, application):
        self.application = application
    def __call__(self, environ, start_response):
        path = environ.get('PATH_INFO', '/')
        if path.startswith('/api/') and not path.startswith('/api/ai/'):
            environ['PATH_INFO'] = path[4:]
        return self.application(environ, start_response)

app.wsgi_app = ApiPrefix(app.wsgi_app)
