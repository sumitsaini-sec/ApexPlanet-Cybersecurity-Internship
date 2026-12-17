"""Local-only, ephemeral teaching application. Uses no real accounts."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from http.cookies import SimpleCookie
from urllib.parse import urlsplit, parse_qs
from html import escape
from secrets import compare_digest, token_urlsafe
from contextlib import contextmanager
from threading import Thread
import sqlite3

HEADERS = {
    'Content-Security-Policy': "default-src 'none'; style-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'",
    'X-Frame-Options': 'DENY',
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'no-referrer',
    'Permissions-Policy': 'camera=(), microphone=(), geolocation=()',
    'Cache-Control': 'no-store',
    'Cross-Origin-Resource-Policy': 'same-origin',
}
GUIDES = {'privacy': 'Keep personal data out of lab notes.',
          'retention': 'Notes are deleted when this lab stops.'}
CSS = """body{background:#0b1929;color:#eef7ff;font:17px system-ui;margin:6vh auto;max-width:760px;padding:18px}
main{background:#152b40;padding:26px;border-radius:18px}h1{font-size:42px;letter-spacing:-1.5px}
a,small{color:#79e4cd}form{display:flex;gap:12px;margin:20px 0;flex-wrap:wrap}
input,button{font:inherit;border:0;border-radius:8px;padding:12px}input{flex:1;min-width:160px}
button{background:#79e4cd;color:#092036;font-weight:700;cursor:pointer}li{padding:10px;overflow-wrap:anywhere}
p{overflow-wrap:anywhere}"""

def lookup(db, owner, title):
    return db.execute('SELECT title FROM notes WHERE owner=? AND title=?',
                      (owner, title)).fetchall()

def valid(value):
    return 0 < len(value) <= 80 and value.isprintable() and bool(value.strip())

def allowed(token, expected):
    return bool(token) and token.isascii() and compare_digest(token, expected)

def render_rows(rows):
    return ''.join('<li>'+escape(row[0])+'</li>' for row in rows)

def page(body):
    return ('<!doctype html><html lang="en"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Lab notebook</title><link rel="stylesheet" href="/style.css">'
            '<body><small>APEXPLANET &nbsp; / &nbsp; TASK 03 &nbsp; / &nbsp; LOCAL SESSION</small>'
            '<h1>Security notebook</h1><main>'+body+'</main>'
            '<p><a href="/">Notebook</a> &nbsp; <a href="/guide?id=privacy">Privacy</a>'
            ' &nbsp; <a href="/guide?id=retention">Retention</a></p></body></html>')

class Notebook(BaseHTTPRequestHandler):
    server_version = 'Notebook'
    sys_version = ''

    def log_message(self, *args):
        pass  # Never persist URLs, tokens or cookie values.

    def send_body(self, status, body, mime='text/html; charset=utf-8', cookie=None):
        data = body.encode()
        self.send_response(status)
        for key,value in HEADERS.items():
            self.send_header(key,value)
        if cookie:
            self.send_header('Set-Cookie', 'sid='+cookie+'; Path=/; HttpOnly; SameSite=Strict')
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def handle_request(self, post):
        if self.headers.get('Host') != self.server.host:
            return self.send_body(400,'Invalid host')
        url = urlsplit(self.path)
        cookie = SimpleCookie()
        cookie.load(self.headers.get('Cookie',''))
        sid = cookie['sid'].value if 'sid' in cookie else ''
        sessions = self.server.sessions
        db = self.server.db
        if post:
            if url.path != '/notes':
                return self.send_body(404,'Unknown route')
            origin = self.headers.get('Origin')
            if origin and origin != 'http://'+self.server.host:
                return self.send_body(403,'Origin rejected')
            if self.headers.get_content_type() != 'application/x-www-form-urlencoded':
                return self.send_body(415,'Expected a form')
            length = int(self.headers.get('Content-Length','0'))
            if not 0 < length <= 2048:
                return self.send_body(413,'Invalid body size')
            fields = parse_qs(self.rfile.read(length).decode(),keep_blank_values=True,max_num_fields=4)
            if set(fields) != {'csrf','title'} or any(len(v)!=1 for v in fields.values()):
                return self.send_body(400,'Invalid form fields')
            if sid not in sessions or not allowed(fields['csrf'][0],sessions[sid]):
                return self.send_body(403,'Token rejected')
            title = fields['title'][0]
            if not valid(title):
                return self.send_body(422,'Invalid title')
            with db:
                db.execute('INSERT INTO notes VALUES (?,?)',(sid,title))
            sessions[sid] = token_urlsafe(32)
            return self.send_body(201,page('<p>Saved. Return to the notebook to view your note.</p>'))
        if url.path == '/style.css':
            return self.send_body(200,CSS,'text/css')
        if url.path == '/guide':
            ids = parse_qs(url.query,keep_blank_values=True).get('id',[])
            if len(ids)!=1 or ids[0] not in GUIDES:
                return self.send_body(404,'Unknown guide')
            return self.send_body(200,page(escape(GUIDES[ids[0]])))
        if url.path == '/notes':
            return self.send_body(405,'POST required')
        if url.path != '/':
            return self.send_body(404,'Unknown route')
        new = sid not in sessions
        if new:
            sid = token_urlsafe(24)
            sessions[sid] = token_urlsafe(32)
        values = parse_qs(url.query,keep_blank_values=True,max_num_fields=3).get('q')
        if values is not None:
            if len(values)!=1 or not valid(values[0]):
                return self.send_body(422,'Invalid search')
            rows = lookup(db,sid,values[0])
            heading = 'Exact match for '+escape(values[0])
        else:
            rows = db.execute('SELECT title FROM notes WHERE owner=?',(sid,)).fetchall()
            heading = 'Your session notes'
        body = ('<form method="post" action="/notes"><input type="hidden" name="csrf" value="'+sessions[sid]+'">'
                '<input name="title" aria-label="Note title" placeholder="New note title" maxlength="80" required>'
                '<button>Save note</button></form><form action="/"><input name="q" aria-label="Search" '
                'placeholder="Find an exact title" required maxlength="80"><button>Search</button></form>'
                '<p>'+heading+'</p><ul>'+render_rows(rows)+'</ul><small>'+str(len(rows))+' results</small>')
        self.send_body(200,page(body),cookie=sid if new else None)

    def dispatch(self, post):
        try:
            self.handle_request(post)
        except (ValueError, UnicodeError):
            self.send_body(400,'Invalid request')

    def do_GET(self):
        self.dispatch(False)

    def do_POST(self):
        self.dispatch(True)

@contextmanager
def serve():
    with HTTPServer(('127.0.0.1',0),Notebook) as server:
        server.host = '127.0.0.1:'+str(server.server_port)
        server.sessions = {}
        server.db = sqlite3.connect(':memory:',check_same_thread=False)
        server.db.execute('CREATE TABLE notes (owner TEXT, title TEXT)')
        thread=Thread(target=server.serve_forever,args=(0.05,),daemon=True)
        thread.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            thread.join()
            server.db.close()

if __name__ == '__main__':
    with serve() as port:
        print(f'Local notebook at http://127.0.0.1:{port}/')
        input('Press Enter to end this session and erase the test notes. ')
