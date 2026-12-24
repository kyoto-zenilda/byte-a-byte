#!/usr/bin/env python3
"""Etapa 2: roteiro em cenas amarrado aos timestamps das cues do SRT v3.
Fronteira de cena = início da primeira cue cuja fala pertence à cena
(falas mapeadas por tempos proporcionais declarados em comum.py v3)."""
import json, re, sys
from pathlib import Path
V3 = Path.home()/"workspace/canal-youtube/semana0-ep4-v3"
ROT = Path.home()/"workspace/canal-youtube/episodios/04-se-isso-entao-aquilo-como-o-programa-toma-decisoes/roteiro-editado-sem-nome.txt"
DUR = 924.120
def parse_srt(p):
    cues=[]
    for b in re.split(r"\n\s*\n", Path(p).read_text(encoding="utf-8").strip()):
        ls=b.strip().splitlines()
        m=re.match(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)", ls[1])
        t=lambda g: int(g[0])*3600+int(g[1])*60+int(g[2])+int(g[3])/1000
        cues.append({"n":int(ls[0]),"inicio":round(t(m.groups()[:4]),3),"fim":round(t(m.groups()[4:]),3),"texto":" ".join(ls[2:])})
    return cues
def falas(p):
    out=[]
    for l in Path(p).read_text(encoding="utf-8").splitlines():
        l=l.strip()
        if l:
            m=re.match(r"^[^:]{1,30}:\s*(.*)$",l); out.append(m.group(1).strip() if m else l)
    return out
def main(saida):
    cues=parse_srt(V3/"ep4-v3.srt"); fs=falas(ROT)
    pesos=[max(len(f),1) for f in fs]; total=sum(pesos); tempos=[]; acc=0
    for peso in pesos:
        ini=DUR*acc/total; acc+=peso; tempos.append((ini,DUR*acc/total))
    cfg=json.loads((V3/"cenas.json").read_text(encoding="utf-8"))
    # cue -> fala pelo inicio da cue dentro do intervalo proporcional
    def fala_da_cue(c):
        for i,(a,b) in enumerate(tempos,1):
            if a<=c["inicio"]<b: return i
        return len(tempos)
    cenas=[]
    for cena in cfg["cenas"]:
        a,b=cena["linhas"]
        cs=[c for c in cues if a<=fala_da_cue(c)<=b]
        cenas.append({"id":cena["id"],"titulo":cena["titulo"],
          "tipo":"terminal" if cena["id"]=="11-exercicio" else "svg",
          "falas":[a,b],"cues":[cs[0]["n"],cs[-1]["n"]],
          "inicio":cs[0]["inicio"],"fim":cs[-1]["fim"]})
    # contiguidade: fim = inicio da proxima; extremos 0 e DUR
    cenas[0]["inicio"]=0.0; cenas[-1]["fim"]=DUR
    for i in range(len(cenas)-1): cenas[i]["fim"]=cenas[i+1]["inicio"]
    for c in cenas: c["duracao"]=round(c["fim"]-c["inicio"],3)
    doc={"episodio":"04-se-isso-entao-aquilo","duracao_total_s":DUR,
      "fonte":{"srt":"semana0-ep4-v3/ep4-v3.srt","cues":len(cues),"falas":len(fs),
      "metodo":"fronteira=cue inicial da 1a fala da cena; tempos de fala proporcionais (declarado, sem alinhamento forcado)"},
      "cenas":cenas}
    Path(saida).write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"cenas={len(cenas)} soma={sum(c['duracao'] for c in cenas):.3f} cues={cenas[0]['cues'][0]}-{cenas[-1]['cues'][1]}")
if __name__=="__main__": main(sys.argv[1] if len(sys.argv)>1 else "roteiro.json")
