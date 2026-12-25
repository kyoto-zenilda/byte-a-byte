#!/usr/bin/env python3
"""Terminal real: código numerado -> erro -> diff -> correção (pty, prompt sanitizado)."""
import os, pty, select, time
CMDS = [("nl -ba erro.py", 3.5), ("python3 erro.py 9", 3.0),
        ("diff -u erro.py correto.py", 3.5), ("python3 correto.py 9 6 3 7", 3.0), ("exit", 0.5)]

def main():
    pid, fd = pty.fork()
    if pid == 0:
        os.environ.update(PS1="aluno@byteabyte:~$ ", HOME="/tmp", USER="aluno")
        os.execvpe("bash", ["bash", "--noprofile", "--norc", "-i"], os.environ)
    def drain(sec):
        end = time.time() + sec
        while time.time() < end:
            r, _, _ = select.select([fd], [], [], 0.1)
            if r:
                try: os.write(1, os.read(fd, 65536))
                except OSError: return
    drain(0.8)
    for cmd, pausa in CMDS:
        for ch in cmd:
            os.write(fd, ch.encode()); drain(0.02)
        os.write(fd, b"\r"); drain(pausa)

if __name__ == "__main__":
    main()
