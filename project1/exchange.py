"""One known local service, one client, no remote inputs."""
import http.client
import http.server
import ssl
import sys
import threading

class Health(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        assert self.path == '/health'
        print('Server received', self.requestline)
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain')
        self.end_headers()
        self.wfile.write(b'lab ready')

    def log_message(self, *args):
        pass

secure = '--tls' in sys.argv
host = '127.0.0.1'
with http.server.HTTPServer((host, 0), Health) as server:
    port = server.server_port
    print('Listening only on', server.server_address)
    if secure:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain('cert.pem', 'key.pem')
        server.socket = context.wrap_socket(server.socket, server_side=True)
        trust = ssl.create_default_context(cafile='cert.pem')
        client = http.client.HTTPSConnection(host, port, timeout=4, context=trust)
    else:
        client = http.client.HTTPConnection(host, port, timeout=4)
    server.timeout = 5
    worker = threading.Thread(target=server.handle_request, daemon=True)
    worker.start()
    client.connect()
    print('TCP client endpoint', client.sock.getsockname())
    if secure:
        print('Verified peer', client.sock.getpeercert()['subjectAltName'])
        print('Negotiated', client.sock.version(), client.sock.cipher()[0])
    client.request('GET', '/health')
    response = client.getresponse()
    body = response.read()
    print('Response', response.status, response.reason, '|', body.decode())
    assert response.status == 200 and body == b'lab ready'
    client.close()
    worker.join(5)
    assert not worker.is_alive()
print('Service closed')
