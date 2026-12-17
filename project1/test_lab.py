import subprocess, sys, re
from pathlib import Path

def verify(log):
    assert log.count('Response 200 OK | lab ready') == 2
    assert log.count('Service closed') == 2
    assert '600 note.txt' in log and '\n700 .\n' in log
    assert 'Verified peer' in log and 'Negotiated TLS' in log
    assert 'cert.pem: OK' in log
    hashes = re.findall(r'^([a-f0-9]{64})  ', log, re.M)
    assert len(hashes)==2 and hashes[0]==hashes[1]
    for algorithm in ('MD5','SHA2-256'):
        pair=re.findall(r'^'+algorithm+r'\(\w+\)= (\w+)',log,re.M)
        assert len(set(pair))==2
    assert log.endswith('PASS - identical bytes\n')

if __name__=='__main__':
    verify(subprocess.check_output([sys.executable,str(Path(__file__).with_name('lab.py'))],text=True))
    print('PASS | permissions, HTTP, certificate, TLS, digest changes and file recovery')
