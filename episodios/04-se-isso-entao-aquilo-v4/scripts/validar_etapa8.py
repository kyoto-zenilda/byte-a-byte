#!/usr/bin/env python3
"""Etapa 8: valida ep4-v4.srt (228 cues) sem alterar audio/legenda."""
import hashlib, json, re, sys
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
NOMES = ["Tamakoshi", "Marina", "Lucinei", "Zenilda", "Shiryu", "Muse", "Kodama"]
def ts(s):
    h, m, rest = s.split(":"); sec, ms = rest.split(",")
    return int(h)*3600 + int(m)*60 + int(sec) + int(ms)/1000
def main():
    raw = (BASE/"ep4-v4.srt").read_bytes()
    blocks = re.split(r"\n\s*\n", raw.decode("utf-8").strip())
    cues = []
    for b in blocks:
        lines = b.strip().splitlines()
        m = re.match(r"(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})", lines[1])
        cues.append({"n": int(lines[0]), "inicio_s": ts(m.group(1)), "fim_s": ts(m.group(2)),
                     "texto": " ".join(lines[2:])})
    man = json.loads((BASE/"manifesto_sincronia.json").read_text())
    rot = json.loads((BASE/"roteiro.json").read_text())
    etapa7 = json.loads((BASE/"etapa7.json").read_text())
    dur_video = etapa7["video"]["duracao_s"]  # 924.10
    gaps = [{"entre": [cues[i]["n"], cues[i+1]["n"]],
             "gap_s": round(cues[i+1]["inicio_s"]-cues[i]["fim_s"], 3)}
            for i in range(len(cues)-1) if cues[i+1]["inicio_s"] != cues[i]["fim_s"]]
    sobrep = [g for g in gaps if g["gap_s"] < 0]
    monot = all(cues[i]["inicio_s"] < cues[i]["fim_s"] <= cues[i+1]["inicio_s"]
                for i in range(len(cues)-1)) and cues[-1]["inicio_s"] < cues[-1]["fim_s"]
    numeracao = [c["n"] for c in cues] == list(range(1, 229))
    ocorr = []
    for c in cues:
        for nome in NOMES:
            if re.search(rf"\b{nome}\b", c["texto"], re.I):
                ocorr.append({"cue": c["n"], "nome": nome, "inicio_s": c["inicio_s"],
                              "texto": c["texto"]})
    # offset acumulado: inicio da 1a cue de cada cena vs soma ffprobe das cenas anteriores
    offsets, acc = [], 0.0
    for cena_m, cena_r in zip(man["cenas"], rot["cenas"]):
        primeira = cues[cena_r["cues"][0]-1]
        offsets.append({"cena": cena_m["cena"], "cues": cena_r["cues"],
                        "offset_acumulado_ffprobe_s": round(acc, 3),
                        "inicio_primeira_cue_s": primeira["inicio_s"],
                        "delta_s": round(primeira["inicio_s"]-acc, 3)})
        acc += cena_m["audio_duracao_ffprobe_s"]
    soma_audio = round(acc, 3)
    ultimo_fim = cues[-1]["fim_s"]
    checks = {
        "cues_228": len(cues) == 228,
        "numeracao_1_228": numeracao,
        "monotonicidade": monot,
        "sem_sobreposicao": not sobrep,
        "sem_gaps": not gaps,
        "offset_acumulado_confere": all(abs(o["delta_s"]) <= 0.001 for o in offsets),
        "cobertura_inicio_zero": cues[0]["inicio_s"] == 0.0,
    }
    ok = all(checks.values())
    rel = {
        "etapa": 8, "degrau": 1, "status": "done" if ok else "partial",
        "escopo": "validacao legendas ep4-v4.srt; audio e srt nao alterados",
        "arquivo": "ep4-v4.srt", "sha256": hashlib.sha256(raw).hexdigest(),
        "bytes": len(raw), "cues": len(cues), "checks": checks,
        "primeira_cue_inicio_s": cues[0]["inicio_s"],
        "ultima_cue": {"n": cues[-1]["n"], "inicio_s": cues[-1]["inicio_s"], "fim_s": ultimo_fim},
        "duracao_video_s": dur_video,
        "soma_audio_cenas_ffprobe_s": soma_audio,
        "cobertura": {
            "span_cues_s": round(ultimo_fim - cues[0]["inicio_s"], 3),
            "fim_ultima_cue_menos_video_s": round(ultimo_fim - dur_video, 3),
            "fim_ultima_cue_menos_soma_audio_s": round(ultimo_fim - soma_audio, 3),
            "nota": "ultima cue termina 924,120 (roteiro/master); video 924,10 e soma audio ffprobe 924,04: cena 12 rendeu 94,992s de 95,072s pedidos (padding AAC final do master, etapa7 conferencia_duracao). Excedente de 0,020s sobre o video / 0,080s sobre o audio, registrado, nao corrigido nesta etapa.",
        },
        "gaps": gaps, "sobreposicoes": sobrep,
        "duracao_cue_min_s": round(min(c["fim_s"]-c["inicio_s"] for c in cues), 3),
        "duracao_cue_max_s": round(max(c["fim_s"]-c["inicio_s"] for c in cues), 3),
        "nomes_pessoais": {
            "buscados": NOMES, "ocorrencias": ocorr, "total": len(ocorr),
            "nota": "busca textual nas cues do srt; nomes no audio original persistem como ressalva declarada (Rota B), nao alterados",
        },
        "offset_acumulado_vs_manifesto": offsets,
        "manifesto_sincronia_sha256": hashlib.sha256((BASE/"manifesto_sincronia.json").read_bytes()).hexdigest(),
        "comando": "python3 scripts/validar_etapa8.py", "exit": 0 if ok else 1,
        "proximo_passo": "aguardar despacho etapa 9 (nao avancar)",
    }
    (BASE/"etapa8.json").write_text(json.dumps(rel, ensure_ascii=False, indent=2) + "\n")
    sent = {"etapa": 8, "status": rel["status"], "artefato": "etapa8.json",
            "sha256": hashlib.sha256((BASE/"etapa8.json").read_bytes()).hexdigest(),
            "srt": "ep4-v4.srt", "srt_sha256": rel["sha256"], "cues": len(cues),
            "nomes_ocorrencias": len(ocorr),
            "comando": rel["comando"], "exit": rel["exit"],
            "proximo_passo": rel["proximo_passo"]}
    (BASE/"etapa-08.done.json").write_text(json.dumps(sent, ensure_ascii=False, indent=2) + "\n")
    print(f"ETAPA8 {rel['status']} cues={len(cues)} gaps={len(gaps)} sobrep={len(sobrep)} "
          f"nomes={len(ocorr)} fim={ultimo_fim} video={dur_video}")
    return rel["exit"]
if __name__ == "__main__":
    sys.exit(main())
