"""Disposable application-layer experiments. No external target or raw sockets."""
import csv
import json
import secrets
import socket
import struct
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOST = '127.0.0.1'
OUT = ROOT / 'evidence'


def record(log, protocol, port, direction, data):
    log.append(dict(time_ns=time.time_ns(), protocol=protocol, port=port,
                    direction=direction, size=len(data), payload=data.hex()))


def transfer(sender, receiver, message, log, protocol, port, direction):
    sender.sendall(message)
    data = receiver.recv(len(message), socket.MSG_WAITALL)
    if data != message:
        raise IOError('Incomplete transfer')
    record(log, protocol, port, direction, data)


def decision(path, restricted):
    if path == '/health' or (not restricted and path == '/metrics'):
        return 200
    return 403


def stream(log, checks, protocol):
    with socket.socket() as listener:
        listener.settimeout(3)
        listener.bind((HOST, 0))
        listener.listen(1)
        port = listener.getsockname()[1]
        cases = [(False, '/metrics'), (True, '/metrics'), (True, '/health')] if protocol == 'http' else [(True, '')]
        for restricted, path in cases:
            with socket.create_connection((HOST, port), timeout=3) as client:
                server, peer = listener.accept()
                with server:
                    server.settimeout(3)
                    if peer != client.getsockname():
                        raise RuntimeError('Unexpected peer')
                    def send(msg, reply=False):
                        src, dst = (server, client) if reply else (client, server)
                        transfer(src, dst, msg.encode(), log, protocol, port,
                                 'server' if reply else 'client')
                    if protocol == 'ftp':
                        send('220 Local test ready\r\n', True)
                        send('NOOP\r\n')
                        send('200 OK\r\n', True)
                        send('QUIT\r\n')
                        send('221 Goodbye\r\n', True)
                        print('FTP  | NOOP and QUIT completed without authentication')
                    else:
                        send(f'GET {path} HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n')
                        status = decision(path, restricted)
                        text = '200 OK' if status == 200 else '403 Forbidden'
                        send(f'HTTP/1.1 {text}\r\nContent-Length: 0\r\nConnection: close\r\n\r\n', True)
                        phase = 'restricted' if restricted else 'baseline'
                        checks.append(dict(phase=phase, route=path, status=status))
                        print(f'HTTP | {phase:10} | {path:10} | {text}')


def dns(log):
    # A single fixed question and local A record. No upstream resolver.
    with socket.socket(type=socket.SOCK_DGRAM) as server, socket.socket(type=socket.SOCK_DGRAM) as client:
        for s in (server, client):
            s.settimeout(3)
            s.bind((HOST, 0))
        port = server.getsockname()[1]
        tag = secrets.token_bytes(2)
        question = b'\x03lab\x04test\x00' + struct.pack('!HH', 1, 1)
        query = tag + struct.pack('!5H', 0x0100, 1, 0, 0, 0) + question
        client.sendto(query, server.getsockname())
        data, peer = server.recvfrom(512)
        if peer != client.getsockname() or data != query:
            raise ValueError('Unexpected question')
        record(log, 'dns', port, 'client', data)
        answer = tag + struct.pack('!5H', 0x8500, 1, 1, 0, 0) + question
        answer += struct.pack('!HHHIH', 0xc00c, 1, 1, 60, 4) + socket.inet_aton(HOST)
        server.sendto(answer, peer)
        data, peer = client.recvfrom(512)
        if peer != server.getsockname() or data != answer:
            raise ValueError('DNS mismatch')
        record(log, 'dns', port, 'server', data)
        print('DNS  | lab.test A', socket.inet_ntoa(data[-4:]), '| transaction ID matched')


def export(log, path):
    # LINKTYPE_WIRESHARK_UPPER_PDU (252). Preserve application bytes only.
    with path.open('wb') as f:
        f.write(struct.pack('<IHHIIII', 0xa1b2c3d4, 2, 4, 0, 0, 65535, 252))
        for e in log:
            name = e['protocol'].encode().ljust(4, b'\0')
            frame = struct.pack('!HH', 12, len(name)) + name + bytes(4) + bytes.fromhex(e['payload'])
            sec, ns = divmod(e['time_ns'], 10**9)
            f.write(struct.pack('<IIII', sec, ns//1000, len(frame), len(frame)) + frame)


def run(folder):
    folder.mkdir(exist_ok=True)
    log, checks = [], []
    stream(log, checks, 'http')
    stream(log, checks, 'ftp')
    dns(log)
    if [c['status'] for c in checks] != [200, 403, 200]:
        raise RuntimeError('Policy regression')
    (folder/'events.json').write_text(json.dumps(log, indent=2))
    with (folder/'policy.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=checks[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(checks)
    export(log, folder/'messages.pcap')
    print('PASS |',len(log),'application messages | all sockets closed')


if __name__ == '__main__':
    run(OUT)
