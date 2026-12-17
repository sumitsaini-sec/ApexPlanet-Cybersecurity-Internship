"""Run only the fixed Task 1 exercises in a fresh temporary directory."""
from pathlib import Path
import tempfile, os, shutil, subprocess, pexpect, sys, time
ROOT = Path(__file__).resolve().parent
sections = [
('Workspace inventory', [
'head -1 /etc/os-release',
'python3 --version',
'openssl version',
'for t in VBoxManage vmrun wireshark nmap nc burpsuite; do\n  command -v "$t" || echo "$t unavailable on PATH"\ndone']),
('Files and directories', [
'pwd', 'mkdir private && cd private', 'pwd',
'echo "Only the lab owner should read this." > note.txt', 'ls -l']),
('Owner permissions', [
'chmod 700 . && chmod 600 note.txt',
'chown "$(id -u):$(id -g)" note.txt',
'ls -ld . note.txt',
'stat -c "%a %n" . note.txt', 'cd ..']),
('Package metadata', [
'apt --version', 'dpkg --version | head -1', 'dpkg-query -W openssl || echo "No package record"',
'command -v openssl', 'openssl version']),
('HTTP on loopback', [
'getent hosts localhost',
'python3 exchange.py']),
('Local certificate', [
'openssl req -x509 -newkey rsa:2048 -nodes -days 1 -subj /CN=lab.local -addext subjectAltName=IP:127.0.0.1 -keyout key.pem -out cert.pem 2>req.log',
'openssl x509 -in cert.pem -noout -subject -ext subjectAltName',
'openssl verify -CAfile cert.pem -verify_ip 127.0.0.1 cert.pem']),
('HTTPS verification', [
'python3 exchange.py --tls',
'openssl x509 -in cert.pem -noout -dates']),
('Hash comparison', [
'printf "Lab" > original', 'printf "lab" > changed',
'openssl dgst -md5 original changed',
'openssl dgst -sha256 original changed']),
('Encrypt a message', [
'openssl rand -base64 32 > secret',
'cat private/note.txt',
'openssl enc -aes-256-cbc -salt -pbkdf2 -iter 200000 -in private/note.txt -out sealed -pass file:secret',
'wc -c private/note.txt sealed', 'openssl base64 -in sealed']),
('Recover and compare', [
'openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -in sealed -out recovered -pass file:secret',
'cat recovered', 'sha256sum private/note.txt recovered',
'cmp private/note.txt recovered && echo "PASS - identical bytes"'])]
def run(display=None):
    with tempfile.TemporaryDirectory(prefix='foundation-') as path:
        shutil.copy(ROOT/'exchange.py', path)
        shell=pexpect.spawn('/bin/bash',['--norc','--noprofile','-i'],cwd=path,
            env=dict(os.environ, TERM="dumb", DPKG_COLORS="never", PS1='$ ', PS2='> ', HISTFILE='/dev/null',LC_ALL='C'),
            dimensions=(40,250),encoding='utf8',timeout=12)
        shell.expect_exact('$ ')
        try:
            for i,(title,commands) in enumerate(sections):
                screen='$ '
                print('\n##',title,flush=True)
                if display: display(i,title,screen,0,len(commands))
                for j,cmd in enumerate(commands,1):
                    shell.sendline(cmd)
                    shell.expect_exact('$ ')
                    data=shell.before.replace('\r','')
                    print(screen[-2:]+data,end='',flush=True)
                    screen+=data+'$ '
                    shell.sendline('echo status=$?')
                    shell.expect_exact('$ ')
                    if 'status=0\r\n' not in shell.before:
                        raise RuntimeError(shell.before)
                    if display: display(i,title,screen,j,len(commands))
        finally:
            shell.close(force=True)
if __name__=='__main__':
    run()
