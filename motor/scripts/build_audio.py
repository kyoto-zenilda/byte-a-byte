#!/usr/bin/env python3
"""Skill04 audio-driven. Rota A: cena_XX.wav nativo por cena (novo episodio). Rota B: corte do master existente pelos timestamps do .srt (episodio ja gravado). Sem loudnorm por cena: so duracao travada; loudnorm unico no final (montar_video)."""
import json, re, subprocess
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ.parent / "semana0-ep4-v3/ep4-v3.mp4"  # áudio original embutido
# timestamps dos cues do ep4-v3.srt: cena1 cues1-4; cena2 cues191-196
CENAS = {"cena_01": (0.0, 17.512), "cena_02": (767.698, 794.327)}

def duracao(p):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
        "format=duration", "-of", "json", str(p)])
    return float(json.loads(out)["format"]["duration"])

def main():
    for nome, (ini, fim) in CENAS.items():
        destino = RAIZ / f"cenas/{nome}.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(ini), "-to", str(fim),
            "-i", str(FONTE), "-vn", "-ar", "48000", "-ac", "2", str(destino)], check=True)
        print(nome, "audio", round(duracao(destino), 3), "s")

if __name__ == "__main__":
    main()


def parse_srt(texto):
    """Retorna [(ini_s, fim_s, texto)] do .srt de origem (rota B)."""
    cues = []
    for bloco in re.split(r"\n\s*\n", texto.strip()):
        m = re.search(r"(\d+):(\d+):(\d+),(\d+)\s*-->\s*(\d+):(\d+):(\d+),(\d+)", bloco)
        if not m: continue
        g = list(map(int, m.groups()))
        ini = g[0]*3600+g[1]*60+g[2]+g[3]/1000
        fim = g[4]*3600+g[5]*60+g[6]+g[7]/1000
        linhas = bloco[m.end():].strip().splitlines()
        cues.append((ini, fim, " ".join(linhas)))
    return cues

def fmt_srt(t):
    ms = int(round(t*1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def srt_offset_acumulado(cenas):
    """cenas: [(duracao_real_s, [(ini_rel, fim_rel, texto), ...]), ...]
    Offset de cada cena = soma das duracoes reais (ffprobe) das anteriores."""
    saida, offset, n = [], 0.0, 1
    for dur, cues in cenas:
        for ini, fim, texto in cues:
            saida.append(f"{n}\n{fmt_srt(offset+ini)} --> {fmt_srt(offset+fim)}\n{texto}\n")
            n += 1
        offset += dur
    return "\n".join(saida)
