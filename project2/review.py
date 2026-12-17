"""Analyze local application evidence and aggregate optional XML reports."""
import collections
import json
import struct
import sys
from pathlib import Path
from lab import OUT


def validate(events, path):
    with path.open('rb') as f:
        if struct.unpack('<IHHIIII', f.read(24))[-1] != 252:
            raise ValueError('Unexpected link type')
        for e in events:
            sec, us, n, full = struct.unpack('<IIII', f.read(16))
            if n != full or n > 65535 or n != e['size']+12:
                raise ValueError('Bad record size')
            data = f.read(n)
            if (data[:12] != b'\x00\x0c\x00\x04'+e['protocol'].encode().ljust(4,b'\0')+bytes(4)
                    or data[12:].hex() != e['payload'] or sec*1000000+us != e['time_ns']//1000):
                raise ValueError('Record mismatch')
        if f.read(1):
            raise ValueError('Extra data')


def aggregate(kind, path):
    from lxml import etree
    if path.stat().st_size > 20000000:
        raise ValueError('Input exceeds 20 MB')
    xml = etree.parse(str(path), etree.XMLParser(no_network=True, load_dtd=False, resolve_entities=False))
    if xml.docinfo.doctype:
        raise ValueError('DTD not supported')
    root = xml.getroot()
    for e in root.iter():
        if isinstance(e.tag, str):
            e.tag = etree.QName(e).localname
    if kind == 'inventory' and root.tag == 'nmaprun':
        return dict(collections.Counter(p.get('state','unknown') for p in root.findall('.//port/state')))
    if kind == 'severity' and root.tag in ('report','get_reports_response'):
        counts = collections.Counter()
        for result in root.findall('.//results/result'):
            try:
                score = float(result.findtext('severity',''))
            except ValueError:
                score = -1
            band = ('Unrated' if not 0 <= score <= 10 else 'Critical' if score >= 9 else
                    'High' if score >= 7 else 'Medium' if score >= 4 else 'Low' if score else 'Info')
            counts[band] += 1
        return dict(counts)
    raise ValueError('Input format mismatch')


def alerts():
    # Invented count windows for logic testing only. No traffic generation.
    for name, syn, done in [('steady',40,39),('busy',420,410),('imbalance',320,22),('sparse',5,1)]:
        ratio = done/syn
        state = 'REVIEW' if syn >= 100 and ratio < .30 else 'no flag'
        print(f'{name:12} {syn:5} starts  {done:4} completed  {ratio:6.1%}  {state}')


def review(mode):
    if mode == 'windows':
        print('SYNTHETIC COUNTS | 10 seconds per example | no packets generated')
        alerts()
        return
    events = json.loads((OUT/'events.json').read_text())
    validate(events, OUT/'messages.pcap')
    if mode == 'summary':
        for proto in ('http','ftp','dns'):
            rows = [e for e in events if e['protocol']==proto]
            print(f"{proto.upper():5} | {len(rows)} messages | {sum(e['size'] for e in rows):3} bytes | loopback port {rows[0]['port']}")
        print('PASS | application bytes and timestamps match the PCAP file')
    elif mode in ('http','ftp','dns'):
        for e in events:
            if e['protocol'] != mode:
                continue
            data = bytes.fromhex(e['payload'])
            line = data.splitlines()[0].decode() if mode!='dns' else f'ID {data[:2].hex()} | answers {int.from_bytes(data[6:8],"big")}'
            print(f"{e['direction']:7} | {len(data):3} bytes | {line}")
    else:
        raise ValueError('Unknown view')


if __name__ == '__main__':
    if sys.argv[1] in ('inventory','severity'):
        print('Explicit XML entries only', aggregate(sys.argv[1],Path(sys.argv[2])))
    else:
        review(sys.argv[1])
