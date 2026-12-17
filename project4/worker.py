"""Dedicated Linux child process for this project's trusted sample only."""
import ctypes as c
import errno
import resource
import socket
import sys
from pathlib import Path

def block_network():
    lib=c.CDLL('libseccomp.so.2')
    lib.seccomp_init.argtypes=[c.c_uint32]
    lib.seccomp_init.restype=c.c_void_p
    lib.seccomp_syscall_resolve_name.argtypes=[c.c_char_p]
    lib.seccomp_rule_add.argtypes=[c.c_void_p,c.c_uint32,c.c_int,c.c_uint]
    lib.seccomp_load.argtypes=[c.c_void_p]
    lib.seccomp_release.argtypes=[c.c_void_p]
    context=lib.seccomp_init(0x7fff0000)  # default allow
    if not context:
        raise RuntimeError('Filter unavailable')
    try:
        for name in (b'socket',b'connect',b'bind',b'listen',b'accept',b'accept4'):
            number=lib.seccomp_syscall_resolve_name(name)
            if number<0 or lib.seccomp_rule_add(context,0x00050000 | errno.EPERM,number,0):
                raise RuntimeError('Cannot build network restriction')
        if lib.seccomp_load(context):
            raise RuntimeError('Cannot install child filter')
    finally:
        lib.seccomp_release(context)

if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_CPU,(2,2))
    resource.setrlimit(resource.RLIMIT_FSIZE,(65536,65536))
    resource.setrlimit(resource.RLIMIT_AS,(128*1024**2,128*1024**2))
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    with socket.socket():
        print('Before filter | socket created without connecting')
    block_network()
    try:
        with socket.socket():
            raise RuntimeError('Unexpected socket creation')
    except PermissionError as exc:
        if exc.errno!=errno.EPERM:
            raise
        print('After filter  | socket creation denied (EPERM)')
    import sample
    sample.summarize()
    print('Sample finished within child process limits')
