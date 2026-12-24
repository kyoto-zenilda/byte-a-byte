#!/usr/bin/env python3
"""Digita comandos reais num bash via pty (gravado pelo asciinema)."""
import os, pty, select, time
CMDS = ["python3 erro_ordem.py 9", "python3 exercicio_nota.py 9 6 3 7", "exit"]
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
    for c in CMDS:
        for ch in c:
            os.write(fd, ch.encode()); drain(0.03)
        os.write(fd, b"\r"); drain(1.6)
    drain(0.5)
if __name__ == "__main__":
    main()
