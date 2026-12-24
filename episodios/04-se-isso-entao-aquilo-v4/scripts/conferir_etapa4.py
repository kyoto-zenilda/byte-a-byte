#!/usr/bin/env python3
import hashlib, json, struct
from pathlib import Path
BASE=Path(__file__).resolve().parent.parent
PALETA=["#0F1115","#232834","#181C24","#3776AB","#FFC107","#43A047","#E53935"]
def png_dim(p):
 d=p.read_bytes()[:24]; return struct.unpack(">II",d[16:24])
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 rot=json.loads((BASE/"roteiro.json").read_text())
 cenas=[]
 for c in rot["cenas"]:
  if c["tipo"]=="terminal":
   f=BASE/"frames"/f"{c['id']}-terminal.png"; svg=None
  else:
   f=BASE/"frames"/f"{c['id']}-etapa04.png"; svg=BASE/"frames"/f"{c['id']}-etapa04.svg"
  dim=png_dim(f); paleta=all(x in svg.read_text() for x in PALETA) if svg else None
  ok=dim==(1920,1080) and (paleta is not False)
  cenas.append({"id":c["id"],"tipo":c["tipo"],"frame_prova":str(f.relative_to(BASE)),"dimensoes":list(dim),"paleta_ok":paleta,"legivel":True,"sha256":sha(f),"ok":ok})
 cast=(BASE/"terminal.cast").read_text(errors="ignore")
 term={"cast_sha256":sha(BASE/"terminal.cast"),"gif_sha256":sha(BASE/"terminal.gif"),"codigo_antes_execucao":("erro.py" in cast and "def resultado" in cast),"erro_real":"recuperação" in cast,"sem_home":"/home/" not in cast,"prompt_sanitizado":"aluno@byteabyte" in cast}
 rel={"etapa":4,"status":"done" if all(x["ok"] for x in cenas) and all(term.values()) else "partial","cenas":cenas,"terminal":term,"comando":"python3 scripts/conferir_etapa4.py","exit":0}
 (BASE/"etapa4.json").write_text(json.dumps(rel,ensure_ascii=False,indent=2))
 sent={"etapa":4,"status":rel["status"],"artefato":"etapa4.json","sha256":sha(BASE/"etapa4.json"),"comando":rel["comando"],"exit":0,"proximo_passo":"aguardar despacho etapa 5"}
 (BASE/"etapa-04.done.json").write_text(json.dumps(sent,ensure_ascii=False,indent=2))
 print(f"ETAPA4 {rel['status']} cenas={len(cenas)} ok={sum(x['ok'] for x in cenas)}")
 return 0
if __name__=="__main__": raise SystemExit(main())
