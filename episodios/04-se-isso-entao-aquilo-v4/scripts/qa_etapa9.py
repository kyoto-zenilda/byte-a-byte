#!/usr/bin/env python3
"""Etapa 9 Ep.4 v4 QA. --degrau1: scanner+testes/cobertura -> etapa9-degrau1.json.
Padrao: retake cena07 (asciinema/agg, mount ns /aula sem /tmp nem /home no
traceback), remonta clipe07+final loudnorm, QA completo, etapa9.json+sentinela."""
import hashlib, json, os, re, subprocess, sys, time
from pathlib import Path
BASE=Path(__file__).resolve().parent.parent; MOTOR=BASE.parent/"motor-v4"
ASC=str(MOTOR/".venv-tools/bin/asciinema"); AGG=str(MOTOR/"bin/agg")
PY=str(MOTOR/".venv-tools/bin/python")
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(cmd,**kw):
 r=subprocess.run(cmd,capture_output=True,text=True,**kw)
 if r.returncode: print("FALHOU",cmd,r.stdout[-2000:],r.stderr[-2000:]); sys.exit(r.returncode)
 return r
def probe(p):
 return json.loads(run(["ffprobe","-v","error","-show_entries",
  "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,duration",
  "-of","json",str(p)]).stdout)
def dur(p): return float(probe(p)["format"]["duration"])

NOMES=["Tamakoshi","Marina","Lucinei","Zenilda","Shiryu","Kodama"]
SEGREDOS=[r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"sk-[A-Za-z0-9]{20,}",
 r"AKIA[0-9A-Z]{16}",r"-----BEGIN [A-Z ]*PRIVATE KEY-----",r"(?i)bearer\s+[A-Za-z0-9._-]{16,}",
 r"(?i)(api[_-]?key|password|token)\s*[:=]\s*['\"][^'\"]{8,}"]
def scanner():
 alvos=[]
 for pad in ["*.srt","*.json","*.py","terminal/*/*.cast","terminal/*/*.py","frames/*.svg"]:
  alvos+=sorted(BASE.glob(pad))
 achados={"segredos":[],"nomes_entregaveis":[],"caminhos_absolutos_cast_srt":[]}
 for p in alvos:
  txt=p.read_text(errors="ignore"); rel=str(p.relative_to(BASE))
  for pat in SEGREDOS:
   if re.search(pat,txt): achados["segredos"].append({"arquivo":rel,"padrao":pat})
  if p.suffix in (".srt",".cast",".svg"):
   for n in NOMES:
    if n in txt: achados["nomes_entregaveis"].append({"arquivo":rel,"nome":n})
  if p.suffix in (".srt",".cast"):
   for m in sorted(set(re.findall(r"/(?:home|tmp)/[^\s\"']*",txt))):
    achados["caminhos_absolutos_cast_srt"].append({"arquivo":rel,"caminho":m})
 return {"arquivos_varridos":len(alvos),**achados,
  "nota":"nomes buscados em entregaveis (srt/cast/svg); nomes no audio original = ressalva Rota B declarada; HOME=/tmp nos drivers e configuracao, nao exibicao"}

def degrau1():
 t0=time.time(); scan=scanner()
 cmd=[PY,"-m","coverage","run","--source=scripts,tests","-m","unittest","discover","-s","tests","-v"]
 r=subprocess.run(cmd,cwd=BASE,capture_output=True,text=True)
 saida=r.stdout+r.stderr
 m=re.search(r"Ran (\d+) tests",saida)
 rep=subprocess.run([PY,"-m","coverage","report"],cwd=BASE,capture_output=True,text=True)
 tot=re.search(r"TOTAL\s+\d+\s+\d+\s+(\d+)%",rep.stdout)
 rel={"etapa":9,"degrau":1,"status":"done" if r.returncode==0 and not scan["segredos"] else "partial",
  "scanner":scan,
  "testes":{"comando":" ".join(cmd),"exit":r.returncode,"total":int(m.group(1)) if m else None,
   "resultado":saida.strip().splitlines()[-1] if saida.strip() else ""},
  "cobertura":{"comando":f"{PY} -m coverage report (source=scripts,tests)",
   "percentual_total":int(tot.group(1)) if tot else None,
   "nota":"cobertura de scripts+tests sob unittest; scripts de montagem/geracao nao sao exercitados pela suite (asserts sobre manifestos), percentual baixo esperado e declarado, nao maquiado",
   "relatorio":rep.stdout},
  "duracao_s":round(time.time()-t0,2),
  "comando":"python3 scripts/qa_etapa9.py --degrau1","exit":0 if r.returncode==0 else r.returncode}
 (BASE/"etapa9-degrau1.json").write_text(json.dumps(rel,ensure_ascii=False,indent=2))
 print("DEGRAU1",rel["status"],"testes",rel["testes"]["total"],"exit",r.returncode,
  "cobertura",rel["cobertura"]["percentual_total"],"% segredos",len(scan["segredos"]),
  "nomes",len(scan["nomes_entregaveis"]),"caminhos",scan["caminhos_absolutos_cast_srt"],
  "sha256",sha(BASE/"etapa9-degrau1.json"))
 return rel

def retake07():
 d=BASE/"terminal/07-indentacao"
 antes={"cast_sha256":sha(d/"terminal.cast"),"gif_sha256":sha(d/"terminal.gif"),
        "gif_duracao_s":dur(d/"terminal.gif")}
 env={**os.environ,"HOME":"/aula","USER":"aluno","PS1":"aluno@byteabyte:~$ "}
 inner=(f"mkdir -p /aula && mount --bind {d} /aula && cd /aula && "
  f"{ASC} rec --overwrite -q --cols 100 --rows 32 -c "
  "\"python3 driver.py 'nl -ba erro.py' 'python3 erro.py' 'python3 correto.py' x erro.py correto.py\" "
  "terminal.cast")
 run(["unshare","-rm","bash","-c",inner],env=env)
 run([AGG,"--cols","100","--rows","32","--font-size","28","--idle-time-limit","2",
      str(d/"terminal.cast"),str(d/"terminal.gif")])
 frame=BASE/"frames/07-indentacao-codigo.png"
 run(["ffmpeg","-y","-v","error","-ss","4.5","-i",str(d/"terminal.gif"),"-frames:v","1",
  "-vf","scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x232634",
  str(frame)])
 txt=(d/"terminal.cast").read_text(errors="ignore")
 checks={"sem_tmp":"/tmp" not in txt,"sem_home":"/home/" not in txt,
  "traceback_limpo":'/aula/erro.py' in txt and "IndentationError" in txt,
  "codigo_antes_execucao":txt.find("nl -ba")<txt.find("IndentationError"),
  "prompt_sanitizado":"aluno@byteabyte:~$" in txt,"correcao_ok":"maior de idade" in txt}
 assert all(checks.values()),checks
 return {**antes,"cast_sha256":sha(d/"terminal.cast"),"gif_sha256":sha(d/"terminal.gif"),
  "gif_duracao_s":dur(d/"terminal.gif"),"frame_codigo_sha256":sha(frame),
  "metodo":"asciinema+agg reais; mount namespace bind em /aula p/ traceback sem /tmp nem /home; codigo numerado (nl -ba) antes da execucao, diff, correcao",
  "checks":checks}

def remonta():
 man=json.loads((BASE/"manifesto_sincronia.json").read_text())
 cm=next(c for c in man["cenas"] if c["cena"]=="07-indentacao")
 # replaneja segmentos cena07 com gif novo (mesma regra etapa7)
 sys.path.insert(0,str(BASE/"scripts"))
 import montar_etapa7 as m7
 segs=m7.segmentos({"id":"07-indentacao","tipo":"svg"},cm["audio_duracao_ffprobe_s"])
 frames=cm["video_frames_planejados"]
 seg_frames=m7.alocar_frames(frames,[s[2] for s in segs])
 cm["segmentos"]=[{"tipo":t,"fonte":str(p.relative_to(BASE)),"frames":f,
   "duracao_s":round(f/30,6)} for (t,p,_),f in zip(segs,seg_frames)]
 (BASE/"clipes/07-indentacao.mp4").unlink()
 m7.montar_clipe(cm)
 p=probe(BASE/"clipes/07-indentacao.mp4")
 v=next(s for s in p["streams"] if s["codec_type"]=="video")
 a=next(s for s in p["streams"] if s["codec_type"]=="audio")
 delta=abs(float(v["duration"])-float(a["duration"]))
 cm.update({"clipe_sha256":sha(BASE/"clipes/07-indentacao.mp4"),
  "video_duracao_real_s":round(float(v["duration"]),6),
  "audio_duracao_real_s":round(float(a["duration"]),6),"delta_real_s":round(delta,6)})
 (BASE/"manifesto_sincronia.json").write_text(json.dumps(man,ensure_ascii=False,indent=2))
 # concat + loudnorm final (mesma receita etapa7)
 lista=BASE/"clipes/concat.txt"; bruto=BASE/"clipes/ep4-v4-bruto.mp4"; final=BASE/"ep4-v4.mp4"
 run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(lista),"-c","copy",str(bruto)])
 r=run(["ffmpeg","-i",str(bruto),"-vn","-af","loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"])
 med=json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}")+1])
 run(["ffmpeg","-v","error","-y","-i",str(bruto),"-c:v","copy","-af",
  f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={med['input_i']}:measured_TP={med['input_tp']}:measured_LRA={med['input_lra']}:measured_thresh={med['input_thresh']}:offset={med['target_offset']}:linear=true",
  "-ar","48000","-c:a","aac","-b:a","160k","-movflags","+faststart",str(final)])
 return cm,delta

def qa_final():
 final=BASE/"ep4-v4.mp4"; p=probe(final)
 v=next(s for s in p["streams"] if s["codec_type"]=="video")
 a=next(s for s in p["streams"] if s["codec_type"]=="audio")
 r=run(["ffmpeg","-i",str(final),"-vn","-af","loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"])
 loud=float(json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}")+1])["input_i"])
 man=json.loads((BASE/"manifesto_sincronia.json").read_text())
 deltas=[]
 for cm in man["cenas"]:
  clipe=BASE/"clipes"/f"{cm['cena']}.mp4"
  cp=probe(clipe); cv=next(s for s in cp["streams"] if s["codec_type"]=="video")
  ca=next(s for s in cp["streams"] if s["codec_type"]=="audio")
  deltas.append({"cena":cm["cena"],"delta_s":round(abs(float(cv["duration"])-float(ca["duration"])),6),
   "clipe_sha256":sha(clipe)})
 srt=(BASE/"ep4-v4.srt").read_text()
 cues=len(re.findall(r"^\d+$",srt,re.M))
 paleta=["#0F1115","#232834","#181C24","#3776AB","#FFC107","#43A047","#E53935"]
 svgs=sorted((BASE/"frames").glob("*.svg")); fora=[]
 for s in svgs:
  cores={c.upper() for c in re.findall(r"#[0-9A-Fa-f]{6}",s.read_text())}
  extra=cores-{c.upper() for c in paleta}-{"#FFFFFF","#E8EAF0","#9AA3B2"}
  if extra: fora.append({"svg":s.name,"cores_fora":sorted(extra)})
 scan=scanner()
 checks={"1920x1080":(v["width"],v["height"])==(1920,1080),"fps30":v["r_frame_rate"]=="30/1",
  "loudness_-14_mais_menos_1":abs(loud+14)<=1,"delta_max_clipes_le_0.05":max(d["delta_s"] for d in deltas)<=0.05,
  "cues_228":cues==228,"sem_segredos":not scan["segredos"],
  "sem_nomes_entregaveis":not scan["nomes_entregaveis"],
  "sem_caminhos_absolutos_cast_srt":not scan["caminhos_absolutos_cast_srt"],
  "paleta_svg_ok":not fora}
 return {"video":{"arquivo":"ep4-v4.mp4","sha256":sha(final),"bytes":final.stat().st_size,
   "duracao_s":round(float(p["format"]["duration"]),6),"largura":v["width"],"altura":v["height"],
   "fps":v["r_frame_rate"],"codec_video":v["codec_name"],"codec_audio":a["codec_name"]},
  "loudness_final_lufs":loud,"deltas_clipes":deltas,
  "delta_max_s":max(d["delta_s"] for d in deltas),
  "legendas":{"cues":cues,"sha256":sha(BASE/"ep4-v4.srt")},
  "paleta":{"cores":paleta,"svgs":len(svgs),"fora_da_paleta":fora},
  "scanner_pos_retake":scan,"checks":checks,"ok":all(checks.values())}

def main():
 if "--degrau1" in sys.argv: return 0 if degrau1()["exit"]==0 else 1
 d1=json.loads((BASE/"etapa9-degrau1.json").read_text())
 if "--qa-only" in sys.argv:  # retake+remonta ja executados (resume pos-falha QA)
  d=BASE/"terminal/07-indentacao"; txt=(d/"terminal.cast").read_text(errors="ignore")
  ret={"cast_sha256":sha(d/"terminal.cast"),"gif_sha256":sha(d/"terminal.gif"),
   "gif_duracao_s":dur(d/"terminal.gif"),
   "frame_codigo_sha256":sha(BASE/"frames/07-indentacao-codigo.png"),
   "metodo":"asciinema+agg reais; mount namespace bind em /aula p/ traceback sem /tmp nem /home; codigo numerado (nl -ba) antes da execucao, diff, correcao (retake executado na rodada anterior, QA retomado com --qa-only)",
   "checks":{"sem_tmp":"/tmp" not in txt,"sem_home":"/home/" not in txt,
    "traceback_limpo":"/aula/erro.py" in txt and "IndentationError" in txt,
    "codigo_antes_execucao":txt.find("nl -ba")<txt.find("IndentationError"),
    "prompt_sanitizado":"aluno@byteabyte:~$" in txt,"correcao_ok":"maior de idade" in txt}}
  man=json.loads((BASE/"manifesto_sincronia.json").read_text())
  cm=next(c for c in man["cenas"] if c["cena"]=="07-indentacao"); delta=cm["delta_real_s"]
 else:
  ret=retake07(); cm,delta=remonta()
 qa=qa_final()
 rel={"etapa":9,"status":"done" if qa["ok"] else "partial",
  "escopo":"QA completo + retake cena07 sem /tmp no traceback + remontagem clipe07/final",
  "degrau1":{"arquivo":"etapa9-degrau1.json","sha256":sha(BASE/"etapa9-degrau1.json"),
   "testes":d1["testes"],"cobertura_percentual":d1["cobertura"]["percentual_total"],
   "scanner_pre_retake_caminhos":d1["scanner"]["caminhos_absolutos_cast_srt"]},
  "retake_cena07":ret,
  "remontagem":{"clipe07_delta_real_s":round(delta,6),"segmentos":cm["segmentos"],
   "manifesto_sincronia_sha256":sha(BASE/"manifesto_sincronia.json")},
  "qa":qa,
  "ressalvas":["nomes no audio original persistem (Rota B, declarado)",
   "cobertura de scripts baixa sob unittest: suite valida manifestos, nao executa montagem (ver degrau1)",
   "traceback exibe /aula/erro.py (mount namespace), sem /tmp nem /home"],
  "comando":"python3 scripts/qa_etapa9.py","exit":0 if qa["ok"] else 1,
  "proximo_passo":"aguardar despacho etapa 10 (nao avancar)"}
 (BASE/"etapa9.json").write_text(json.dumps(rel,ensure_ascii=False,indent=2))
 sent={"etapa":9,"status":rel["status"],"artefato":"etapa9.json","sha256":sha(BASE/"etapa9.json"),
  "video":"ep4-v4.mp4","video_sha256":qa["video"]["sha256"],"delta_max_s":qa["delta_max_s"],
  "loudness_final_lufs":qa["loudness_final_lufs"],"comando":rel["comando"],"exit":rel["exit"],
  "proximo_passo":rel["proximo_passo"]}
 (BASE/"etapa-09.done.json").write_text(json.dumps(sent,ensure_ascii=False,indent=2))
 print("ETAPA9",json.dumps(sent)); return rel["exit"]
if __name__=="__main__": sys.exit(main())
