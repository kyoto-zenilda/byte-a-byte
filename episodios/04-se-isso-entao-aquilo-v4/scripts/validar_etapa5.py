#!/usr/bin/env python3
import hashlib,json,struct,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent.parent
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def texto_cast(p):
 out=[]
 for line in Path(p).read_text(errors="ignore").splitlines()[1:]:
  try: out.append(json.loads(line)[2])
  except Exception: pass
 return "".join(out)
def png_dim(p):
 d=Path(p).read_bytes()[:24]; return list(struct.unpack(">II",d[16:24]))
def main():
 rel=json.loads((BASE/"etapa5.json").read_text())
 for t in rel["takes"]:
  txt=texto_cast(BASE/t["cast"]); ext="sh" if t["cena"]=="09-shell" else "py"
  t["cast_sha256"]=sha(BASE/t["cast"]); t["gif_sha256"]=sha(BASE/t["gif"]); t["frame_sha256"]=sha(BASE/t["frame_codigo"])
  t["frame_dimensoes"]=png_dim(BASE/t["frame_codigo"])
  t["codigo_antes_execucao"]=f"nl -ba erro.{ext}" in txt
  t["prompt_sanitizado"]="aluno@byteabyte:~$" in txt
  t["sem_home"]="/home/" not in txt
  t["saida_ok"]=t["saida_correta_esperada"] in txt
  t["ok"]=all([t["codigo_antes_execucao"],t["prompt_sanitizado"],t["sem_home"],t["saida_ok"],t["frame_dimensoes"]==[1920,1080]])
 rel["status"]="done" if all(t["ok"] for t in rel["takes"]) else "partial"
 rel["comando"]="python3 scripts/gerar_etapa5.py && python3 scripts/validar_etapa5.py"
 rel["exit"]=0 if rel["status"]=="done" else 1
 (BASE/"etapa5.json").write_text(json.dumps(rel,ensure_ascii=False,indent=2))
 sent={"etapa":5,"status":rel["status"],"artefato":"etapa5.json","sha256":sha(BASE/"etapa5.json"),
  "comando":rel["comando"],"exit":rel["exit"],"proximo_passo":"aguardar despacho etapa 6"}
 (BASE/"etapa-05.done.json").write_text(json.dumps(sent,ensure_ascii=False,indent=2))
 print(f"ETAPA5 {rel['status']} takes={len(rel['takes'])} ok={sum(t['ok'] for t in rel['takes'])} sha256={sent['sha256']}")
 return rel["exit"]
if __name__=="__main__": sys.exit(main())
