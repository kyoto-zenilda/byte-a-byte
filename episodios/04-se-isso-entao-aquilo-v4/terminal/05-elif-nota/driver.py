import os,pty,select,time,sys
cmds=[(sys.argv[1],2.2),(sys.argv[2],2.2),("diff -u "+sys.argv[5]+" "+sys.argv[6],2.2),(sys.argv[3],2.2),("exit",0.4)]
pid,fd=pty.fork()
if pid==0:
 os.environ.update(PS1="aluno@byteabyte:~$ ",HOME="/tmp",USER="aluno")
 os.execvpe("bash",["bash","--noprofile","--norc","-i"],os.environ)
def drain(s):
 end=time.time()+s
 while time.time()<end:
  r,_,_=select.select([fd],[],[],0.1)
  if r:
   try: os.write(1,os.read(fd,65536))
   except OSError: return
drain(0.7)
for cmd,p in cmds:
 for ch in cmd: os.write(fd,ch.encode()); drain(0.015)
 os.write(fd,b"\r"); drain(p)
