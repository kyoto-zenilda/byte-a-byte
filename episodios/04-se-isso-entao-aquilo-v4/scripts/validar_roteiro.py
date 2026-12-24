#!/usr/bin/env python3
import json,sys
d=json.load(open(sys.argv[1] if len(sys.argv)>1 else "roteiro.json",encoding="utf-8"))
cs=d["cenas"]; erros=[]
if cs[0]["inicio"]!=0: erros.append("inicio!=0")
if abs(cs[-1]["fim"]-d["duracao_total_s"])>0.001: erros.append("fim!=total")
for a,b in zip(cs,cs[1:]):
    if abs(a["fim"]-b["inicio"])>0.001: erros.append(f"gap {a['id']}")
    if b["cues"][0]!=a["cues"][1]+1: erros.append(f"cues {a['id']}")
if abs(sum(c["duracao"] for c in cs)-d["duracao_total_s"])>0.01: erros.append("soma")
if cs[0]["cues"][0]!=1 or cs[-1]["cues"][1]!=228: erros.append("cobertura cues")
for c in cs:
    if c["tipo"] not in ("svg","terminal") or c["duracao"]<=0: erros.append(c["id"])
print("ERROS",erros) if erros else print(f"ROTEIRO OK cenas={len(cs)} soma={sum(c['duracao'] for c in cs):.3f}s cues=1-228 gaps=0")
sys.exit(1 if erros else 0)
