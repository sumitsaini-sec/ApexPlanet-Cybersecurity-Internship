"""Fixed experiments in disposable directories. No external targets."""
import ast
import hashlib
import json
import os
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'evidence'
OUT.mkdir(exist_ok=True)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(name,data):
    (OUT/(name+'.json')).write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')

def require(condition,label):
    if not condition:
        raise RuntimeError(label)
    print('PASS |',label)

def static():
    source=ROOT/'sample.py'
    tree=ast.parse(source.read_text())
    imports=sorted(n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom))
    calls=sorted({ast.unparse(n.func) for n in ast.walk(tree) if isinstance(n,ast.Call)})
    print('File | sample.py |',source.stat().st_size,'bytes')
    print('SHA-256',digest(source))
    print('Imports |',', '.join(imports))
    for line in calls:
        print('Call |',line)
    save('static',dict(sha256=digest(source),imports=imports,calls=calls))

def dynamic():
    ref=json.loads((OUT/'static.json').read_text())
    require(ref['sha256']==digest(ROOT/'sample.py'),'sample matches static review')
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)
        source=path/'labels.txt'
        source.write_text('review\nnormal\nnormal\nreview\nnormal\n')
        before={f.name:digest(f) for f in path.iterdir()}
        result=subprocess.run([sys.executable,'-I','-B',str(ROOT/'worker.py')],
                              cwd=path,env={'LANG':'C.UTF-8'},capture_output=True,
                              text=True,timeout=5,stdin=subprocess.DEVNULL)
        if result.returncode:
            raise RuntimeError(result.stderr)
        print(result.stdout.strip())
        after={f.name:digest(f) for f in path.iterdir()}
        require(after.get('labels.txt')==before['labels.txt'],'input unchanged')
        require(set(after)-set(before)=={'summary.txt'},'one new file in temporary directory')
        output=(path/'summary.txt').read_text()
        require(output=='normal 3\nreview 2\n','five labels counted correctly')
        print('Output |',output.strip().replace('\n',' / '))
        save('dynamic',dict(sample=ref['sha256'],before=before,after=after,
                            child=result.stdout.splitlines(),output=output.splitlines()))

def mode(p):
    return oct(stat.S_IMODE(p.stat().st_mode))

def harden():
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/'settings.json'
        original=b'{"audit":true}\n'
        path.write_bytes(original)
        path.chmod(0o644)
        baseline=digest(path)
        initial=mode(path)
        print('Baseline | file',initial,'| parent',mode(path.parent))
        path.chmod(0o600)
        require(mode(path)=='0o600','only the owner has file read and write bits')
        require(digest(path)==baseline,'permission change preserved content')
        path.write_bytes(b'{"audit":false}\n')
        changed=digest(path)
        require(changed!=baseline,'controlled edit detected by SHA-256')
        path.write_bytes(original)
        require(digest(path)==baseline and mode(path)=='0o600','restored content and retained permissions')
        save('integrity',dict(initial=initial,final=mode(path),baseline=baseline,edited=changed,restored=digest(path)))

def service():
    # Exercise only two sockets created by this process.
    with socket.socket() as optional, socket.socket() as required:
        for item in (optional,required):
            item.settimeout(2)
            item.bind(('127.0.0.1',0))
            item.listen(1)
        def check(listener):
            with socket.create_connection(listener.getsockname(),timeout=2) as client:
                peer,addr=listener.accept()
                with peer:
                    if addr!=client.getsockname():
                        raise RuntimeError('Unexpected peer')
                    peer.sendall(b'OK')
                    return client.recv(2,socket.MSG_WAITALL)==b'OK'
        require(check(optional) and check(required),'both lab listeners respond before shutdown')
        address=optional.getsockname()
        optional.close()
        try:
            with socket.create_connection(address,timeout=2):
                raise RuntimeError('Listener still active')
        except ConnectionRefusedError:
            print('PASS | optional listener refused a fresh connection')
        require(check(required),'required service still returns OK')
    require(required.fileno()==-1 and optional.fileno()==-1,'both lab sockets released')
    save('services',{'before':{'optional':'OK','required':'OK'},
                     'after':{'optional':'refused','required':'OK'},'cleanup':'both closed'})

def export_policy(event):
    # Only two audit fields are needed by the consumer.
    return {k:event[k] for k in ('event','outcome')}

def patch():
    with tempfile.TemporaryDirectory() as folder:
        live=Path(folder)/'audit.json'
        event={'event':'review','outcome':'complete','internal_note':'demo-only'}
        live.write_text(json.dumps(event))
        before=json.loads(live.read_text())
        print('Before |',', '.join(before))
        candidate=live.with_suffix('.new')
        candidate.write_text(json.dumps(export_policy(event)))
        require(set(json.loads(candidate.read_text()))=={'event','outcome'},'new export keeps only approved fields')
        os.replace(candidate,live)
        after=json.loads(live.read_text())
        require('internal_note' not in after,'private note absent from replaced export')
        require(all(after[k]==event[k] for k in after),'required values preserved')
        print('After  |',', '.join(after))
        save('export',dict(before=list(before),after=list(after)))

STEPS={'static':static,'dynamic':dynamic,'permissions':harden,'service':service,'export':patch}
if __name__=='__main__':
    choice=sys.argv[1] if len(sys.argv)>1 else 'all'
    for name,fn in STEPS.items():
        if choice in ('all',name):
            print('---',name,'---')
            fn()
    if choice not in (*STEPS,'all'):
        raise SystemExit('Unknown check')
