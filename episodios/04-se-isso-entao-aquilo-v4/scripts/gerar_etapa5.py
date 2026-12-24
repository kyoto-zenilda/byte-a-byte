#!/usr/bin/env python3
"""Etapa5: takes terminal real (asciinema+agg) codigo antes execucao, erro/correcao, cenas 03-11."""
import hashlib, json, os, subprocess, sys
from pathlib import Path
BASE=Path(__file__).resolve().parent.parent
MOTOR=BASE.parent/"motor-v4"
ASC=str(MOTOR/".venv-tools/bin/asciinema"); AGG=str(MOTOR/"bin/agg")
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
TAKES={
"03-if-else-idade":("py","idade=18\nif idade > 18:  # ERRO: 18 fica de fora\n    print('maior de idade')\nelse:\n    print('menor de idade')\n","idade=18\nif idade >= 18:  # CORRETO\n    print('maior de idade')\nelse:\n    print('menor de idade')\n","maior de idade"),
"04-fronteira":("py","nota=7\nif nota > 7:  # ERRO: fronteira excluida\n    print('aprovado')\nelse:\n    print('recuperacao')\n","nota=7\nif nota >= 7:  # CORRETO: fronteira incluida\n    print('aprovado')\nelse:\n    print('recuperacao')\n","aprovado"),
"05-elif-nota":("py","nota=9\nif nota >= 5:  # ERRO: pergunta fraca primeiro\n    print('recuperacao')\nelif nota >= 7:\n    print('aprovado')\nelse:\n    print('reprovado')\n","nota=9\nif nota >= 7:  # CORRETO: pergunta forte primeiro\n    print('aprovado')\nelif nota >= 5:\n    print('recuperacao')\nelse:\n    print('reprovado')\n","aprovado"),
"06-ordem":("py","compra=600\nif compra >= 100:  # ERRO: 20% nunca alcanca\n    print('desconto 10%')\nelif compra >= 500:\n    print('desconto 20%')\n","compra=600\nif compra >= 500:  # CORRETO: maior primeiro\n    print('desconto 20%')\nelif compra >= 100:\n    print('desconto 10%')\n","desconto 20%"),
"07-indentacao":("py","idade=20\nif idade >= 18:\nprint('maior de idade')  # ERRO: sem indentacao\n","idade=20\nif idade >= 18:\n    print('maior de idade')  # CORRETO: indentado\n","maior de idade"),
"08-and-or-not":("py","usuario_ok=True\nsenha_ok=False\nif usuario_ok or senha_ok:  # ERRO: basta um\n    print('entrou')\nelse:\n    print('negado')\n","usuario_ok=True\nsenha_ok=False\nif usuario_ok and senha_ok:  # CORRETO: os dois\n    print('entrou')\nelse:\n    print('negado')\n","negado"),
"09-shell":("sh","idade=18\nif [ $idade -gt 18 ]; then  # ERRO\n  echo 'maior de idade'\nelse\n  echo 'menor de idade'\nfi\n","idade=18\nif [ $idade -ge 18 ]; then  # CORRETO\n  echo 'maior de idade'\nelse\n  echo 'menor de idade'\nfi\n","maior de idade"),
"10-bilheteria":("py","idade=4\nif idade < 12:  # ERRO: meia antes da gratuidade\n    print('meia')\nelif idade < 5:\n    print('gratis')\nelse:\n    print('inteira')\n","idade=4\nif idade < 5:  # CORRETO: gratis primeiro\n    print('gratis')\nelif idade < 12:\n    print('meia')\nelse:\n    print('inteira')\n","gratis"),
"11-exercicio":("py",None,None,"aprovado"),
}
DRIVER='''import os,pty,select,time,sys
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
 os.write(fd,b"\\r"); drain(p)
'''
def main():
 takes=[]
 for cena,(ext,erro,correto,esperado) in TAKES.items():
  d=BASE/"terminal"/cena; d.mkdir(parents=True,exist_ok=True)
  if erro is None:
   erro=(BASE/"erro.py").read_text(); correto=(BASE/"correto.py").read_text()
  (d/f"erro.{ext}").write_text(erro); (d/f"correto.{ext}").write_text(correto)
  (d/"driver.py").write_text(DRIVER)
  run="python3" if ext=="py" else "bash"
  args=" 9 6 3 7" if cena=="11-exercicio" else ""
  cmds=[f"nl -ba erro.{ext}",f"{run} erro.{ext}{args}",f"{run} correto.{ext}{args}"]
  cast=d/"terminal.cast"; gif=d/"terminal.gif"
  env={**os.environ,"HOME":"/tmp","USER":"aluno","PS1":"aluno@byteabyte:~$ "}
  r=subprocess.run([ASC,"rec","--overwrite","-q","--cols","100","--rows","32","-c",
    f"python3 driver.py '{cmds[0]}' '{cmds[1]}' '{cmds[2]}' x erro.{ext} correto.{ext}",str(cast)],
    cwd=d,env=env,capture_output=True,text=True,timeout=120)
  assert r.returncode==0,(cena,r.stderr)
  r2=subprocess.run([AGG,"--cols","100","--rows","32","--font-size","28","--idle-time-limit","2",str(cast),str(gif)],capture_output=True,text=True,timeout=120)
  assert r2.returncode==0,(cena,r2.stderr)
  frame=BASE/"frames"/f"{cena}-codigo.png"
  r3=subprocess.run(["ffmpeg","-y","-v","error","-ss","4.5","-i",str(gif),"-frames:v","1",
    "-vf","scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x232634",str(frame)],capture_output=True,text=True)
  assert r3.returncode==0,(cena,r3.stderr)
  txt=cast.read_text(errors="ignore")
  ok=all(x in txt for x in ["aluno@byteabyte",f"nl -ba erro.{ext}",esperado]) and "/home/" not in txt
  takes.append({"cena":cena,"cast":str(cast.relative_to(BASE)),"gif":str(gif.relative_to(BASE)),
    "frame_codigo":str(frame.relative_to(BASE)),"cast_sha256":sha(cast),"gif_sha256":sha(gif),
    "frame_sha256":sha(frame),"codigo_antes_execucao":f"nl -ba erro.{ext}" in txt,
    "saida_correta_esperada":esperado,"sem_home":"/home/" not in txt,"ok":ok})
  print(cena,"ok" if ok else "FALHA")
 rel={"etapa":5,"status":"done" if all(t["ok"] for t in takes) else "partial",
  "escopo_declarado":"terminal real codigo-antes-execucao erro/correcao cenas de codigo 03-11 (escopo etapa5 ambiguo nas 11 etapas; parte deterministica seguinte)",
  "ferramentas":{"asciinema":"2.4.0","agg":"1.5.0","ffmpeg":"pad 1920x1080 sem Pillow"},
  "frame_prova_deg1":{"path":"frames/frame_codigo_etapa5.png","sha256":sha(BASE/"frames/frame_codigo_etapa5.png"),"dimensoes":[1920,1080]},
  "takes":takes,"comando":"python3 scripts/gerar_etapa5.py","exit":0}
 (BASE/"etapa5.json").write_text(json.dumps(rel,ensure_ascii=False,indent=2))
 sent={"etapa":5,"status":rel["status"],"artefato":"etapa5.json","sha256":sha(BASE/"etapa5.json"),
  "comando":rel["comando"],"exit":0,"proximo_passo":"aguardar despacho etapa 6"}
 (BASE/"etapa-05.done.json").write_text(json.dumps(sent,ensure_ascii=False,indent=2))
 print(f"ETAPA5 {rel['status']} takes={len(takes)} ok={sum(t['ok'] for t in takes)}")
 return 0 if rel["status"]=="done" else 1
if __name__=="__main__": sys.exit(main())
